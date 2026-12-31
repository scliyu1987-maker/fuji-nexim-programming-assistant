import hashlib
from io import StringIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validate_csv import validate_bom, validate_placements


ROOT = Path(__file__).resolve().parents[1]
PLACE_HEADER = "reference,x_mm,y_mm,rotation_deg,side\n"
BOM_HEADER = "reference,part_number\n"


class ValidationTests(unittest.TestCase):
    def test_valid_placements(self):
        report = validate_placements(StringIO(PLACE_HEADER + "R001,-2.5,3.25,359.9,BOTTOM\n"))
        self.assertTrue(report.valid)
        self.assertEqual(report.rows, 1)

    def test_leading_zero_identity_preserved(self):
        report = validate_placements(StringIO(PLACE_HEADER + "R001,1,2,0,TOP\nR1,1,2,90,TOP\n"))
        self.assertTrue(report.valid)
        self.assertTrue(validate_bom(StringIO(BOM_HEADER + "R001,00123\nR1,00123\n")).valid)

    def test_duplicate_placement_reference(self):
        report = validate_placements(StringIO(PLACE_HEADER + "R1,1,2,0,TOP\nR1,2,3,90,BOTTOM\n"))
        self.assertEqual([issue.code for issue in report.issues], ["duplicate_reference"])
        self.assertIn("line 2", report.issues[0].message)

    def test_duplicate_bom_reference_even_same_part(self):
        report = validate_bom(StringIO(BOM_HEADER + "C2,0005\nC2,0005\n"))
        self.assertEqual([issue.code for issue in report.issues], ["duplicate_reference"])

    def test_bom_duplicate_with_different_part(self):
        report = validate_bom(StringIO(BOM_HEADER + "C2,DEMO-A\nC2,DEMO-B\n"))
        self.assertFalse(report.valid)
        self.assertEqual(report.issues[0].code, "duplicate_reference")

    def test_case_sensitive_identity(self):
        self.assertTrue(validate_bom(StringIO(BOM_HEADER + "R1,DEMO-A\nr1,DEMO-B\n")).valid)

    def test_nonfinite_and_non_decimal_coordinates(self):
        for token in ("NaN", "Infinity", "-Inf", "1_000", "0xFF", "1 mm", " 1"):
            with self.subTest(token=token):
                report = validate_placements(StringIO(PLACE_HEADER + f"R1,{token},2,0,TOP\n"))
                self.assertEqual([issue.code for issue in report.issues], ["invalid_coordinate"])

    def test_coordinate_scientific_notation_and_negative(self):
        self.assertTrue(validate_placements(StringIO(PLACE_HEADER + "R1,-1.2e2,+2.5E-2,0,TOP\n")).valid)

    def test_rotation_range(self):
        for value in ("-1", "360", "720", "NaN", ""):
            with self.subTest(value=value):
                report = validate_placements(StringIO(PLACE_HEADER + f"R1,0,0,{value},TOP\n"))
                self.assertEqual([issue.code for issue in report.issues], ["invalid_rotation"])

    def test_side_explicit(self):
        report = validate_placements(StringIO(PLACE_HEADER + "R1,1,1,0,BOT\n"))
        self.assertEqual([issue.code for issue in report.issues], ["invalid_side"])

    def test_missing_header_no_rows(self):
        report = validate_bom(StringIO(""))
        self.assertEqual(report.issues[0].code, "missing_header")

    def test_missing_required_column(self):
        report = validate_bom(StringIO("reference,quantity\nR1,4\n"))
        self.assertEqual(report.issues[0].code, "missing_columns")

    def test_duplicate_headers_rejected_before_parsing(self):
        report = validate_placements(StringIO("reference,x_mm,x_mm,y_mm,rotation_deg,side\n"))
        self.assertEqual(report.issues[0].code, "duplicate_header")
        self.assertEqual(report.rows, 0)

    def test_invalid_header_whitespace(self):
        report = validate_bom(StringIO("reference, part_number\nR1,X\n"))
        self.assertIn("invalid_header", [issue.code for issue in report.issues])

    def test_wrong_column_width(self):
        report = validate_bom(StringIO(BOM_HEADER + "R1\nC2,DEMO-A,extra\n"))
        self.assertEqual([issue.code for issue in report.issues], ["column_count", "column_count"])

    def test_empty_table(self):
        report = validate_bom(StringIO(BOM_HEADER + "\n"))
        self.assertEqual(report.issues[0].code, "empty_table")

    def test_blank_lines_are_not_records(self):
        report = validate_bom(StringIO(BOM_HEADER + "\nR1,DEMO-A\n\n"))
        self.assertTrue(report.valid)
        self.assertEqual(report.rows, 1)

    def test_quoted_part_number_and_extra_column(self):
        report = validate_bom(StringIO('reference,part_number,note\nR1,"DEMO,A","quoted, field"\n'))
        self.assertTrue(report.valid)

    def test_malformed_quoted_csv(self):
        report = validate_bom(StringIO(BOM_HEADER + 'R1,"unclosed\n'))
        self.assertEqual(report.issues[0].code, "malformed_csv")

    def test_ids_are_not_trimmed(self):
        report = validate_bom(StringIO(BOM_HEADER + " R1, A\n"))
        self.assertEqual([issue.code for issue in report.issues], ["invalid_reference", "invalid_part_number"])

    def test_missing_part_number(self):
        report = validate_bom(StringIO(BOM_HEADER + "R1,\n"))
        self.assertEqual(report.issues[0].code, "invalid_part_number")

    def run_cli(self, placement, bom):
        return subprocess.run(
            [sys.executable, str(ROOT / "validate_csv.py"), str(placement), str(bom)],
            capture_output=True, text=True, check=False,
        )

    def test_cli_success_and_inputs_unchanged(self):
        placements = ROOT / "fixtures" / "placements_valid.csv"
        bom = ROOT / "fixtures" / "bom_valid.csv"
        hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (placements, bom)]
        result = self.run_cli(placements, bom)
        self.assertEqual(result.returncode, 0)
        self.assertIn("PASS", result.stdout)
        self.assertEqual(hashes, [hashlib.sha256(p.read_bytes()).hexdigest() for p in (placements, bom)])

    def test_cli_validation_failure(self):
        result = self.run_cli(ROOT / "fixtures" / "placements_invalid.csv", ROOT / "fixtures" / "bom_duplicate.csv")
        self.assertEqual(result.returncode, 1)
        for code in ("duplicate_reference", "invalid_coordinate", "invalid_rotation", "invalid_side", "column_count"):
            self.assertIn(code, result.stdout)

    def test_cli_utf8_bom_and_decode_error(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            placement, bom = root / "cad.csv", root / "bom.csv"
            placement.write_text(PLACE_HEADER + "R001,1,1,0,TOP\n", encoding="utf-8-sig")
            bom.write_text(BOM_HEADER + "R001,00001\n", encoding="utf-8-sig")
            self.assertEqual(self.run_cli(placement, bom).returncode, 0)
            bom.write_bytes(b"\xff")
            result = self.run_cli(placement, bom)
            self.assertEqual(result.returncode, 2)
            self.assertIn("UTF-8", result.stderr)

    def test_cli_missing_file(self):
        result = self.run_cli(ROOT / "fixtures" / "missing.csv", ROOT / "fixtures" / "bom_valid.csv")
        self.assertEqual(result.returncode, 2)
        self.assertIn("could not read", result.stderr)


if __name__ == "__main__":
    unittest.main()
