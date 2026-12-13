# csv-check

![tests](https://github.com/coldstartkits/csv-check/actions/workflows/tests.yml/badge.svg)

Is this CSV well formed enough to import? One file, standard library only, no install.

For anyone about to load an export into a database, a spreadsheet or a warehouse, who would rather find the ragged row here than halfway through the import.

```
python3 check_csv.py export.csv
```

```
export.csv: 2 data records, header has 3 columns.
  line 2: expected 3 cells, found 2
```

Exit code 0 when every record matches the header, 1 when something does not, 2 when the file cannot be read at all. `--json` for machines, `--max-report N` to cap the list, `--delimiter ';'` when the file is not comma-separated.

## Why counting lines lies

A quoted field can hold a line break, so a file with three data records can be five lines long. Splitting on commas lies too, for the same reason: a quoted field can hold a comma. Both mistakes make a ragged file look fine right up until the import half-succeeds.

This reads the file with a real CSV parser and compares every record against the header width, so the line number you get is the line of the record that is actually short.

## What it checks

- every record against the header width, with its line number
- a header row repeated in the middle of the file, which is what two exports concatenated look like
- an empty file, and quoting the parser rejects
- a file that is not comma-separated at all: a header with semicolons, tabs or pipes and no commas is read with that delimiter and says so, because a semicolon export from a European spreadsheet otherwise parses as one column per row and looks perfectly clean

## What it does not check

Field meanings, expected column names, duplicate ids, dates, or whether the target table will accept the values. Encoding support is UTF-8 with an optional BOM. Delimiter detection only runs when the header contains no comma at all, so a comma file is never re-read as something else; pass `--delimiter` if the guess is wrong. It answers "is this file ragged", in a second, and nothing more.

## If it finds something

Look at the export again rather than patching the CSV. Padding a short row or stripping a quoted line break changes the data; usually the export is wrong, or two exports were joined.

## Free, and no product behind it

This is the whole tool, not a sample of one. There is nothing to buy, no account and no email. It is the checker we run on our own exports, published under the MIT licence because a ragged CSV is a boring way to lose an afternoon.

## Licence

MIT, see `LICENSE`.
