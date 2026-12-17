"""Projection-year, financing-override, and negative-shock behavior.

These checks state the correct behavior. Do not weaken them, skip them, or
retarget a shifted projection year at the 2024 snapshot. On
lic-dsf-2025-08-12 b69de184562b, a negative growth delta is accepted, a
projection year is evaluated dynamically from Input 1 - Basics C18, duplicate
Input 4 IDA instrument labels evaluate natively, financing terms typed over
Customized Scenario-External C21, C23 and C24 are imported, empty-string cells
on numeric Classification inputs coerce to None, and CPIA/Classification/
remittance/GDP lookup rows are native Model inputs.

The workbook is the public library test fixture. It is downloaded when it is
not already available. It is not committed here.
"""
import os
from pathlib import Path
import tempfile
import urllib.request
import unittest

from openpyxl import load_workbook

from lic_dsf.compare import ATOL, compare_one
from lic_dsf.ida21 import PUBLIC, EXTERNAL, cell
from lic_dsf.workbook_cells import apply_number_cells, refresh_cached_numbers

PIN = "b69de184562b7b19317b988e6ddcd7d2dbf78893"
FIXTURE_URL = (
    "https://github.com/Teal-Insights/lic-dsf-2025-08-12/raw/"
    f"{PIN}/tests/fixtures/workbook.xlsm"
)
GROWTH = "Real GDP growth (in percent)"
SHIFTED_YEAR = 2030


def _workbook():
    override = os.environ.get("DSF_TEST_WORKBOOK")
    if override:
        return Path(override)
    cached = Path(tempfile.gettempdir()) / f"lic-dsf-2025-08-12-{PIN}.xlsm"
    if cached.is_file() and cached.stat().st_size > 1_000_000:
        return cached
    urllib.request.urlretrieve(FIXTURE_URL, cached)
    return cached


def _cached(path, sheet, address):
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        return book[sheet][address].value
    finally:
        book.close()


def _formula(path, sheet, address):
    book = load_workbook(path, read_only=True, data_only=False, keep_links=False)
    try:
        return book[sheet][address].value
    finally:
        book.close()


def _shifted_year_headers(source, shift):
    """Move the customized-scenario cached year headers by `shift`."""
    book = load_workbook(source, read_only=True, data_only=True, keep_links=False)
    edits = {}
    try:
        for offset in range(21):
            coord = cell(5 + offset, 7)
            edits.setdefault(PUBLIC, {})[coord] = int(book[PUBLIC][coord].value) + shift
    finally:
        book.close()
    return edits


class LibraryDefects(unittest.TestCase):
    maxDiff = None

    def test_unshifted_delta_cell_is_imported(self):
        """A value in the 2024 growth column is bound at 2024."""
        self.assertEqual(ATOL, 1e-6)
        source = _workbook()
        edits = {PUBLIC: {cell(5 + offset, 20): 0 for offset in range(21)}}
        edits[PUBLIC]["E20"] = 1.25
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root) / "delta.xlsm"
            apply_number_cells(source, dest, edits)
            from lic_dsf_2025_08_12 import Model
            model = Model.from_workbook(dest)
            actual = model.customized_public_delta.sel(INDICATOR=GROWTH, TIME_PERIOD=2024)
            ok, reason = compare_one(1.25, actual)
            self.assertTrue(ok, f"expected 1.25 at 2024, got {actual!r} ({reason})")

    def test_changed_current_year_reads_the_first_projection_column(self):
        """Column E belongs to the workbook's current projection year."""
        self.assertEqual(ATOL, 1e-6)
        source = _workbook()
        origin = int(_cached(source, PUBLIC, "E7"))
        headers = _shifted_year_headers(source, SHIFTED_YEAR - origin)
        growth = {cell(5 + offset, 20): 0 for offset in range(21)}
        growth["E20"] = 1.25
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            dated = root / "dated.xlsm"
            dest = root / "shifted.xlsm"
            refresh_cached_numbers(source, dated, headers)
            apply_number_cells(
                dated,
                dest,
                {"Input 1 - Basics": {"C17": SHIFTED_YEAR, "C18": SHIFTED_YEAR}, PUBLIC: growth},
            )
            self.assertEqual(float(_cached(dest, "Input 1 - Basics", "C17")), float(SHIFTED_YEAR))
            self.assertEqual(float(_cached(dest, PUBLIC, "E7")), float(SHIFTED_YEAR))
            self.assertTrue(str(_formula(dest, PUBLIC, "E7")).startswith("="))
            self.assertEqual(float(_cached(dest, PUBLIC, "E20")), 1.25)
            from lic_dsf_2025_08_12 import Model
            model = Model.from_workbook(dest)
            actual = model.customized_public_delta.sel(INDICATOR=GROWTH, TIME_PERIOD=SHIFTED_YEAR)
            ok, reason = compare_one(1.25, actual)
            self.assertTrue(
                ok,
                f"projection year {SHIFTED_YEAR} should be the first-column delta 1.25, "
                f"got {actual!r} ({reason})",
            )

    def test_from_workbook_imports_financing_override_cells(self):
        """User-entered C21, C23 and C24 replace the formula defaults."""
        self.assertEqual(ATOL, 1e-6)
        source = _workbook()
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root) / "overrides.xlsm"
            apply_number_cells(source, dest, {EXTERNAL: {"C21": 0.125, "C23": 7, "C24": 40}})
            self.assertEqual(float(_cached(dest, EXTERNAL, "C21")), 0.125)
            self.assertEqual(float(_cached(dest, EXTERNAL, "C23")), 7)
            self.assertEqual(float(_cached(dest, EXTERNAL, "C24")), 40)
            from lic_dsf_2025_08_12 import Model
            model = Model.from_workbook(dest)
            terms = model.custom_ext_average_interest_rate_new_debt_by_row
            expected = {
                "Average interest rate on new debt": 0.125,
                "Average grace period on new debt": 7,
                "Average maturity of new debt": 40,
            }
            for indicator, value in expected.items():
                actual = terms.sel(INDICATOR=indicator)
                ok, reason = compare_one(value, actual)
                self.assertTrue(ok, f"{indicator}: expected {value}, got {actual!r} ({reason})")

    def test_negative_growth_delta_is_accepted(self):
        """A lower-growth adjustment is a valid customized-scenario delta."""
        self.assertEqual(ATOL, 1e-6)
        source = _workbook()
        edits = {PUBLIC: {cell(5 + offset, 20): 0 for offset in range(21)}}
        edits[PUBLIC]["E20"] = -1
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root) / "lower-growth.xlsm"
            apply_number_cells(source, dest, edits)
            self.assertEqual(float(_cached(dest, PUBLIC, "E20")), -1)
            from lic_dsf_2025_08_12 import Model
            try:
                model = Model.from_workbook(dest)
            except ValueError as exc:
                self.fail(f"negative growth delta was rejected: {exc}")
            actual = model.customized_public_delta.sel(INDICATOR=GROWTH, TIME_PERIOD=2024)
            ok, reason = compare_one(-1, actual)
            self.assertTrue(ok, f"expected -1 at 2024, got {actual!r} ({reason})")

    def test_changed_current_year_does_not_depend_on_cached_headers(self):
        """Input 1 - Basics C18 moves the year axis without refreshing header caches."""
        self.assertEqual(ATOL, 1e-6)
        source = _workbook()
        growth = {cell(5 + offset, 20): 0 for offset in range(21)}
        growth["E20"] = 1.25
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root) / "c18-only.xlsm"
            apply_number_cells(
                source,
                dest,
                {"Input 1 - Basics": {"C17": SHIFTED_YEAR, "C18": SHIFTED_YEAR}, PUBLIC: growth},
            )
            self.assertEqual(float(_cached(dest, PUBLIC, "E7")), 2024.0)
            from lic_dsf_2025_08_12 import Model
            model = Model.from_workbook(dest)
            actual = model.customized_public_delta.sel(INDICATOR=GROWTH, TIME_PERIOD=SHIFTED_YEAR)
            ok, reason = compare_one(1.25, actual)
            self.assertTrue(ok, f"expected 1.25 at {SHIFTED_YEAR}, got {actual!r} ({reason})")

    def test_duplicate_input4_instrument_labels_evaluate_natively(self):
        """Repeated Input 4 IDA instrument labels evaluate without any workaround."""
        from lic_dsf_2025_08_12 import Model, data

        names = data.INPUT4_INSTRUMENT_NAMES_DEFAULT
        dup = names.with_records(
            (coord, "IDA - blend" if coord in (("IDA - regular",), ("IDA - 50Y loans",)) else value)
            for coord, value in names.items()
        )
        model = Model.stage_from_defaults().from_defaults(input4_instrument_names=dup)
        service = model.ext_debt_old_mlt_debt_service
        self.assertGreater(len(service.domain), 0)
        pv_gdp = model.chart_output_pv_debt_gdp_ratio.sel(SCENARIO="Baseline", TIME_PERIOD=2024)
        self.assertIsInstance(pv_gdp, (int, float))

    def test_empty_string_on_numeric_classification_input_coerces_to_none(self):
        """Literal empty-string cells on numeric Classification inputs coerce to None."""
        from lic_dsf_2025_08_12 import Model, data

        rem = data.CLASSIFICATION_REMITTANCES_REPORTED_VALUES_DEFAULT
        rem_with_empty = rem.with_records(
            (coord, "" if coord == (2029,) else value)
            for coord, value in rem.items()
        )
        model = Model.stage_from_defaults().from_defaults(
            classification_remittances_reported_values=rem_with_empty,
        )
        self.assertIsNone(model.classification_remittances_reported_values[(2029,)])
        self.assertIn(model.external_dsa_risk_rating_signal, ("Low", "Moderate", "High", "In debt distress"))

    def test_non_template_country_lookup_inputs_evaluate_natively(self):
        """CPIA, Classification, remittance, and GDP rows evaluate as native Model inputs."""
        from lic_dsf_2025_08_12 import Model, data

        chosen_name = None
        chosen_code = None
        for coord, name in data.COUNTRY_INFORMATION_NAME.items():
            if name and name != data.COUNTRY_DEFAULT:
                chosen_name = name
                chosen_code = int(data.COUNTRY_INFORMATION_IFS_CODE[coord])
                break
        self.assertIsNotNone(chosen_name)
        model = Model.stage_from_defaults().from_defaults(
            country=chosen_name,
            classification_ifs_code=chosen_code,
            cpia_ifs_code=chosen_code,
            data_rem_ifs_code=chosen_code,
            data_gdpusd_country_code=chosen_code,
            data_gdpusd_ifs_code=chosen_code,
        )
        self.assertEqual(model.imported_country_code, chosen_code)
        self.assertNotEqual(model.external_dsa_risk_rating_signal, "#N/A")
        self.assertNotEqual(model.overall_risk_rating_signal, "#N/A")
        self.assertNotEqual(model.external_pv_debt_to_gdp_mx_shock, "#N/A")


if __name__ == "__main__":
    unittest.main()
