# Application architecture

The application runs on one computer. A loopback-only HTTP service serves the bundled browser page; workbook intake, scenario persistence, calculations and chart exports run locally. There is no required application account, hosted upload or telemetry service.

The public in-browser application is served at `https://d3iptw2fvdc3fp.cloudfront.net/`. CloudFront reads a private S3 bucket over HTTPS. `/` and `/app` are the five-step workspace, and `/index.html` is the smaller calculation page. The workspace shows one of the five steps at a time. The outlined step is the page on screen. The header suggestion and **Next** on that page name the same step. Pyodide in the tab runs the page and `calculate`. The analyst's workbook and saved scenarios stay in the browser profile for that address. The checked official template is one of the stored files.

```mermaid
flowchart TD
    D[User selects official example] --> K{Verified local copy?}
    K -->|Available| I[Identity and compatibility checks]
    K -->|Missing| P[HTTPS download from World Bank]
    P --> H[Exact size and SHA-256 check]
    H --> I
    U[Local workbook selection] --> I
    I --> W[Preserved workbook copy]
    I --> E[Scenario editor]
    T[Bundled teaching inputs for exact example] --> E
    E --> S[Saved revisions and private journal]
    S --> C[Bounded calculation worker]
    W --> C
    C --> R[Saved numerical record and evidence]
    R --> V[Comparison and two chart views]
    V --> X[Selected PDF, PNG and JSON exports]
```

The diagram includes the optional external example-download route and the local analytical workflow. A user-triggered download sends no analytical workbook, assumptions, results or notes; the publisher receives ordinary connection metadata. A cached example is checked before reuse, and a changed or damaged copy is refused. Loading a prepared case opens an editable unsaved draft; it does not save or calculate automatically. Source installation can also download public dependencies. These descriptions are not a completed offline/network or security audit. Operating-system services, the browser and other software on the computer have their own network behaviour.

## Boundaries

| Component | Responsibility |
| --- | --- |
| `workbooks.py` | Bound and inspect workbook packages, identify bytes, read supported layout and caches |
| `official_example.py` | Fetch the fixed HTTPS publisher file on user action; restrict redirects and verify size and SHA-256 |
| `illustrative.py` and `illustrative_cases/` | Load integrity-checked teaching inputs only for the exact official workbook and years |
| `scenarios.py` | Normalize complete customized inputs and financing terms |
| `engine.py` | Calculate selected outputs with the generated library and attach explicit evidence |
| `calculation_detail.py` | Keep a failed calculation's stable code, and name the engine message and worksheet cell when that text is safe to show |
| `store.py` | Preserve revisions and reasoning, migrate the known schema, save per-workbook outward context, validate identities and refuse stale runs |
| `chart_context.py` | Validate explicit outward text and its full source/revision binding |
| `app.py` and `web.html` | Local interaction, request checks, immutable upload copies and selected export fields |
| `worker.py` | Foreground calculation with parent-liveness and deadline checks |
| `poc/browser/` | In-browser application, including the public address `https://d3iptw2fvdc3fp.cloudfront.net/`. Pyodide runs the same page and `calculate` function in the tab. The static server does not receive the analyst's workbook |
| `charts.py` | Two presentation views over the same saved numerical record; no recalculation |

The original source workbook is not overwritten. Runtime data and diagnostic records belong outside source and package directories. A calculation that fails in the local or in-browser workspace keeps its stable error code and can also show the engine message and the worksheet cell for the rejected input. That diagnostic can contain a workbook value. It is not part of a briefing export. A saved revision binds its workbook and complete inputs; a worker completing after an edit cannot attach its result to the new revision. Chart view and saved context-label changes do not change calculations. Comparison/export reads the saved context and numerical records from the same database snapshot and checks the client’s expected source and context revision. No label is inferred from an internal filename or journal.

Chart text (legend labels plus heading) is saved through one store transaction so that a refused heading or a concurrent change cannot leave a partially applied set of labels. The parent application serializes calculation requests and enforces a deadline. The worker adds its own lifetime checks. These controls have a bounded foreground-worker scope; they are not a general process supervisor or a guarantee against an uninterruptible operating-system failure. Windows behaviour requires separate execution tests.

## Developer orientation

Run the focused component tests from the reviewed source with the declared dependencies installed. Test fixtures in the source must be synthetic and non-sensitive. Real workbook numerical receipts are separate evidence bound to exact source identities; do not commit private workbooks, workspaces, screenshots or logs as fixtures.

Before changing numerical behaviour, identify the supported input/output contract and preserve tolerances, error classes, baseline/comparator semantics and source provenance. A green interface test does not establish numerical correctness. Before changing export fields, test both intended content and exclusion of private labels, journal entries and paths.

See the [data contract](data-contract.md) for schema limits and [exchange/recovery guide](exchange-recovery.md) for backups. Public release requires a reviewed source inventory, dependency/asset rights, reproducible installation and independent acceptance; building a package alone does not establish readiness.

## Start developing from the installed source

1. Follow [source installation](source-installation.md), including a noneditable install into a dedicated environment. Keep data outside the source tree.
2. Run `python -m lic_dsf.app --help` and verify the imported package path with `python -c "import lic_dsf; print(lic_dsf.__file__)"`.
3. From the source root, run `python -m unittest discover -s tests -v`. With Node.js installed, run `python scripts/check_javascript.py` to execute every checked-in JavaScript suite. These JavaScript files are synthetic source/handler checks; neither launches a browser or calculates a workbook.
4. Run [the public tutorial](tutorial.md) against the installed package in a new data directory. Reinstall after source edits and restart before checking the installed behavior.

The package entry point `lic-dsf-scenario-tool` calls `lic_dsf.app:main`; `python -m lic_dsf.app` is the equivalent module route used in this guide. `web.html` is bundled as package data. The source distribution also includes documentation and schemas via `MANIFEST.in`; a wheel contains the runtime package, so retain the source documentation alongside it.

## Follow a change through the code

| Change | Begin here | Preserve or verify |
| --- | --- | --- |
| Supported workbook geometry | `ida21.py`, `workbooks.py` | Row labels, year mapping, cached values and explicit refusal of unsupported geometry |
| Example acquisition and teaching cases | `official_example.py`, `illustrative.py`, `app.py`, `web.html` | Explicit download, publisher restriction, exact input identity, unsaved-draft and private-journal preservation |
| Scenario definitions | `scenarios.py`, `contracts.py` | Complete finite paths, canonical units and financing relations |
| Numerical behavior | `engine.py` | Probe scope, first divergence, exact error classes and absolute tolerance `1e-6` |
| Shared explanations | `rationale.py`, `store.py` | Revision binding, integrity and separation from private journals |
| Comparison | `compare.py`, `store.py` | One workbook, current runs, explicit comparator and separate baseline channels |
| Browser workflow | `web.html`, `app.py` | Unsaved edits, current calculation state, paired previews and download contents |
| Chart export | `charts.py`, `chart_context.py` | Same saved numerical record, valid outward text, evidence on every page |
| Workspace persistence | `store.py` | Preserved old records, supported migrations and recoverable backups |

`schemas/scenario-v1.schema.json` describes numerical inputs. Comparison v3 adds outward labels, context and shared explanations around saved numerical records. `schemas/scenario-file-v1.schema.json` adds a separate input-only envelope for one exact-workbook case. The browser validates it and opens an unsaved draft; saving and calculating use the existing application routes. Downloads reread the saved revision and select only shared fields. These file contracts do not promise a stable third-party HTTP API. Application requests include a local session token and explicit workbook/context revision checks.

A code test, an installed browser test and an Excel comparison answer different questions. Preserve separate receipts for each. Review [contribution guidance](../CONTRIBUTING.md) and [publication boundaries](privacy-and-publication.md) before distributing a change.

[Documentation index](README.md)
