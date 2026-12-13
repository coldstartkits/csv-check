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
