# Processing behaviour

This document defines the exact behaviour of the two operations. Decisions were
made after inspecting the real Jira sample (`Rad.xlsx`).

## Worksheet scope

- Only the **first worksheet** is transformed. In a Jira export this is the data
  sheet.
- All other worksheets are **preserved untouched** (the sample's second sheet is
  a header-only helper and must not be stripped).

## Header row

- **Row 1** is treated as the header row, as specified.
- Header names are matched with surrounding whitespace trimmed.
- Matching is by **exact header text**.

## Feature A - Fix Persian Summary

- Locates the column whose header is `Summary` in row 1.
- For every data row, applies `app.utils.persian.fix_persian_text` to **string**
  values only:
  - formulas (values starting with `=`) and non-string values are untouched;
  - already-correct text, ASCII, URLs and numbers are untouched;
  - Persian is recovered by undoing the UTF-8 -> Windows-1256 corruption.
- If no `Summary` column exists, the run stops with a clear error message (it is
  not silently skipped).
- Only this column is modified; every other column keeps its values.

## Feature B - Remove unwanted columns

Allowed columns (exactly these 11):

1. `Summary`
2. `Issue key`
3. `Issue id`
4. `Parent id`
5. `Issue Type`
6. `Status`
7. `Assignee`
8. `Reporter`
9. `Labels`
10. `Sprint`
11. `Custom field (Story Points)`

Behaviour:

- Columns are identified by header name in row 1.
- When a header appears multiple times (the sample has `Sprint` x3, `Watchers`
  x2, `Attachment` x6, `Comment` x2), the **first occurrence** is kept, so the
  result is exactly the allowed set.
- Retained columns keep their **original relative (source) order**.
- Cell values are **never modified** while filtering.
- Missing allowed headers are handled safely: whatever allowed columns exist are
  kept, the rest removed.
- If the worksheet is effectively empty (no headers), nothing is filtered.
- If headers exist but **none** of the allowed columns are present, the run stops
  with a clear error instead of deleting every column.

## Operation order

When both operations are selected, Feature A runs before Feature B. The order is
not significant for correctness because `Summary` is retained by Feature B.

## Output

- Format: `.xlsx`.
- Location: the **same directory** as the input.
- Name: `<original_stem>_processed.xlsx`. If the input is already a processed
  file, `_processed` is appended again so the original is never targeted.
- The original file is only ever read; it is never modified or overwritten.
