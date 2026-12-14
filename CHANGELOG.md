# Changelog

## v1.0.0 - 2026-12-13

First tagged release.

Fixed:

- A semicolon, tab or pipe export was read as a single column and reported as clean, because every row then matched a one-column header. Those files are now read with the delimiter their header row uses, and the output names it. Comma-separated files are never re-interpreted: detection only runs when the header contains no comma at all, and `--delimiter` overrides the guess.
- "header has 1 columns" and "1 data records" now read as singular.

Added:

- `--delimiter CHAR` (also accepts `tab`), for the case where the guess is wrong.
- Seven tests for delimiter detection and the override (13 tests, up from 6).
- Continuous integration on Python 3.8 and 3.12.

Unchanged:

- The width check, the repeated-header check, the output format for comma-separated files, and the exit codes.

## v1.0.1 - 2026-12-13

No change to the tool. One test now proves the claim the README leads with.

Added:

- A sample where a quoted field spans two physical lines above a short record, and a test asserting the reported line is 4, not 3. The README says "the line number you get is the line of the record that is actually short", and that is exactly the case where counting lines gets it wrong. Every existing test would have passed if the tool reported the wrong line here.

- 14 tests, up from 13.

## v1.0.2 - 2026-12-14

The first line's three claims are now checked.

Added:

- The README says "One file, standard library only, no install". A second module or an import of a third-party package would have gone unnoticed until someone ran it on a machine without that package. Two tests now check it: one that the repository holds exactly one Python file, and one that every import in it is in the standard library. The second skips itself on Python before 3.10, where sys.stdlib_module_names does not exist, and CI runs 3.12 as well.

- 16 tests, up from 14.
