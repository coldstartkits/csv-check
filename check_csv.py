#!/usr/bin/env python3
"""check_csv: is this CSV well formed enough to import?

Reads a CSV with a real parser, compares every record against the header
width, and reports every record that does not match. Counting physical lines
or splitting on commas both give the wrong answer: a quoted field can hold a
line break, and a short record looks fine until the importer rejects it.

    python3 check_csv.py file.csv
    python3 check_csv.py file.csv --json
    python3 check_csv.py file.csv --max-report 5

Exit codes: 0 the file matches its header, 1 mismatches found, 2 the file
could not be read or is not a CSV at all.
"""

import csv
import json
import sys

def plural(count, one, many=None):
    return one if count == 1 else (many or one + "s")


DELIMITER_NAMES = {",": "comma", ";": "semicolon", "\t": "tab", "|": "pipe"}


def detect_delimiter(path):
    """Guess from the header row, and only when there is no comma at all.

    A comma-separated file is never re-interpreted. A header with semicolons,
    tabs or pipes and no commas is almost always an export from a spreadsheet
    set to a European locale, which reads as one column per row and looks
    perfectly well formed.
    """
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            header = handle.readline()
    except (OSError, UnicodeDecodeError):
        return ","
    if not header or "," in header:
        return ","
    counts = {delimiter: header.count(delimiter) for delimiter in (";", "\t", "|")}
    best = max(counts, key=lambda delimiter: counts[delimiter])
    return best if counts[best] else ","


def check(path, max_report=20, delimiter=None):
    result = {"file": path, "header": [], "records": 0, "mismatches": [],
              "repeated_header_rows": [], "error": None, "delimiter": None}
    if delimiter is None:
        delimiter = detect_delimiter(path)
    result["delimiter"] = delimiter
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, delimiter=delimiter, strict=True)
            header = next(reader, None)
            if not header:
                result["error"] = "empty file: no header row"
                return result
            result["header"] = header
            width = len(header)
            for row in reader:
                if not row:
                    continue
                if row == header:
                    result["repeated_header_rows"].append(reader.line_num)
                    continue
                result["records"] += 1
                if len(row) != width:
                    if len(result["mismatches"]) < max_report:
                        result["mismatches"].append(
                            {"line": reader.line_num, "expected": width, "found": len(row)})
    except (OSError, csv.Error, UnicodeDecodeError) as err:
        result["error"] = str(err)
    return result

def main(argv):
    args = [a for a in argv[1:]]
    path = None
    as_json = False
    max_report = 20
    chosen = None
    i = 0
    while i < len(args):
        if args[i] == "--json":
            as_json = True; i += 1
        elif args[i] == "--delimiter" and i + 1 < len(args):
            value = args[i + 1]
            delimiter = "\t" if value in ("\\t", "tab") else value
            if len(delimiter) != 1:
                print("--delimiter needs a single character, got %r" % value, file=sys.stderr)
                return 2
            chosen = delimiter
            i += 2
        elif args[i] == "--max-report" and i + 1 < len(args):
            try:
                max_report = int(args[i + 1])
            except ValueError:
                print("--max-report needs a whole number, got %r" % args[i + 1],
                      file=sys.stderr)
                return 2
            i += 2
        elif args[i] in ("-h", "--help"):
            print(__doc__.strip()); return 0
        elif args[i].startswith("-"):
            print("unknown option: %s" % args[i], file=sys.stderr); return 2
        else:
            path = args[i]; i += 1
    if not path:
        print("usage: python3 check_csv.py FILE.csv [--json] [--max-report N]"
              " [--delimiter CHAR]", file=sys.stderr)
        return 2

    r = check(path, max_report, chosen)
    if as_json:
        print(json.dumps(r, indent=2))
    elif r["error"]:
        print("%s: %s" % (path, r["error"]), file=sys.stderr)
    else:
        print("%s: %d data %s, header has %d %s."
              % (path, r["records"], plural(r["records"], "record"),
                 len(r["header"]), plural(len(r["header"]), "column")))
        if r["delimiter"] != ",":
            print("  delimiter: %r (%s)" % (r["delimiter"],
                                            DELIMITER_NAMES.get(r["delimiter"], "chosen")))
        for m in r["mismatches"]:
            print("  line %d: expected %d cells, found %d" % (m["line"], m["expected"], m["found"]))
        if r["repeated_header_rows"]:
            print("  header repeated at line(s): %s" % ", ".join(map(str, r["repeated_header_rows"])))
        if not r["mismatches"] and not r["repeated_header_rows"]:
            print("  every record matches the header width.")
    if r["error"]:
        return 2
    return 1 if (r["mismatches"] or r["repeated_header_rows"]) else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
