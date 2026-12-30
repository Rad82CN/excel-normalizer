"""Recovery of Persian text corrupted by a UTF-8 -> Windows-1256 mis-decode.

Root cause
----------
The Jira export stores Persian text that was UTF-8 encoded and then *decoded as
Windows-1256 (Arabic)* before being written into the worksheet. The corruption
is therefore a text-encoding problem, not a bidirectional-rendering problem and
not a character-order reversal. The fix is to undo exactly that mis-decode::

    text.encode("cp1256").decode("utf-8")

Why a naive round-trip is unsafe
--------------------------------
Some *already correct* cell values can also be "decoded" that way (for example a
non-breaking space U+00A0 is stored as ``"\\u0622\\u00a0"`` in the export and a
plain ``"\\u0622 "`` sequence would be mangled). We therefore only apply the
round-trip when we are confident the text really is mojibake.

Detection
---------
Among the letters that are specific to Persian script, only ``ی`` (U+06CC,
"Persian yeh") does **not** exist in the Windows-1256 repertoire. Because
mojibake output can only ever contain characters that Windows-1256 can produce,
the presence of ``ی`` proves the text is genuine and must be left untouched.
Genuine Persian text uses ``ی`` constantly, so this is a reliable and cheap
signal.

The function is intentionally pure and free of any Excel/GUI dependency so it can
be unit-tested in isolation. See ``docs/persian_summary_investigation.md``.
"""

from __future__ import annotations

# U+06CC ARABIC LETTER FARSI YEH - absent from Windows-1256, so it can never be
# produced by a UTF-8 -> cp1256 mis-decode and marks genuinely correct text.
_PERSIAN_YEH = "\u06cc"

# Arabic script block (U+0600-U+06FF). Mojibake of Persian is dominated by these.
_ARABIC_START = 0x0600
_ARABIC_END = 0x06FF

_REPLACEMENT_CHAR = "\ufffd"


def _is_pure_ascii(text: str) -> bool:
    """True when *text* contains only ASCII characters (nothing to recover)."""
    return text.isascii()


def _has_arabic_char(text: str) -> bool:
    """True when *text* contains at least one Arabic-script character."""
    return any(_ARABIC_START <= ord(ch) <= _ARABIC_END for ch in text)


def looks_like_mojibake(text: str) -> bool:
    """Return ``True`` when *text* looks like UTF-8 -> Windows-1256 mojibake.

    This is a cheap pre-check; :func:`fix_persian_text` performs the actual
    round-trip and validates the result.
    """
    if not text or _is_pure_ascii(text):
        return False
    if _PERSIAN_YEH in text:
        return False
    return _has_arabic_char(text)


def fix_persian_text(text: str) -> str:
    """Return a readable version of *text*, recovering cp1256-mojibaked Persian.

    The original characters and ordering are preserved; nothing is reversed.
    Non-string, empty, pure-ASCII, and already-correct values are returned
    unchanged. If the round-trip fails (i.e. the text is not this kind of
    mojibake) the value is returned exactly as it was - never corrupted.
    """
    if not isinstance(text, str) or not text:
        return text
    if not looks_like_mojibake(text):
        return text

    try:
        recovered = text.encode("cp1256").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        # Not actually this kind of mojibake - leave it alone.
        return text

    if not recovered or _REPLACEMENT_CHAR in recovered:
        return text

    return recovered
