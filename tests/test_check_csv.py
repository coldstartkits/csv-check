import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import check_csv  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "..", "samples")


def sample(name):
    return os.path.join(SAMPLES, name)


class DelimiterTest(unittest.TestCase):
    def check(self, text, **kwargs):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.csv")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(text)
            return check_csv.check(path, **kwargs)

    def test_semicolon_export_is_read_as_semicolons(self):
        result = self.check("a;b;c\n1;2\n3;4;5\n")
        self.assertEqual(result["delimiter"], ";")
        self.assertEqual(len(result["header"]), 3)
        self.assertEqual(len(result["mismatches"]), 1)

    def test_tab_export_is_read_as_tabs(self):
        result = self.check("a\tb\tc\n1\t2\n")
        self.assertEqual(result["delimiter"], "\t")
        self.assertEqual(len(result["header"]), 3)
        self.assertEqual(len(result["mismatches"]), 1)

    def test_pipe_export_is_read_as_pipes(self):
        result = self.check("a|b|c\n1|2\n")
        self.assertEqual(result["delimiter"], "|")
        self.assertEqual(len(result["mismatches"]), 1)

    def test_a_comma_file_is_never_reinterpreted(self):
        result = self.check('a,b,c\n1,"x;y;z",3\n')
        self.assertEqual(result["delimiter"], ",")
        self.assertEqual(result["mismatches"], [])

    def test_a_plain_header_is_read_as_commas(self):
        result = self.check("a,b,c\n1,2,3\n")
        self.assertEqual(result["delimiter"], ",")

    def test_delimiter_can_be_forced(self):
        result = self.check("a;b;c\n1;2;3\n", delimiter=",")
        self.assertEqual(result["delimiter"], ",")
        self.assertEqual(len(result["header"]), 1)

    def test_bad_delimiter_exits_two(self):
        code = check_csv.main(["check_csv.py", "x.csv", "--delimiter", "xx"])
        self.assertEqual(code, 2)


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

    def test_the_line_number_survives_a_quoted_break_earlier_in_the_file(self):
        # The README's claim is that the line you get is the line of the record
        # that is actually short, and this is the case where counting lines gets
        # it wrong: a quoted field above the bad record spans three physical
        # lines, so the short record sits on line 4, not line 3.
        r = check_csv.check(sample("quoted-break-short.csv"))
        self.assertEqual(len(r["mismatches"]), 1)
        self.assertEqual(r["mismatches"][0]["line"], 4)
        self.assertEqual(r["records"], 2)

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
