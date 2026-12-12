import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import check_csv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "..", "samples")


def sample(name):
    return os.path.join(SAMPLES, name)


class CheckCsvTest(unittest.TestCase):
    def test_clean_file_matches_header(self):
        r = check_csv.check(sample("clean.csv"))
        self.assertEqual(r["records"], 2)
        self.assertEqual(r["mismatches"], [])
        self.assertIsNone(r["error"])

    def test_short_record_reports_its_line(self):
        r = check_csv.check(sample("short.csv"))
        self.assertEqual(len(r["mismatches"]), 1)
        self.assertEqual(r["mismatches"][0]["line"], 2)
        self.assertEqual(r["mismatches"][0]["found"], 2)

    def test_quoted_line_break_is_one_record(self):
        r = check_csv.check(sample("quoted-break.csv"))
        self.assertEqual(r["records"], 2)
        self.assertEqual(r["mismatches"], [])

    def test_repeated_header_is_reported(self):
        r = check_csv.check(sample("repeated-header.csv"))
        self.assertEqual(r["repeated_header_rows"], [3])

    def test_empty_file_is_an_error(self):
        r = check_csv.check(os.path.join(HERE, "empty.csv"))
        self.assertIn("no header", r["error"])

    def test_exit_codes(self):
        self.assertEqual(check_csv.main(["check_csv.py", sample("clean.csv")]), 0)
        self.assertEqual(check_csv.main(["check_csv.py", sample("short.csv")]), 1)
        self.assertEqual(check_csv.main(["check_csv.py"]), 2)


if __name__ == "__main__":
    unittest.main()
