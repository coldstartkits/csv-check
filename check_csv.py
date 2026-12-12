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

def check(path, max_report=20):
    result = {"file": path, "header": [], "records": 0, "mismatches": [],
              "repeated_header_rows": [], "error": None}
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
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
    i = 0
    while i < len(args):
        if args[i] == "--json":
            as_json = True; i += 1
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
        print("usage: python3 check_csv.py FILE.csv [--json] [--max-report N]", file=sys.stderr)
        return 2

    r = check(path, max_report)
    if as_json:
        print(json.dumps(r, indent=2))
    elif r["error"]:
        print("%s: %s" % (path, r["error"]), file=sys.stderr)
    else:
        print("%s: %d data records, header has %d columns." % (path, r["records"], len(r["header"])))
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
