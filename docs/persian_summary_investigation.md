# Investigation: the Persian `Summary` problem

## Conclusions up front

The corrupted Persian text in the Jira export is **not** a bidirectional-rendering
problem, **not** a cell-alignment problem, and **not** a character-order reversal.
It is a **text-encoding corruption**: Persian text was UTF-8 encoded and then
decoded as **Windows-1256 (Arabic)** before being written into the workbook.

The correct fix is to undo exactly that mis-decode:

```python
text.encode("cp1256").decode("utf-8")
```

No characters are reversed or reordered.

## How this was determined

The sample (`Rad.xlsx`) was inspected directly from its parts (it is a zip of XML),
without relying on any library.

### 1. Alignment is not the cause

- `Summary` cells carry **no** explicit style (`s=` attribute is absent), so they
  use the default alignment (no RTL flag).
- There are **no merged cells** in the data sheet.
- No RTL/bidi attributes exist anywhere in `styles.xml`.

### 2. It is not a reversal

Reversing the stored string does not produce meaningful Persian. Instead, the
stored characters are the exact result of interpreting the UTF-8 bytes of Persian
text as Windows-1256 code points.

### 3. The round-trip reproduces the original text exactly

| stored (mojibake)               | `encode('cp1256').decode('utf-8')` |
| ------------------------------- | ---------------------------------- |
| `ط±ظˆطھ ط¬ط¯غŒط¯ ع©ظ†ط³ظ„ ع†طھ`      | `روت جدید کنسل چت`                  |
| `ظ¾غŒط§ط¯ظ‡â€Œط³ط§ط²غŒ`              | `پیاده‌سازی`                        |
| `آ\xa0 Given ظ†ظ…ظˆط¯ط§ط± ...`      | `\xa0 Given نمودار ...`            |

Mixed Persian/English, numbers, punctuation and URLs all survive the round-trip.

## Why the naive round-trip is unsafe

Applying the round-trip unconditionally corrupts a few already-correct values:

- A non-breaking space `U+00A0` is stored as `آ\xa0` (bytes `C2 A0` are the UTF-8
  encoding of `U+00A0`, and `C2 A0` decoded as cp1256 gives `آ\xa0`).
- `£ Original Estimate` and similar already-ASCII headings can decode to garbage.

So the transform must only run when the text really is this mojibake.

## The safe detection rule

Windows-1256 does **not** contain the Persian letter `ی` (U+06CC, "Farsi yeh").
Because mojibake output can only ever contain characters that Windows-1256 can
produce, the presence of `ی` proves the text is already correct.

The rule implemented in `app/utils/persian.py`:

1. Empty / non-string / pure-ASCII -> return unchanged.
2. Contains `ی` -> genuine text -> return unchanged.
3. Contains no Arabic-script character -> return unchanged.
4. Try `encode('cp1256').decode('utf-8')`; on failure -> return unchanged.
5. If the result is empty or contains the replacement character `U+FFFD` ->
   return unchanged.
6. Otherwise return the recovered text.

## Validation on the real sample

`Rad.xlsx`, `Summary` column, 270 non-empty cells:

- **259** recovered correctly (Persian, mixed Persian+English, digits, punctuation,
  ZWNJ `U+200C` preserved).
- **10** ASCII/no-op values untouched.
- **1** value left unchanged because its first byte is already invalid in the
  source (`¯ظ‡ ...`); it is not corrupted further.
- Genuine-Persian controls (`نام پزشک`, `منصوره صفدری`, `پی‌ال‌پی`), plus
  `Hello World`, URLs, `Ticket #123`, and empty strings are all left unchanged.

## Known limitation

A cell whose source bytes are already broken in a way that is not a clean
UTF-8 <-> cp1256 mismatch (see the single case above) cannot be auto-recovered and
is deliberately left as-is rather than being risked.
