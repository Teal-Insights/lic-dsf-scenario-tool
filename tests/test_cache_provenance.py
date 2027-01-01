"""Saved-cache provenance detection, evidence, and export checks."""
from __future__ import annotations

import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from fastpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from lic_dsf import charts  # noqa: E402
from lic_dsf.app import shareable  # noqa: E402
from lic_dsf.briefing_pack import render_pack, tables, workbook_bytes  # noqa: E402
from lic_dsf.engine import calculate  # noqa: E402
from lic_dsf.ida21 import METRICS, probes  # noqa: E402
from lic_dsf.reader_guide import comparison_orientation  # noqa: E402
from lic_dsf.workbooks import check_archive, inspect_workbook  # noqa: E402
from test_briefing_pack import public_fixture  # noqa: E402

_EXT_NS = "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
_WB_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_CUSTOM_NS = "http://schemas.openxmlformats.org/officeDocument/2006/custom-properties"
_VT_NS = "http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"


def _make_package(folder, *, application=None, full_calc_on_load=None, prefixed_app=False, include_dsa_label=False):
    path = Path(folder) / "neutral.xlsm"
    calc_attr = f' fullCalcOnLoad="{full_calc_on_load}"' if full_calc_on_load is not None else ""
    workbook_xml = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<workbook xmlns="{_WB_NS}"><calcPr calcId="191029"{calc_attr}/></workbook>'
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("xl/workbook.xml", workbook_xml)
        archive.writestr("xl/_rels/workbook.xml.rels", "<Relationships/>")
        if application is not None:
            if prefixed_app:
                app_xml = (
                    f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    f'<ep:Properties xmlns:ep="{_EXT_NS}"><ep:Application>{application}</ep:Application></ep:Properties>'
                )
            else:
                app_xml = (
                    f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    f'<Properties xmlns="{_EXT_NS}"><Application>{application}</Application></Properties>'
                )
            archive.writestr("docProps/app.xml", app_xml)
        if include_dsa_label:
            custom_xml = (
                f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<Properties xmlns="{_CUSTOM_NS}" xmlns:vt="{_VT_NS}">'
                f'<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="2" name="DSALabel">'
                f'<vt:lpwstr>Neutral converter marker</vt:lpwstr></property></Properties>'
            )
            archive.writestr("docProps/custom.xml", custom_xml)
    return path


def _patch_workbook_metadata(source, dest, *, application, full_calc_on_load, add_dsa_label=False):
    app_pattern = re.compile(rb"(<(?:\w+:)?Application>)[^<]*(</(?:\w+:)?Application>)")
    calc_pattern = re.compile(rb"<((?:\w+:)?calcPr)\b([^>]*?)(/?)>")
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        names = set(src.namelist())
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.casefold() == "docprops/app.xml":
                data, count = app_pattern.subn(rb"\g<1>" + application.encode("utf-8") + rb"\g<2>", data)
                assert count == 1
            elif info.filename.casefold() == "xl/workbook.xml":
                def replace_calc(match):
                    tag, attrs, slash = match.groups()
                    cleaned = re.sub(rb'\s+fullCalcOnLoad="[^"]*"', b"", attrs)
                    if full_calc_on_load is not None:
                        cleaned += b' fullCalcOnLoad="' + full_calc_on_load.encode("ascii") + b'"'
                    return b"<" + tag + cleaned + slash + b">"
                data, count = calc_pattern.subn(replace_calc, data, count=1)
                assert count == 1
            dst.writestr(info, data)
        if add_dsa_label and "docProps/custom.xml" not in names:
            custom_xml = (
                f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<Properties xmlns="{_CUSTOM_NS}" xmlns:vt="{_VT_NS}">'
                f'<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="2" name="DSALabel">'
                f'<vt:lpwstr>Neutral converter marker</vt:lpwstr></property></Properties>'
            )
            dst.writestr("docProps/custom.xml", custom_xml)


class ArchiveCacheProvenanceTests(unittest.TestCase):
    def test_detects_dsa_converter_application_and_full_calc_on_load(self):
        with tempfile.TemporaryDirectory() as folder:
            for prefixed in (False, True):
                path = _make_package(
                    folder,
                    application="Teal Insights DSA converter",
                    full_calc_on_load="1",
                    prefixed_app=prefixed,
                    include_dsa_label=True,
                )
                package = check_archive(path)
                self.assertEqual(package["saved_cache_source"], "dsa_converter_excel_grapher")
                self.assertEqual(package["saved_cache_writer"], "Teal Insights DSA converter")
                self.assertTrue(package["full_calc_on_load"])

    def test_detects_dsa_converter_even_without_full_calc_on_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = _make_package(folder, application="Teal Insights DSA converter", full_calc_on_load=None)
            package = check_archive(path)
            self.assertEqual(package["saved_cache_source"], "dsa_converter_excel_grapher")
            self.assertEqual(package["saved_cache_writer"], "Teal Insights DSA converter")
            self.assertFalse(package["full_calc_on_load"])

    def test_clears_when_saved_in_excel_even_if_dsalabel_persists(self):
        with tempfile.TemporaryDirectory() as folder:
            for app_name in ("Microsoft Excel", "Microsoft Excel Online", "Microsoft Macintosh Excel"):
                for full_calc in (None, "0", "false"):
                    with self.subTest(app_name=app_name, full_calc=full_calc):
                        path = _make_package(
                            folder,
                            application=app_name,
                            full_calc_on_load=full_calc,
                            include_dsa_label=True,
                        )
                        package = check_archive(path)
                        self.assertEqual(package["saved_cache_source"], "excel")
                        self.assertEqual(package["saved_cache_writer"], app_name)
                        self.assertFalse(package["full_calc_on_load"])

    def test_detects_full_calc_on_load_pending_when_excel_flag_remains(self):
        with tempfile.TemporaryDirectory() as folder:
            for flag in ("1", "true"):
                path = _make_package(folder, application="Microsoft Excel", full_calc_on_load=flag)
                package = check_archive(path)
                self.assertEqual(package["saved_cache_source"], "full_calc_on_load_pending")
                self.assertEqual(package["saved_cache_writer"], "Microsoft Excel")
                self.assertTrue(package["full_calc_on_load"])

    def test_unknown_or_missing_application_never_echoes_arbitrary_string(self):
        with tempfile.TemporaryDirectory() as folder:
            for app_name in (None, "", "LibreOffice/PRIVATE_SENTINEL_789"):
                path = _make_package(folder, application=app_name, full_calc_on_load=None)
                package = check_archive(path)
                self.assertEqual(package["saved_cache_source"], "unknown")
                self.assertIsNone(package["saved_cache_writer"])
                self.assertFalse(package["full_calc_on_load"])
                self.assertNotIn("PRIVATE_SENTINEL_789", json.dumps(package))


class CalculationEvidenceProvenanceTests(unittest.TestCase):
    def _run_synthetic_calculate(self, package, warnings):
        probe_list = probes()
        sample_values = {
            p["id"]: ("High" if p["id"].startswith("sentinel:") else 25.0)
            for p in probe_list
        }

        class FakeSheet:
            def __init__(self, sheet_name):
                self.sheet_name = sheet_name

            def __getitem__(self, address):
                probe = next(p for p in probe_list if p["sheet"] == self.sheet_name and p["cell"] == address)
                return type("Cell", (), {"value": sample_values[probe["id"]]})()

        class FakeBook:
            def __getitem__(self, sheet_name):
                return FakeSheet(sheet_name)

            def close(self):
                pass

        with tempfile.TemporaryDirectory() as folder:
            wb_path = Path(folder) / "synthetic.xlsm"
            wb_path.write_bytes(b"synthetic-bytes")
            import hashlib
            sha = hashlib.sha256(b"synthetic-bytes").hexdigest()
            info = {
                "workbook_sha256": sha,
                "compatibility": {"status": "supported"},
                "first_projection_year": 2024,
                "input_years": list(range(2024, 2045)),
                "thresholds": {"ext_pv_gdp": 40.0},
                "warnings": list(warnings),
                "package": dict(package),
            }
            with patch("lic_dsf.engine.inspect_workbook", return_value=info), \
                 patch("lic_dsf.engine.engine_identity", return_value={"engine": "synthetic"}), \
                 patch("fastpyxl.load_workbook", return_value=FakeBook()), \
                 patch("lic_dsf.engine.load_model", return_value=object()), \
                 patch("lic_dsf.engine._sample", return_value=sample_values):
                return calculate(wb_path)

    def test_converter_cache_records_provenance_and_keeps_saved_cache_matched(self):
        result = self._run_synthetic_calculate(
            {
                "macro_part_present": False,
                "external_links_present": False,
                "saved_cache_source": "dsa_converter_excel_grapher",
                "saved_cache_writer": "Teal Insights DSA converter",
                "full_calc_on_load": True,
            },
            ["saved_cache_from_excel_grapher", "formula_changes_not_certified_by_structure"],
        )
        ev = result["evidence"]
        self.assertEqual(ev["calculation"], "computed_unverified")
        self.assertEqual(ev["saved_cache"], "matched")
        self.assertEqual(ev["saved_cache_source"], "dsa_converter_excel_grapher")
        self.assertEqual(ev["saved_cache_writer"], "Teal Insights DSA converter")
        self.assertTrue(ev["saved_cache_full_calc_on_load"])
        self.assertIn("saved_cache_from_excel_grapher", result["warnings"])

    def test_excel_cache_preserves_exact_existing_evidence_keys_and_warnings(self):
        result = self._run_synthetic_calculate(
            {
                "macro_part_present": False,
                "external_links_present": False,
                "saved_cache_source": "excel",
                "saved_cache_writer": "Microsoft Excel",
                "full_calc_on_load": False,
            },
            ["formula_changes_not_certified_by_structure"],
        )
        ev = result["evidence"]
        self.assertEqual(ev["saved_cache"], "matched")
        self.assertNotIn("saved_cache_source", ev)
        self.assertNotIn("saved_cache_writer", ev)
        self.assertNotIn("saved_cache_full_calc_on_load", ev)
        self.assertNotIn("saved_cache_from_excel_grapher", result["warnings"])
        self.assertNotIn("saved_cache_full_calc_on_load", result["warnings"])
        self.assertNotIn("saved_cache_writer_unverified", result["warnings"])


class ExportAndChartProvenanceTests(unittest.TestCase):
    def _converter_comparison(self, *, full_calc_on_load=True):
        c = public_fixture()
        for run in c["runs"]:
            run["result"]["evidence"]["saved_cache"] = "matched"
            run["result"]["evidence"]["saved_cache_source"] = "dsa_converter_excel_grapher"
            run["result"]["evidence"]["saved_cache_writer"] = "Teal Insights DSA converter"
            run["result"]["evidence"]["saved_cache_full_calc_on_load"] = full_calc_on_load
            run["result"]["warnings"].append("saved_cache_from_excel_grapher")
        return shareable(c)

    def test_summary_orientation_and_packet_surface_converter_provenance(self):
        c = self._converter_comparison(full_calc_on_load=True)
        summary = charts.comparison_summary(c)
        self.assertEqual(summary["saved_cache_source"], "dsa_converter_excel_grapher")
        self.assertTrue(summary["saved_cache_full_calc_on_load"])
        note = charts.verification_note(summary)
        self.assertIn("Teal Insights DSA converter (excel-grapher)", note)
        self.assertIn("Desktop Excel", note)
        self.assertNotIn("verification pending", note)

        orientation = dict(comparison_orientation(summary))
        self.assertIn("Workbook saved-value provenance", orientation)
        self.assertIn("full recalculation on load remains requested", orientation["Workbook saved-value provenance"])
        self.assertIn("same engine family", orientation["Workbook saved-value provenance"])
        self.assertIn("Desktop Microsoft Excel", orientation["Workbook saved-value provenance"])

        with patch("lic_dsf.briefing_pack.render_comparison", return_value=b"PDF"), \
             patch("lic_dsf.briefing_pack.render_indicator", return_value=b"CHART"):
            blob = render_pack(c)
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["saved_cache_source"], "dsa_converter_excel_grapher")
            self.assertIn("Teal Insights DSA converter (excel-grapher)", manifest["verification"])
            readme = archive.read("READ ME.txt").decode("utf-8")
            self.assertIn("WORKBOOK SAVED-VALUE PROVENANCE", readme)
            self.assertIn("full recalculation on load remains requested", readme)
            self.assertIn("Desktop Microsoft Excel", readme)
            exported_json = json.loads(archive.read("data-and-assumptions.json"))
            self.assertEqual(
                exported_json["runs"][0]["result"]["evidence"]["saved_cache_source"],
                "dsa_converter_excel_grapher",
            )

        wb = load_workbook(io.BytesIO(workbook_bytes(tables(c), c)))
        guide = {row[0].value: row[1].value for row in wb["Read me first"] if row[0].value}
        self.assertIn("Teal Insights DSA converter (excel-grapher)", guide["Verification"])
        self.assertIn("Workbook saved-value provenance", guide)
        self.assertIn("full recalculation on load remains requested", guide["Workbook saved-value provenance"])
        self.assertIn("same engine family", guide["Workbook saved-value provenance"])
        self.assertIn("saved_cache_source", wb["Evidence"]["G2"].value)

    def test_converter_orientation_omits_full_calc_phrase_when_flag_is_false(self):
        c = self._converter_comparison(full_calc_on_load=False)
        summary = charts.comparison_summary(c)
        self.assertEqual(summary["saved_cache_source"], "dsa_converter_excel_grapher")
        self.assertFalse(summary["saved_cache_full_calc_on_load"])
        orientation = dict(comparison_orientation(summary))
        prose = orientation["Workbook saved-value provenance"]
        self.assertIn("Teal Insights DSA converter (excel-grapher), not Desktop Microsoft Excel.", prose)
        self.assertNotIn("full recalculation on load remains requested", prose)
        wb = load_workbook(io.BytesIO(workbook_bytes(tables(c), c)))
        guide = {row[0].value: row[1].value for row in wb["Read me first"] if row[0].value}
        self.assertNotIn("full recalculation on load remains requested", guide["Workbook saved-value provenance"])

    def test_rejects_unrecognized_saved_cache_source_and_flag(self):
        c = public_fixture()
        c["runs"][0]["result"]["evidence"]["saved_cache_source"] = "untrusted_writer"
        with self.assertRaisesRegex(ValueError, "saved-cache provenance"):
            charts.comparison_summary(c)
        c2 = public_fixture()
        c2["runs"][0]["result"]["evidence"]["saved_cache_full_calc_on_load"] = "yes"
        with self.assertRaisesRegex(ValueError, "saved-cache recalculation flag"):
            charts.comparison_summary(c2)

    def test_comparison_v3_schema_closes_saved_cache_writer_enum(self):
        schema = json.loads((ROOT / "schemas" / "comparison-v3.schema.json").read_text(encoding="utf-8"))
        evidence_props = schema["properties"]["runs"]["items"]["properties"]["result"]["properties"]["evidence"]["properties"]
        self.assertEqual(
            evidence_props["saved_cache_writer"],
            {
                "enum": [
                    "Microsoft Excel",
                    "Microsoft Excel Online",
                    "Microsoft Macintosh Excel",
                    "Teal Insights DSA converter",
                    None,
                ]
            },
        )

    def test_converter_note_fits_charts_with_max_heading_and_labels(self):
        c = self._converter_comparison()
        c["chart_context"] = {"workbook_sha256": c["workbook_sha256"], "label": "W" * 80, "revision": 1}
        for run, label in zip(c["runs"], ("W" * 40, "M" * 40, "Q" * 40)):
            run["share_label"] = label
        for view in ("standard", "briefing"):
            for metric, *_ in METRICS:
                svg = charts.render_indicator(c, metric, view, "svg")
                self.assertIn(b"<svg", svg)
            pdf = charts.render_comparison(c, view, "pdf")
            self.assertTrue(pdf.startswith(b"%PDF"))

    def test_browser_runtime_inspect_upload_exposes_cache_provenance(self):
        spec = importlib.util.spec_from_file_location("browser_runtime", ROOT / "poc" / "browser" / "runtime.py")
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        fake_info = {
            "workbook_sha256": "a" * 64,
            "compatibility": {"status": "supported", "errors": []},
            "warnings": ["saved_cache_from_excel_grapher"],
            "first_projection_year": 2024,
            "input_years": list(range(2024, 2045)),
            "package": {
                "saved_cache_source": "dsa_converter_excel_grapher",
                "saved_cache_writer": "Teal Insights DSA converter",
                "full_calc_on_load": True,
            },
        }
        with patch("lic_dsf.workbooks.inspect_workbook", return_value=fake_info):
            payload = json.loads(runtime.inspect_upload("unused.xlsm"))
        self.assertEqual(payload["saved_cache_source"], "dsa_converter_excel_grapher")
        self.assertEqual(payload["saved_cache_writer"], "Teal Insights DSA converter")
        self.assertTrue(payload["full_calc_on_load"])


class OfficialWorkbookMetadataRoundtripTests(unittest.TestCase):
    def test_intake_flags_converter_copy_and_clears_after_excel_resave(self):
        source = ROOT / "cache" / "LIC-DSF-IDA21-Template-08-12-2025-vf.xlsm"
        if not source.is_file():
            self.skipTest("Local official template cache not present.")
        with tempfile.TemporaryDirectory() as folder:
            converter_copy = Path(folder) / "converter.xlsm"
            excel_copy = Path(folder) / "excel-resaved.xlsm"
            _patch_workbook_metadata(
                source,
                converter_copy,
                application="Teal Insights DSA converter",
                full_calc_on_load="1",
                add_dsa_label=True,
            )
            converter_info = inspect_workbook(converter_copy)
            self.assertEqual(converter_info["compatibility"]["status"], "supported")
            self.assertEqual(converter_info["package"]["saved_cache_source"], "dsa_converter_excel_grapher")
            self.assertEqual(converter_info["evidence"]["saved_cache_source"], "dsa_converter_excel_grapher")
            self.assertTrue(converter_info["evidence"]["saved_cache_full_calc_on_load"])
            self.assertIn("saved_cache_from_excel_grapher", converter_info["warnings"])

            _patch_workbook_metadata(
                converter_copy,
                excel_copy,
                application="Microsoft Excel",
                full_calc_on_load=None,
                add_dsa_label=True,
            )
            excel_info = inspect_workbook(excel_copy)
            self.assertEqual(excel_info["compatibility"]["status"], "supported")
            self.assertEqual(excel_info["package"]["saved_cache_source"], "excel")
            self.assertEqual(excel_info["evidence"]["saved_cache_source"], "excel")
            self.assertFalse(excel_info["evidence"]["saved_cache_full_calc_on_load"])
            self.assertNotIn("saved_cache_from_excel_grapher", excel_info["warnings"])
            self.assertNotIn("saved_cache_full_calc_on_load", excel_info["warnings"])


if __name__ == "__main__":
    unittest.main()
