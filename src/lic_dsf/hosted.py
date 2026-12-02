"""Single-process WSGI entry point for the ephemeral official-example pilot.

The WSGI server owns HTTP parsing. The existing application handler is invoked
only as an in-memory route adapter after hosted authorization and admission.
Never start the desktop HTTP server for this mode.
"""
from __future__ import annotations
import copy
from collections import deque
import tempfile
import hashlib
import io
import json
import math
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import threading
import time
import uuid
from http.cookies import SimpleCookie
from http import HTTPStatus
from types import SimpleNamespace
from urllib.parse import urlsplit

from .app import Workspace, OFFICIAL_EXAMPLE_SHA, handler_for
from .store import canonical
from .engine import digest

MAX_BODY = 131072
MAX_SESSIONS = 12
MAX_REQUESTS = 600
MAX_MUTATIONS = 60
MAX_JOBS = 8
MAX_EXPORTS = 30
MAX_JSON_DEPTH = 32
BUSY_MESSAGE = 'A calculation or export is running. Your saved work is retained. Please retry shortly.'
TTL = 3600
DISCLOSURE = ('Illustrative online version. Assumptions, labels and explanations you enter are processed on this server. '
              'Use only illustrative, non-confidential inputs. The example uses illustrative IMF and World Bank LIC-DSF template data for Macronia, which represents no actual country. '
              'Access expires one hour after entry. Server cleanup is targeted within another 75 seconds, or when you delete the visit; work is also lost on service restart. '
              'Download scenario files to keep your inputs. Downloaded files remain on your device. '
              'Own-workbook use and private journals are available only in the local app.')
EDITION_TITLE = 'LIC-DSF Scenario Tool: illustrative online version'
EDITION_NOTE = 'Illustrative online version for showing the design and collecting feedback. Use only illustrative, non-confidential inputs.'
POSTS = {'/api/example', '/api/save', '/api/chart-context', '/api/chart-text', '/api/calculate', '/api/compare', '/api/export', '/api/delete', '/api/export-jobs', '/api/export-cancel'}
GETS = {'/api/boot', '/api/workbook', '/api/scenario', '/api/job', '/api/export-status', '/api/export-result', '/api/export-current'}


class HostedWorkspace(Workspace):
    def __init__(self, owner, directory):
        self.owner = owner
        args = SimpleNamespace(data_dir=str(directory), calculation_lock=None, calculation_timeout=180,
            example=str(owner.workbook), example_sha256=OFFICIAL_EXAMPLE_SHA,
            example_label='Official illustrative example', illustrative_example=True,
            edition_title=EDITION_TITLE, edition_note=EDITION_NOTE)
        super().__init__(args)
        self.created = owner.clock()
        self.requests = self.mutations = self.exports = 0
        self.child = None
        self.export_child = None
        self.closed = False

    def load_example(self):
        # Hosting never downloads or populates a local-app workbook cache.
        return self.ingest(self.owner.workbook.read_bytes(), self.args.example_label)

    def inspection(self, sha):
        self.path(sha)
        return copy.deepcopy(self.owner.inspection)

    def context(self, sha):
        self.path(sha)
        if self.owner.context_cache is None:
            self.owner.context_cache = {key: value for key, value in super().context(sha).items()
                                        if key not in {'scenarios', 'chart_context'}}
        result = copy.deepcopy(self.owner.context_cache)
        result['scenarios'] = self.store.list_scenarios(sha)
        result['chart_context'] = self.store.get_chart_context(sha)
        return result

    def check_export_quota(self, data):
        # Count completed responses only. Reserve the final slot for a full packet;
        # busy/invalid/failed attempts do not consume it. The request cap still applies.
        packet = data.get('format') == 'zip'
        if self.exports >= MAX_EXPORTS or (not packet and self.exports >= MAX_EXPORTS - 1):
            raise ValueError('Chart and individual-download limit reached. Use Download briefing packet for the reserved final slot.'
                             if self.exports < MAX_EXPORTS else 'This visit has used all 30 chart and download slots.')
    def bounded_export(self, comparison, data, *, count_response=True):
        self.check_export_quota(data)
        if not self.owner.compute.acquire(blocking=False):
            raise ValueError(BUSY_MESSAGE)
        try:
            if data.get('format', 'json') == 'json':
                result = canonical(comparison).encode(), 'application/octet-stream', 'scenario-comparison.json'
            else:
                result = self._render_export(comparison, data)
            if self.closed:
                raise ValueError('The visit ended while the export was running. Return to the entry page.')
            if count_response:
                self.exports += 1
            return result
        finally:
            self.owner.compute.release()

    def _render_export(self, comparison, data):
        with tempfile.TemporaryDirectory(dir=self.directory, prefix='export-') as temporary:
            directory = Path(temporary)
            (directory / 'request.json').write_text(canonical({'comparison': comparison, 'data': data, 'parent_pid': os.getpid(), 'deadline_utc': time.time() + 60}), encoding='utf-8')
            child = subprocess.Popen([sys.executable, '-B', '-m', 'lic_dsf.hosted_export', temporary],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            self.export_child = child
            # The request owns this lock. Release it while the bounded leaf runs so
            # other visitors can receive busy responses and expiry/deletion can act.
            self.owner.lock.release()
            try:
                try:
                    child.wait(timeout=60)
                except BaseException:
                    child.kill(); child.wait(timeout=5)
                    raise ValueError('The export exceeded its time limit.')
            finally:
                self.owner.lock.acquire()
                self.export_child = None
            if self.closed:
                raise ValueError('The visit ended while the export was running. Return to the entry page.')
            if child.returncode:
                raise ValueError('The export could not finish within the service limits.')
            ctype, name = json.loads((directory / 'meta.json').read_text(encoding='utf-8'))
            return (directory / 'body').read_bytes(), ctype, name

    def path(self, sha):
        if sha != OFFICIAL_EXAMPLE_SHA:
            raise ValueError('Only the approved illustrative workbook is available online.')
        return self.owner.workbook

    def ingest(self, payload, label):
        # Defense in depth: even internal callers cannot register different bytes.
        if hashlib.sha256(payload).hexdigest() != OFFICIAL_EXAMPLE_SHA:
            raise ValueError('Only the approved illustrative workbook is available online.')
        self.store.register_workbook(OFFICIAL_EXAMPLE_SHA, 'Official illustrative example')
        return {'accepted': True, 'inspection': self.owner.inspection}

    def start_calculation(self, scenario_id):
        case = self.store.get_scenario(scenario_id)  # belongs to this visitor's database
        if len(self.jobs) >= MAX_JOBS:
            raise ValueError('This visit has reached its eight-calculation limit.')
        prepared = self.owner.prepared_cache.lookup(case['workbook_sha'], case['definition']) if self.owner.prepared_cache else None
        if prepared is not None:
            job_id = uuid.uuid4().hex
            run = self.store.record_run(scenario_id, prepared, expected_revision=case['revision'])
            self.jobs[job_id] = {'status': 'complete', 'run_id': run, 'scenario_id': scenario_id,
                                'evidence': prepared['evidence']}
            return {'job_id': job_id}
        if getattr(self.owner, 'export_queue', None) and self.owner.export_queue.has_waiting():
            raise ValueError('Chart exports are waiting. Saved inputs are retained; retry this calculation shortly.')
        if not self.owner.compute.acquire(blocking=False):
            raise ValueError(BUSY_MESSAGE)
        job_id = uuid.uuid4().hex
        self.jobs[job_id] = {'status': 'running', 'scenario_id': scenario_id}
        def execute():
            directory = self.directory / 'jobs' / job_id
            try:
                with self.owner.lock:
                    if self.closed:
                        return
                    directory.mkdir(parents=True, mode=0o700)
                request = directory / 'request.json'
                request.write_text(canonical({'workbook': str(self.path(case['workbook_sha'])),
                    'workbook_sha256': case['workbook_sha'], 'scenario': case['definition'],
                    'parent_pid': os.getpid(), 'deadline_utc': time.time() + 180}), encoding='utf-8')
                request.chmod(0o600)
                with self.owner.lock:
                    if self.closed:
                        return
                    self.child = subprocess.Popen([sys.executable, '-B', '-m', 'lic_dsf.hosted_worker', str(request)],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                try:
                    self.child.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    self.child.kill(); self.child.wait(timeout=5)
                    raise ValueError('Calculation time limit reached.')
                with self.owner.lock:
                    if self.closed:
                        return
                    if self.child.returncode:
                        raise ValueError('Calculation could not finish within the service limits.')
                    result = json.loads((directory / 'result.json').read_text(encoding='utf-8'))
                    source_hash = result.pop('run_hash')
                    result['evidence']['execution'] = {
                        'mode': 'fresh_calculation_for_visit', 'fresh_calculation_for_visit': True,
                        'calculated_result_hash': source_hash,
                    }
                    result['run_hash'] = digest(result)
                    run = self.store.record_run(scenario_id, result, expected_revision=case['revision'])
                    self.jobs[job_id] = {'status': 'complete', 'run_id': run, 'scenario_id': scenario_id, 'evidence': result['evidence']}
            except Exception:
                with self.owner.lock:
                    if not self.closed:
                        self.jobs[job_id] = {'status': 'failed', 'message': 'Calculation could not finish within the service limits. Saved inputs are retained.'}
            finally:
                shutil.rmtree(directory, ignore_errors=True)
                self.owner.compute.release()
        try:
            future = self.executor.submit(execute)
        except Exception:
            self.owner.compute.release()
            raise
        future.add_done_callback(lambda done: self.owner.compute.release() if done.cancelled() else None)
        return {'job_id': job_id}

    def close(self):
        self.closed = True
        if getattr(self.owner, 'export_queue', None):
            self.owner.export_queue.cancel_visitor(self)
        for child in (self.child, getattr(self, 'export_child', None)):
            if child and child.poll() is None:
                child.kill(); child.wait(timeout=5)
        self.executor.shutdown(wait=False, cancel_futures=True)
        shutil.rmtree(self.directory)


class HostedApplication:
    def __init__(self, root, workbook, origin, *, clock=time.monotonic, sweep=True, allow_loopback_http=False, prepare_teaching=False, workshop_test=False):
        from . import inspect_workbook
        self.origin = origin.rstrip('/')
        parsed = urlsplit(self.origin)
        local_test = allow_loopback_http and parsed.scheme == 'http' and parsed.hostname == 'localhost'
        if (parsed.scheme != 'https' and not local_test) or not parsed.netloc or parsed.path:
            raise ValueError('Configure one exact HTTPS origin.')
        self.host = parsed.netloc
        self.workbook = Path(workbook).resolve()
        if hashlib.sha256(self.workbook.read_bytes()).hexdigest() != OFFICIAL_EXAMPLE_SHA:
            raise ValueError('The official workbook identity does not match.')
        self.inspection = inspect_workbook(self.workbook)
        self.max_sessions, self.max_starts, self.max_hits = (25, 50, 1200) if workshop_test else (MAX_SESSIONS, 24, 240)
        self.prepared_cache = None
        if workshop_test and not prepare_teaching:
            raise ValueError('Provisional workshop mode requires prepared teaching results.')
        self.page = hosted_page()  # Fail startup if local-template copy has drifted.
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        # Hold an exclusive process lease before cleanup; never operate two replicas.
        import fcntl
        self.lease = (self.root / 'hosted.lock').open('a+b')
        fcntl.flock(self.lease.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.visitors = self.root / 'visitors'
        if self.visitors.exists():
            shutil.rmtree(self.visitors)
        self.visitors.mkdir(mode=0o700)
        self.clock = clock
        self.sessions = {}
        self.context_cache = None
        self.admissions = deque()
        self.hits = deque()
        self.lock = threading.RLock()
        self.compute = threading.BoundedSemaphore(1)
        self.stopped = threading.Event()
        self.cleanup_failed = False
        if prepare_teaching:
            try:
                from .hosted_cache import prepare
                self.prepared_cache = prepare(self.workbook, self.visitors)
            except BaseException:
                self.lease.close()
                raise
        from .hosted_queue import ExportQueue
        self.export_queue = ExportQueue(self)
        if sweep:
            threading.Thread(target=self._sweep, daemon=True).start()

    def _sweep(self):
        while not self.stopped.wait(5):
            with self.lock:
                try:
                    self.expire()
                except (OSError, subprocess.TimeoutExpired):
                    self.cleanup_failed = True

    def expire(self):
        for key, ws in list(self.sessions.items()):
            if self.clock() - ws.created >= TTL:
                ws.close(); del self.sessions[key]
        if getattr(self, 'export_queue', None):
            self.export_queue.expire()
        self.cleanup_failed = False

    def close(self):
        self.stopped.set()
        self.export_queue.stopping.set()
        self.export_queue.wake.set()
        with self.lock:
            for ws in self.sessions.values():
                ws.close()
            self.sessions.clear()
        self.export_queue.thread.join(timeout=5)
        if self.export_queue.thread.is_alive():
            raise RuntimeError('Export worker did not stop.')
        self.lease.close()

    def __call__(self, env, start_response):
        def respond(code, data, ctype='application/json', extra=()):
            if code in {429, 503}:
                extra = list(extra) + [('Retry-After', '3')]
            body = canonical(data).encode() if ctype == 'application/json' else data
            headers = [('Content-Type', ctype), ('Content-Length', str(len(body))), ('Cache-Control', 'no-store'),
                ('X-Content-Type-Options', 'nosniff'), ('Referrer-Policy', 'no-referrer'),
                ('Content-Security-Policy', "default-src 'self'; img-src 'self' blob:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"),
                ('Strict-Transport-Security', 'max-age=31536000')] + list(extra)
            start_response(str(code) + ' ' + HTTPStatus(code).phrase, headers)
            return [body]
        method, path = env.get('REQUEST_METHOD'), env.get('PATH_INFO', '')
        if env.get('HTTP_HOST') != self.host:
            return respond(403, {'error': 'Use the configured service address.'})
        if (method == 'GET' and path == '/' and env.get('HTTP_SEC_FETCH_MODE') == 'navigate'
                and env.get('HTTP_SEC_FETCH_DEST') == 'document'):
            return respond(200, landing(self.max_sessions, self.max_starts), 'text/html; charset=utf-8')
        origin = env.get('HTTP_ORIGIN')
        if (origin and origin != self.origin) or env.get('HTTP_SEC_FETCH_SITE') == 'cross-site':
            if (method == 'GET' and path == '/app'
                    and env.get('HTTP_SEC_FETCH_MODE') == 'navigate'
                    and env.get('HTTP_SEC_FETCH_DEST') == 'document'
                    and 'text/html' in env.get('HTTP_ACCEPT', '')):
                return respond(403, recovery_page(), 'text/html; charset=utf-8')
            return respond(403, {'error': 'Use this service in its own tab.'})
        if method == 'GET' and path == '/':
            return respond(200, landing(self.max_sessions, self.max_starts), 'text/html; charset=utf-8')
        if method == 'GET' and path.startswith('/fonts/') and path[7:] in {'Inter-Regular.otf', 'Inter-SemiBold.otf', 'IBMPlexSerif-SemiBold.otf'}:
            return respond(200, (Path(__file__).parent / path[1:]).read_bytes(), 'font/otf')
        if method == 'POST' and (origin != self.origin or env.get('CONTENT_TYPE') != 'application/json'):
            return respond(403, {'error': 'Use a same-origin JSON request.'})
        allowed = (method == 'GET' and path in GETS | {'/app'}) or (method == 'POST' and path in POSTS | {'/api/session'})
        if not allowed:
            return respond(404, {'error': 'This route is unavailable online. Own-workbook use stays local.'})
        payload = b''
        if method == 'POST':
            try:
                length = int(env.get('CONTENT_LENGTH', '0'))
            except ValueError:
                length = 0
            if not 0 < length <= MAX_BODY:
                return respond(413, {'error': 'Request size limit exceeded.'})
            payload = env['wsgi.input'].read(length)
            if len(payload) != length:
                return respond(400, {'error': 'Incomplete request.'})
            try:
                data = bounded_json(payload)
            except (ValueError, TypeError, RecursionError, UnicodeError):
                return respond(400, {'error': 'Use a valid finite JSON object with unique fields and nesting no deeper than 32 levels.'})
        # Serialize API admission, database operations and renderer access. Calculations
        # run in a single bounded child; no unbounded background queue is admitted.
        with self.lock:
            try:
                self.expire()
            except (OSError, subprocess.TimeoutExpired):
                self.cleanup_failed = True
                return respond(503, {'error': 'Temporary workspace cleanup is unavailable. Please return later.'})
            now = self.clock()
            while self.hits and self.hits[0] < now - 60:
                self.hits.popleft()
            if len(self.hits) >= self.max_hits and path not in {'/api/delete', '/api/export-cancel'}:
                return respond(429, {'error': 'Service request rate limit reached. Please wait a minute.'})
            if path not in {'/api/delete', '/api/export-cancel'}:
                self.hits.append(now)
            cookies = SimpleCookie()
            try:
                cookies.load(env.get('HTTP_COOKIE', ''))
                key = cookies['__Host-dsf'].value if '__Host-dsf' in cookies else ''
            except Exception:
                key = ''
            ws = self.sessions.get(key)
            if path == '/api/session':
                if payload != b'{"accept":true}':
                    return respond(400, {'error': 'Accept the illustrative server-processing disclosure first.'})
                if ws is None:
                    while self.admissions and self.admissions[0] < now - 3600:
                        self.admissions.popleft()
                    if len(self.admissions) >= self.max_starts:
                        return respond(429, {'error': 'Service visit-start limit reached. Please return later.'})
                    if len(self.sessions) >= self.max_sessions:
                        return respond(503, {'error': 'All visitor places are occupied. Please return later.'})
                    self.admissions.append(now)
                    key = secrets.token_urlsafe(32)
                    ws = HostedWorkspace(self, self.visitors / uuid.uuid4().hex)
                    self.sessions[key] = ws
                return respond(200, {'ready': True}, extra=[('Set-Cookie', '__Host-dsf=' + key + '; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=3600')])
            if ws is None:
                if path == '/app':
                    return respond(401, recovery_page(), 'text/html; charset=utf-8')
                return respond(401, {'error': 'Visit expired or unavailable. Return to the entry page to begin again.'})
            ws.requests += 1
            if ws.requests > MAX_REQUESTS and path not in {'/api/delete', '/api/export-cancel'}:
                return respond(429, {'error': 'This visit has reached its request limit. Downloaded files remain on your device.'})
            if path == '/app':
                return respond(200, self.page, 'text/html; charset=utf-8')
            if path != '/api/boot' and not secrets.compare_digest(env.get('HTTP_X_DSF_TOKEN', ''), ws.token):
                return respond(403, {'error': 'Reload your visitor tab.'})
            if path == '/api/delete':
                ws.close(); del self.sessions[key]
                return respond(200, {'deleted': True}, extra=[('Set-Cookie', '__Host-dsf=; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=0')])
            if method == 'POST' and path in {'/api/save', '/api/chart-context', '/api/chart-text'}:
                ws.mutations += 1
                if ws.mutations > MAX_MUTATIONS:
                    return respond(429, {'error': 'This visit has reached its saved-edit limit.'})
            if path in {'/api/compare', '/api/export', '/api/export-jobs'}:
                try:
                    if not isinstance(data, dict) or not isinstance(data.get('scenario_ids'), list) or not 1 <= len(data['scenario_ids']) <= 4:
                        raise ValueError()
                except (ValueError, TypeError):
                    return respond(400, {'error': 'Compare one to four calculated cases.'})
            if path == '/api/export-jobs':
                from .app import shareable, checked_comparison_request
                try:
                    request_key = data.get('request_key')
                    if not isinstance(request_key, str) or not 1 <= len(request_key) <= 64 or not all(c.isalnum() or c == '-' for c in request_key):
                        raise ValueError('Use a valid export request identifier.')
                    data = {k:v for k,v in data.items() if k != 'request_key'}
                    if not isinstance(data.get('format', 'json'), str) or data.get('format', 'json') not in {'json', 'svg', 'png', 'pdf', 'xlsx', 'zip'}:
                        raise ValueError('Choose a supported export format.')
                    if not all(isinstance(x, str) and 1 <= len(x) <= 64 for x in data.get('scenario_ids', [])) or not isinstance(data.get('comparator_id'), str):
                        raise ValueError('Use saved scenario identifiers from this visit.')
                    comparison = shareable(ws.comparison(checked_comparison_request(data, export=True)))
                    job_id = self.export_queue.submit(ws, comparison, copy.deepcopy(data), request_key)
                    if job_id is None:
                        return respond(503, {'error': 'The export queue is full. Please try again shortly.'})
                    return respond(202, {'job_id': job_id}, extra=[('Retry-After', '2')])
                except (ValueError, KeyError, TypeError) as error:
                    message = str(error) or 'The export could not be queued.'
                    if len(message) > 400 or '/' in message or '\\' in message:
                        message = 'The export could not be queued. Saved work is retained.'
                    return respond(409 if message == 'The chart context changed. Reload it before saving or exporting.' else 400, {'error': message})
                except Exception:
                    return respond(400, {'error': 'The export could not be queued. Saved work is retained; check the input.'})
            if path == '/api/export-current':
                key = self.export_queue.by_visitor.get(ws)
                state = self.export_queue.status(ws, key)
                return respond(200, state or {'status': 'none'}, extra=[('Retry-After', '2')])
            if path in {'/api/export-status', '/api/export-result', '/api/export-cancel'}:
                from urllib.parse import parse_qs
                key = data.get('job_id') if path == '/api/export-cancel' else parse_qs(env.get('QUERY_STRING', '')).get('id', [''])[0]
                if not isinstance(key, str) or not self.export_queue.own(ws, key):
                    return respond(404, {'error': 'This export is unavailable in this visit.'})
                if path == '/api/export-cancel':
                    self.export_queue.cancel(ws, key)
                    return respond(200, {'cancelled': True})
                state = self.export_queue.status(ws, key)
                if path == '/api/export-status':
                    return respond(200, state, extra=[('Retry-After', '2')])
                if state['status'] in {'queued', 'running'}:
                    return respond(503, {'error': 'Export is still waiting or running.'})
                if state['status'] != 'ready':
                    return respond(410, {'error': 'This export ended. Your saved scenarios remain available.'})
                try:
                    body, ctype, name = self.export_queue.take(ws, key)
                    return respond(200, body, ctype, [('Content-Disposition', 'attachment; filename="' + name + '"')])
                except ValueError as error:
                    return respond(400, {'error': str(error)})
            if path == '/api/export' and self.export_queue.has_waiting():
                return respond(429, {'error': 'Use the export queue while other exports are waiting.'})
            # Adapter invokes existing routes, never their socket/parser/authentication.
            handler_class = handler_for(ws)
            handler = handler_class.__new__(handler_class)
            handler.path = path + ('?' + env['QUERY_STRING'] if env.get('QUERY_STRING') else '')
            handler.headers = {'Content-Length': str(len(payload))}
            handler.rfile = io.BytesIO(payload)
            handler.connection = SimpleNamespace(settimeout=lambda value: None)
            handler.trusted_host = lambda: True
            handler.authorized = lambda: True
            output = []
            def send(code, data, ctype='application/json', attachment=None):
                if (ctype == 'application/json' and isinstance(data, dict) and
                        data.get('error') == 'The saved item could not be loaded. Refresh the workspace or upload the original again.'):
                    data = {'error': 'The saved item is unavailable in this visit. Reopen the official example or return to the entry page.'}
                output.extend(respond(code, data, ctype, [('Content-Disposition', 'attachment; filename="' + attachment + '"')] if attachment else []))
            handler.send = send
            if method == 'GET':
                handler.do_GET()
            else:
                handler.do_POST()
            return output


def bounded_json(payload):
    # Bound nesting before the recursive JSON decoder; brackets in strings do not count.
    text = payload.decode('utf-8')
    depth = 0
    quoted = escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in '[{':
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError('Too deep')
        elif char in ']}':
            depth -= 1
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate field')
            result[key] = value
        return result
    def finite(value):
        raise ValueError('Nonfinite number')
    def finite_float(text):
        value = float(text)
        if not math.isfinite(value):
            raise ValueError('Nonfinite number')
        return value
    value = json.loads(text, object_pairs_hook=unique, parse_constant=finite, parse_float=finite_float)
    if not isinstance(value, dict):
        raise ValueError('Object required')
    return value


def required_replace(page, old, new):
    if old not in page:
        raise ValueError('Hosted interface template changed; review its copy before serving.')
    return page.replace(old, new)


def entry_style():
    return '<style>body{font:18px system-ui;max-width:760px;margin:3vh auto;padding:24px;line-height:1.6;color:#2a2a2a;background:#fafaf7}h1{color:#143e5a;line-height:1.2}a{color:#143e5a}button,summary{font:inherit;cursor:pointer}button,.start{display:inline-block;padding:14px 22px;background:#143e5a;color:white;border:0;border-radius:7px;font-weight:600}button:disabled{opacity:.6}details{border:1px solid #ccc;padding:12px 18px;border-radius:7px;margin:20px 0}summary{font-weight:600}:focus-visible{outline:3px solid #0094bc;outline-offset:3px}.notice{border-left:4px solid #0094bc;padding:10px 16px;background:#edf6f8}#status{font-weight:600}small{font-size:15px}.callout{border-left:6px solid #143e5a;background:white;padding:4px 20px 8px;margin:20px 0;border-radius:0 7px 7px 0}.callout h2{color:#143e5a;font-size:1.15em;margin:12px 0 4px}.limits{margin-top:28px}.lead{font-size:20px;line-height:1.5;margin:0 0 8px}</style>'


def recovery_page():
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Start a new illustrative visit</title>'+entry_style()+'<main><h1>Start a new illustrative visit</h1><p>This visit is unavailable in this tab or has expired. Return to the entry page to begin again.</p><p>Server work is temporary. Files already downloaded remain on your device.</p><a class="start" href="/">Return to the start</a></main></html>').encode()


def landing(max_sessions=MAX_SESSIONS, max_starts=24):
    return ('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Try the LIC-DSF scenario tool</title>'''+entry_style()+'''<main><h1>Try the LIC-DSF scenario tool</h1><p class="lead">Using a fictional example country, see how a debt-financed public investment could change its debt outlook compared with No investment, then download a briefing you can share.</p><section class="callout"><h2>What this site is</h2><p>The <a href="https://github.com/Teal-Insights/lic-dsf-scenario-tool">LIC-DSF Scenario Tool</a> is open-source software that runs locally on your own computer, so ministries never need to share private data. This site is an illustrative online version. It shows how the tool works and collects design feedback: <a href="mailto:lte@tealinsights.com?subject=LIC-DSF%20walkthrough%20feedback">Send design feedback</a>.</p><p>In real use, analysts work with their own completed DSA workbooks, which are often sensitive. This site never asks for one. It uses the template&rsquo;s illustrative data, relabelled here as a fictional country, Macronia, which does not represent any actual country.</p></section><p><strong>Illustrative example.</strong> Not an IMF or World Bank product. Do not enter confidential information. Your visit expires after one hour.</p><p>The example data come from the joint IMF and World Bank LIC-DSF template, published by the World Bank. In real use, an analyst starts from their own finished baseline DSA.</p><p><strong>Guided example:</strong> compare two investment teaching cases with No investment.</p><p>You will: load the example, review the baseline, load and calculate the three teaching cases (No investment and the two investment cases), then compare them and download a briefing packet.</p><button id="begin">Start an illustrative visit</button><p id="status" role="status"></p><details class="limits"><summary>Limits and privacy</summary><p>Explore alternative macroeconomic assumptions, compare debt outcomes and prepare a briefing with charts and data. Try the official illustrative workbook and ready-made teaching cases before downloading the app.</p><div class="notice"><strong>Early experimental preview.</strong> Developed iteratively with stakeholder co-design. Not an official IMF or World Bank product.</div><p>''' + DISCLOSURE + '''</p><p>Each visit has a separate temporary workspace on this server. Operators can access server data. Do not enter confidential information or private notes.</p></details><details><summary>Service limits and how calculations work</summary><p>This pilot admits at most MAX_VISITS simultaneous visits and MAX_STARTS new visits per hour. Each visit permits eight calculations, 60 saved edits and 30 completed exports. A chart pair uses two slots; the final slot is reserved for the briefing packet.</p><p>One new calculation or export runs at a time. Charts and packets wait automatically in a queue, with one outstanding export per visit. Waiting stops after ten minutes; ready downloads expire after one minute. You can cancel. Changed inputs take longer than the teaching cases and may need a retry when the service is busy.</p><p>Exact prepared teaching inputs may reuse results calculated at service startup; the evidence identifies reuse. Changed numerical inputs run the calculator. There are no accounts or retained history.</p></details><p><a href="https://github.com/Teal-Insights/lic-dsf-scenario-tool/releases/tag/v0.1.0-alpha.2">Download the local app for your own workbook</a></p></main><script>if(new URLSearchParams(location.search).get('deleted')==='1')document.getElementById('status').textContent='Your visit was deleted. You can start a new illustrative visit.';document.getElementById('begin').onclick=async()=>{const b=document.getElementById('begin'),s=document.getElementById('status');b.disabled=true;s.textContent='Starting your illustrative visit…';try{const r=await fetch('/api/session',{method:'POST',headers:{'Content-Type':'application/json'},body:'{"accept":true}'});if(r.ok)location.href='/app';else s.textContent=(await r.json()).error;}catch{s.textContent='The service could not be reached. Please try again.';}finally{b.disabled=false;}};</script></html>''').replace('MAX_VISITS',str(max_sessions)).replace('MAX_STARTS',str(max_starts)).encode()


def hosted_page():
    page = (Path(__file__).parent / 'web.html').read_text(encoding='utf-8')
    # Keep inert IDs needed by shared wiring; local controls cannot accept input.
    page = required_replace(page, '<div class="row"><div class="field"><label for="file">', '<div class="row" hidden inert><div class="field"><label for="file">')
    page = required_replace(page, '<details><summary>Private reasoning journal</summary>', '<details id="privateJournal" hidden inert><summary>Private reasoning journal</summary>')
    page = required_replace(page, '<textarea id="reasoning"', '<fieldset disabled><textarea disabled id="reasoning"')
    page = required_replace(page, '<button id="saveReasoning">', '<button disabled id="saveReasoning">')
    page = required_replace(page, '<div id="reasoningHistory" class="small"></div></details>', '<div id="reasoningHistory" class="small"></div></fieldset></details>')
    page = required_replace(page, '<body>', '<body><aside class="card"><strong>Illustrative online version</strong><p class="notice">This is an illustrative online version of the <a href="https://github.com/Teal-Insights/lic-dsf-scenario-tool" target="_blank" rel="noopener noreferrer" data-hint="Opens the project page in a new tab. Get the desktop app there to work with your own DSA workbook.">LIC-DSF Scenario Tool</a>, which is meant to run locally on your own computer. In real use, analysts work with their own, often sensitive, DSA workbooks; this site uses illustrative IMF and World Bank LIC-DSF template data for Macronia, which represents no actual country. <a href="mailto:lte@tealinsights.com?subject=LIC-DSF%20walkthrough%20feedback" data-hint="Opens an email to the developers. Tell us what was unclear, missing or wrong.">Send design feedback</a>.</p><details class="help"><summary><span data-hint="Visit limits (one hour, eight calculations, 30 downloads) and what the server keeps.">Service limits and privacy</span></summary><p>' + DISCLOSURE + '</p><p>When prepared teaching results are enabled, exact teaching inputs reuse results calculated at service startup. They are not freshly calculated for this visit; the result evidence records reuse. Changed numerical inputs run the calculator. Chart and packet rendering run one at a time; the interface waits automatically and lets you cancel.</p><p>Each chart pair uses two of the 30 chart/download slots. The final slot is reserved for Download the briefing packet. Charts and packets wait automatically in a bounded queue. You can cancel the wait; saved scenarios are retained.</p></details><div id="exportWaitPanel" class="hidden"><p id="exportWaitStatus" role="status" aria-live="polite"></p><button id="cancelQueuedExport" type="button" data-hint="Stops drawing these charts or preparing this download. Your saved and calculated cases are kept.">Cancel</button></div></aside>')
    page = required_replace(page, '</head>', '<style>#exampleButton{scroll-margin-top:120px}#exportWaitPanel{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);width:min(600px,calc(100% - 32px));padding:12px 16px;border:1px solid var(--line);border-radius:8px;background:var(--pale);box-shadow:0 4px 18px #0002;z-index:20;display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px}#exportWaitStatus{margin:0;flex:1 1 240px}#cancelQueuedExport{margin-left:auto}#upload .row:has(#file),#file,#uploadButton,#privateJournal,#editionNote,#exampleDisclosure,#exampleDownloadHelp{display:none!important}label[data-hint],span[data-hint]{text-decoration:underline dotted;text-underline-offset:3px;cursor:help}#cancelQueuedExport[data-hint]::after{top:auto;bottom:calc(100% + 6px);left:auto;right:0}.end-visit{margin:0 0 14px}#deleteVisit{background:none;border:0;padding:0;color:inherit;font-weight:400;text-decoration:underline;text-underline-offset:3px}#deleteVisit[data-hint]::after{top:auto;bottom:calc(100% + 6px)}body:has(#exportWaitPanel:not(.hidden)) footer{padding-bottom:170px}</style></head>')
    page = required_replace(page, 'Scenarios are saved separately on this computer.', 'Online scenarios are stored temporarily on the server for this visit.')
    page = required_replace(page, 'Start by uploading your workbook or trying the illustrative example.', 'Start here: click Load the example in step 1.')
    page = required_replace(page, '</body>', '''<script>document.getElementById('deleteVisit').onclick=deleteHostedVisit;document.querySelector('#upload .row').hidden=true;</script></body>''')
    page = required_replace(page, 'This is a local, deterministic calculation tool.', 'This is a deterministic calculation tool.')
    page = required_replace(page, 'calculations then run locally.', 'this online mode calculates on the server.')
    page = required_replace(page, 'Workbooks and scenario revisions stay in this local workspace', 'Illustrative scenario revisions are processed and temporarily stored on this server')
    page = required_replace(page, 'Journal entries are retained locally as revisions. They are excluded from shared exports.', 'Private journals are unavailable online. Use the local application for private notes.')
    page = required_replace(page, 'Keep private notes in the private journal.', 'Do not enter private notes online.')
    page = required_replace(page, 'Bring prepared assumptions into an editable draft, or share a saved case with someone using the exact same workbook.', 'Import only illustrative assumptions for this exact example. Import is read in your browser; saving sends its inputs, label and explanations to the server.')
    page = required_replace(page, 'Choose your completed copy of the supported', 'In the desktop app, this is where you would upload your own completed DSA workbook, or reopen one saved on your computer. This web version cannot do that, so it uses the official illustrative example instead: the most recent version of the')
    page = required_replace(page, 'Choose your completed workbook or try the illustrative example.', 'Start here: click Load the example in step 1.')
    # First steps for a first-time visitor: start the example, look over the baseline, load a teaching case.
    page = required_replace(page, '2. Check your workbook baseline', '2. Review the baseline')
    page = required_replace(page, 'The table shows the baseline values from your workbook. Check that its years and values are the ones you intended to use.', 'These are the Macronia starting debt ratios before any change.')
    page = required_replace(page, 'This records your review for this visit. It is separate from calculation or Excel verification.', 'Optional. Ticking it marks step 2 as done; it changes no numbers.')
    page = required_replace(page, "'Check that the projection years and baseline values match your workbook.'", "'Optional: tick the box in step 2 once you have looked over the Macronia baseline. Then save and calculate a case in step 3.'")
    page = required_replace(page, 'Continue to create a scenario', 'Continue to step 3: load a teaching case')
    page = required_replace(page, "'Edit an input, save the scenario, then calculate to see both chart views.'", "'In step 3, load a teaching case (or edit inputs), then Save scenario and Calculate.'")
    page = required_replace(page, "'Edit assumptions'", "'Load a teaching case'")
    page = required_replace(page, "'Edit your first scenario'", "'Load teaching case 1'")
    page = required_replace(page, 'These inputs correspond to the LIC-DSF <strong>Customized Scenario</strong> tabs.', '<strong>New here?</strong> Follow steps a to e in <a href="#builtinInvestment">Try an illustrative investment</a> below. These inputs correspond to the LIC-DSF <strong>Customized Scenario</strong> tabs.')
    page = required_replace(page, "status('Illustrative inputs loaded. No file import was needed. Review, save and calculate; your saved cases are unchanged.'", "status('Teaching case loaded but not saved. Next: click Save scenario in the bar at the bottom of the screen, then Calculate and show results.'")
    # One calculated case compares with itself (all zeros): point to teaching case 2 before any download.
    page = required_replace(page, "'Only one case is compared, so every difference is zero. Save and calculate a second case in step 3.'", "'Only one case is compared, so every difference is zero. Load teaching case 2 in step 3, then Save scenario and Calculate.'")
    page = required_replace(page, "'Only one case is compared, so every difference is zero. Calculate a second case in step 3 before downloading.'", "'Only one case is compared, so every difference is zero. Load and calculate teaching case 2 in step 3 before downloading.'")
    page = required_replace(page, 'One case is compared with itself, so every difference is zero. Save and calculate a second case, then select both in step 4, to see differences.', 'One case is compared with itself, so every difference is zero. In step 3, load teaching case 2, then Save and Calculate it; it joins this comparison automatically.')
    page = required_replace(page, 'Only one case is compared, so every difference is zero: calculate a second case before downloading.', 'Only one case is compared, so every difference is zero: load and calculate teaching case 2 in step 3 before downloading.')
    page = required_replace(page, "'Not re-checked this visit'", "'Optional, not ticked'")
    # The template file itself carries the sample's real country labels; the online version never offers it.
    page = required_replace(page, '</a>. <a href="https://thedocs.worldbank.org/en/doc/f0ade6bcf85b6f98dbeb2c39a2b7770c-0360012025/original/LIC-DSF-IDA21-Template-08-12-2025-vf.xlsm">Download the supported template</a> (file version 08-12-2025, called IDA21). Other template versions are not supported by this release.', '</a> (file version 08-12-2025, called IDA21).')
    page = required_replace(page, 'Choose the official illustrative example or upload a supported workbook in step 1 to begin.', 'Load the example in step 1 to begin.')
    page = required_replace(page, '<span>1 Upload</span>', '<span>1 Load the example</span>')
    page = required_replace(page, 'Local workspace', 'Temporary server workspace')
    page = required_replace(page, '<div id="caseList"', '<details class="help"><summary data-hint="Explains a gap that exists before any investment, so you do not count it as a benefit.">Why can Reference baseline and No investment differ?</summary><p>The official illustrative workbook already uses different domestic-debt paths in its baseline and customized calculations. No investment follows the customized starting point. Compare investment cases with No investment; the pre-existing gap from Reference baseline is not an investment benefit.</p></details><div id="caseList"')
    page = required_replace(page, 'First use downloads the official example from the World Bank. After loading it, this copy works offline. No workbook is uploaded to us. If the download fails, check your internet connection and try again, or choose a separately downloaded official workbook.', 'This visit uses the exact official illustrative workbook already configured on the server. No download or local cache is needed. Calculations and saved work stay on the server until this visit ends.')
    page = required_replace(page, 'Try the official illustrative example or upload your completed workbook to get started.', 'Load the example in step 1 to get started.')
    page = required_replace(page, 'Go to upload', 'Go to step 1')
    page = required_replace(page, 'Upload the exact original workbook used to create it; do not rename or edit the file fingerprint.', 'Use the local app for that workbook, or import assumptions for this exact illustrative example; do not edit the file fingerprint.')
    page = required_replace(page, 'your uploaded workbook', 'the official illustrative workbook')
    page = required_replace(page, 'you do not need to upload it again', 'its illustrative scenarios stay available until this visit expires')
    page = required_replace(page, ' Edit the heading or the shared explanations, apply, then refresh both views.', ' Your saved comparison is retained. If the preview quota is reached, download the briefing packet instead; if busy, retry shortly.')
    page = required_replace(page,
        "const blobs=await Promise.all(['standard','briefing'].map(async view=>{const response=await request('/api/export',{...data,view,format:'svg',metric:$('chartMetric').value},true);return await response.blob();}));",
        "const blobs=[];for(const view of ['standard','briefing']){const response=await request('/api/export',{...data,view,format:'svg',metric:$('chartMetric').value},true,'charts');blobs.push(await response.blob());}")
    page = required_replace(page, 'Calculating… this usually takes about half a minute. You can keep editing; a newer draft will need its own calculation.', 'Calculating and drawing the charts…')
    page = required_replace(page, 'Calculating your saved scenario. When it finishes, both chart views are ready in step 5.', 'Calculating and drawing the charts…')
    # Walkthrough UX: fine print to Notes and Glossary, step purposes, hints, plain step 3 path.
    page = required_replace(page, '<div class="field"><label for="workbookSelect"', '<div class="field hidden"><label for="workbookSelect"')  # S1d
    page = required_replace(page, "'Illustrative draft loaded. Review the inputs, then save and calculate this case.'", "'Teaching case loaded, not saved yet. Click Save scenario, then Calculate and show results.'")  # H3
    page = required_replace(page, '<div class="notice warning"><strong>Early-stage preview.</strong> This version supports one World Bank LIC-DSF template and a limited set of debt indicators. Results are calculated by this tool; fresh Excel verification remains pending. We are developing this tool iteratively and welcome stakeholder feedback and co-design. <a href="mailto:lte@tealinsights.com?subject=LIC-DSF%20Scenario%20Tool%20preview%20feedback">Give feedback</a> (please leave confidential data out).</div>', '')  # FP-E1
    page = required_replace(page, '<div class="purpose"><p><strong>What can I use this for?</strong> Start with your completed DSA workbook, change assumptions using its Customized Scenario inputs, and save alternatives to compare and explain.</p><p><strong>What does it cover?</strong> The supported macroeconomic adjustments and external financing terms. It does not estimate investment benefits or produce a complete official DSA or risk rating.</p><a href="#methodology">How it works: purpose, assumptions and methodology</a></div>', '<p class="small"><a href="#methodology">How this tool works, limits and glossary</a></p>')  # FP-E2
    page = required_replace(page, '<div class="mini-flow" aria-label="How assumptions become a briefing"><div><strong>1. Your workbook</strong><span>Keep its reference baseline</span></div><div><strong>2. Alternative assumptions</strong><span>Adjust the Customized Scenario inputs</span></div><div><strong>3. Debt outcomes</strong><span>Compare cases and explain your choices</span></div></div>', '')  # FP-E3
    page = required_replace(page, '<p class="small">Your original workbook is preserved. ', '<p class="small" hidden>')  # FP-E4
    page = required_replace(page, '<details><summary>How do I know this is the same workbook?</summary><p>A file fingerprint lets you and a colleague check whether you are using the same exact workbook. The tool uses it to keep scenarios with the right source file.</p><p>Renaming a file leaves the fingerprint unchanged; editing or resaving it can change it. It does not show whether the assumptions or calculations are correct.</p><p class="small">Full file fingerprint (SHA-256):</p><code>${esc(sha)}</code></details>', '')  # FP-E5
    page = required_replace(page, '<details class="help"><summary>What do PV, PPG and percentage points mean?</summary><p><strong>PV</strong> means present value: future debt payments expressed in today’s value using the framework discounting assumptions. <strong>PPG</strong> means public and publicly guaranteed debt. <strong>pp</strong> means percentage points: 30.00% to 29.84% is a fall of 0.16 percentage points. The ratio’s denominator is shown beside each indicator.</p></details>', '')  # FP-E6
    page = required_replace(page, '<details><summary>About this file and the checks</summary><p><strong>File fingerprint:</strong> a unique reference for this exact workbook. The tool uses it to keep scenarios with the correct file. It does not show whether the assumptions or calculations are correct.</p><p><strong>Workbook checks:</strong> the expected sheets, input labels and layout were found. That does not certify every formula change.</p><p><strong>Calculation checks:</strong> when you calculate a scenario, the tool checks selected supplied values against those saved in the workbook. A fresh calculation in Microsoft Excel is a separate check and remains pending.</p></details>', '')  # FP-E7
    page = required_replace(page, '\'<p class="small">\'+sourceLabel+\'</p><div class="scroll">', '\'<div class="scroll">')  # FP-E8
    page = required_replace(page, '<p class="small">Only the years shown are reported in this version. <a href="#methodology">See output coverage and interpretation limits.</a></p>', '')  # FP-E9
    page = required_replace(page, '<p><strong>A teaching example, not real investment modeling.</strong> Explore upfront costs, assumed later benefits and financing costs with the official illustrative workbook. These assumptions are not forecasts, estimated returns or a promise of large investment returns.</p>', '<p>Three prepared Macronia cases: <strong>1. No investment</strong> is the comparison case; <strong>2</strong> and <strong>3</strong> are investment cases with the same financing terms and a larger or a smaller assumed benefit. Teaching assumptions, not forecasts.</p>')  # FP-E10
    page = required_replace(page, ' Your separate private journal is never copied here.', '')  # FP-E11
    page = required_replace(page, "run?.current?'Current calculation available. Fresh Excel verification pending.'", "run?.current?'Current calculation available.'")  # FP-E12
    page = required_replace(page, "currentRun?'Current calculation available. Fresh Excel verification pending.'", "currentRun?'Current calculation available.'")  # FP-E13
    page = required_replace(page, " so no recalculation is needed. Fresh Excel verification pending.'", " so no recalculation is needed.'")  # FP-E14
    page = required_replace(page, "'Calculated · Excel check pending'", "'Calculated'")  # FP-E15
    page = required_replace(page, '\'<div class="notice warning"><strong>Calculated; fresh Excel verification pending.</strong> Selected checks against values saved in the starting workbook matched. These changed scenarios have not been freshly recalculated and compared in Microsoft Excel. Outputs cover selected years.</div><details class="help"><summary>What has been checked, and what is still pending?</summary><p><strong>Source and layout:</strong> the workbook passed the supported layout checks. Its file fingerprint keeps the analysis tied to that exact file; it does not certify every formula.</p><p><strong>Saved-value checks:</strong> selected values already stored in the starting workbook matched the tool’s calculations. This is a consistency check, not fresh verification of the changed scenarios.</p><p><strong>Fresh Excel comparison:</strong> still pending for these results. That would mean recalculating the same changed scenarios in Microsoft Excel and comparing the outputs. Neither kind of calculation check establishes that the economic assumptions are realistic.</p></details>\'', "''")  # FP-E16
    page = required_replace(page, '<details class="help"><summary>Does a lower debt ratio mean the plan is better?</summary><p>A lower ratio under one set of assumptions is a comparison result, not a verdict on the whole plan. Review the other indicators, financing costs and availability, and the size and timing of assumed benefits. This view reports selected years, so it cannot identify the annual peak or first threshold crossing. Compare a smaller or delayed benefit as well as the central case.</p><p><strong>pp</strong> means percentage points: 30.00% to 29.84% is a fall of 0.16 percentage points. <strong>PV</strong> is present value; <strong>PPG</strong> is public and publicly guaranteed debt.</p></details>', '')  # FP-E17
    page = required_replace(page, " This is not a judgment about the plan. All selected alternatives are included. Fresh Excel verification pending.'", " All selected alternatives are included.'")  # FP-E18
    page = required_replace(page, "'Both views are ready. Same cases, assumptions and comparison. Fresh Excel verification is pending.'", "'Both views are ready. Same cases, assumptions and comparison.'")  # FP-E19
    page = required_replace(page, '<div class="notice" id="comparisonGuide"><strong>Compare with the selected scenario.</strong> The workbook’s reference baseline and a calculated customized scenario can differ, even with zero macro adjustments. Choose a comparison case that isolates the assumptions you want to examine. Check macroeconomic paths and financing terms together. A gap from the reference baseline is not itself a policy effect.</div>', '<p class="small" id="comparisonGuide">No investment, the comparison case for the teaching cases, uses this example’s customized projections. Reference baseline is shown for context only: the gap between them reflects starting assumptions, not the investment.</p>')  # FP-E20
    page = required_replace(page, '<p class="small">PDFs include the shared explanations in an annex; PNGs contain charts only. Data and assumptions includes both cases’ inputs and explanations. Private filenames, internal scenario names and journal entries are excluded. Check the outward label and explanations before sharing.</p>', '')  # FP-E21
    page = required_replace(page, ' Your original workbook and private journal stay outside the packet.', '')  # FP-E22
    page = required_replace(page, 'The workbook reference baseline is also shown.', 'The workbook <span data-hint="Reference baseline: the workbook’s own baseline projection, before any customized scenario. Shown for orientation; it is not the comparison case.">reference baseline</span> is also shown.')  # FP-E24
    page = required_replace(page, '</section></main><footer>', '<details id="notesLimits"><summary>Notes, limits and verification</summary><p><strong>Early-stage preview.</strong> This version supports one World Bank LIC-DSF template (file version 08-12-2025, called IDA21) and six debt indicators. We are developing it iteratively; <a href="mailto:lte@tealinsights.com?subject=LIC-DSF%20Scenario%20Tool%20preview%20feedback">give feedback</a> (please leave confidential data out).</p><p><strong>Scope.</strong> The tool covers the supported macroeconomic adjustments and external financing terms. It does not estimate investment benefits or produce a complete official DSA or risk rating. The prepared investment cases are teaching examples, not forecasts or estimated returns.</p><p><strong>Verification status.</strong> Results are calculated by this tool. Selected values already saved in the starting workbook matched its calculations; that is a consistency check, not fresh verification of the changed scenarios. Recalculating the same changed scenarios in Microsoft Excel and comparing the outputs is still pending. Neither check establishes that the economic assumptions are realistic.</p><p><strong>Workbook checks.</strong> The expected sheets, input labels and layout were found; that does not certify every formula. The file fingerprint ties scenarios to this exact workbook; it does not show whether assumptions or calculations are correct.</p><p><strong>Reading a lower ratio.</strong> A lower ratio under one set of assumptions is a comparison result, not a verdict on the whole plan. Review the other indicators, financing costs and availability, and the size and timing of assumed benefits, and compare a smaller or delayed benefit as well as the central case.</p><p><strong>Exports.</strong> PDFs include the shared explanations in an annex; PNGs contain charts only. Data exports include each case’s inputs and explanations. Private filenames, internal scenario names and journal entries are excluded. Check outward labels and explanations before sharing.</p></details><details id="glossary"><summary>Glossary</summary><p><strong>PV</strong>: present value, future debt payments expressed in today’s value using the framework discounting assumptions. <strong>PPG</strong>: public and publicly guaranteed debt. <strong>pp</strong>: percentage points; 30.00% to 29.84% is a fall of 0.16 percentage points. Each indicator’s denominator is shown beside it.</p><p><strong>Reference baseline</strong>: the workbook’s own baseline projection, before any customized scenario. <strong>Comparison case</strong>: the case chosen under Measure changes against in step 4; difference columns and the policy view are measured from it. <strong>Teaching case</strong>: a prepared, complete set of Macronia inputs and shared explanations that loads as an unsaved draft.</p></details></section></main><footer>')  # FP-E26
    page = required_replace(page, '<button id="exampleButton" class="hidden"', '<button id="exampleButton" class="hidden primary"')  # S11-a
    page = required_replace(page, '>Try the official illustrative example</button>', '>Load the example</button>')  # S11-b
    page = required_replace(page, "$('exampleButton').textContent=boot.illustrative_example?'Try the official illustrative example':'Load '+boot.example_label;", "$('exampleButton').textContent=boot.illustrative_example?'Load the example':'Load '+boot.example_label;")  # S11-c
    page = required_replace(page, "(boot.example_requires_download?'Download and try the official example':'Try the official illustrative example')", "(boot.example_requires_download?'Download and try the official example':'Load the example')")  # S11-d
    page = required_replace(page, '<h2>1. Choose your workbook</h2><p class="step-purpose">Load the DSA workbook that every later step reads from.</p>', '<h2>1. Load the example</h2><p class="step-purpose">Every later step reads from this example workbook.</p>')  # S11-e
    page = required_replace(page, '<a id="step1" href="#upload" data-hint="Start here: load the workbook that every later step reads from.">', '<a id="step1" href="#exampleButton" data-hint="Goes to the Load the example button in step 1. Click that button to open the example.">')  # S11-m
    page = required_replace(page, '<a id="nextStepLink" href="#upload"', '<a id="nextStepLink" href="#exampleButton"')  # S11-n
    page = required_replace(page, "const ids=['upload','baseline','scenario','compare','briefing'];", "const ids=['exampleButton','baseline','scenario','compare','briefing'];")  # S11-o
    page = required_replace(page, "has?'✓ Workbook loaded':'Start here'", "has?'✓ Example loaded':'Start here'")  # S11-q
    page = required_replace(page, 'Choose a workbook to see its projection years and baseline debt indicators.', 'Load the example in step 1 to see its projection years and baseline debt indicators.')  # S11-r
    page = required_replace(page, 'Choose or reopen a workbook in step 1 to see its saved scenarios.', 'Load the example in step 1 to see its saved scenarios.')  # S11-s
    page = required_replace(page, 'Teal Insights · MIT-licensed open-source software · Work in progress', '<p class="end-visit"><button id="deleteVisit" type="button" data-hint="Erases this visit from the server now and returns to the start page. Download anything you want first.">Delete my work and return to the start</button></p>Teal Insights · MIT-licensed open-source software · Work in progress')  # S13-b
    page = required_replace(page, 'invalidInput(input,`Another case already uses the legend label “${clash.label}”. Choose a distinct label so both can appear on one chart.`)', 'invalidInput(input,knownRuns.get(clash.id)?.current?`${clash.label} is already saved in this visit. Open step 4 to include it in a comparison. To keep a second copy, give it a different legend label.`:`${clash.label} is already saved in this visit but not calculated yet. Open it from step 4 and click Calculate and show results. To keep a second copy, give it a different legend label.`)')  # S9-hosted
    page = required_replace(page, '</body>', '<script>' + (Path(__file__).parent / 'hosted_wait.js').read_text(encoding='utf-8') + '</script></body>')
    return page.encode()


def create_app():
    return HostedApplication(os.environ['DSF_DATA_DIR'], os.environ['DSF_OFFICIAL_WORKBOOK'], os.environ['DSF_ORIGIN'], prepare_teaching=os.environ.get('DSF_PREPARED_CACHE', '1') == '1', workshop_test=os.environ.get('DSF_WORKSHOP_TEST', '0') == '1')
