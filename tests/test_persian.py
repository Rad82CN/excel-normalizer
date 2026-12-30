"""Feature A - Persian Summary recovery."""

from __future__ import annotations

from app.utils.persian import fix_persian_text, looks_like_mojibake

ZWNJ = "\u200c"


def test_persian_only_is_recovered(mojibake):
    text = "بررسی حذف عنوان های تعریف شده در بک آفیس"
    assert fix_persian_text(mojibake(text)) == text


def test_mixed_persian_and_english_preserved(mojibake):
    text = "Scenario: به‌روزرسانی نمودار روند عملکرد با تغییر بازه زمانی"
    recovered = fix_persian_text(mojibake(text))
    assert recovered == text
    assert "Scenario" in recovered


def test_persian_with_numbers_and_punctuation(mojibake):
    text = "مبلغ ۱٬۲۰۰ تومان (مهم!) — نسخه ۲.۱ نیست"
    assert fix_persian_text(mojibake(text)) == text


def test_zwnj_and_nbsp_are_preserved(mojibake):
    text = "پیاده‌سازی موارد باقی‌مانده"
    assert fix_persian_text(mojibake(text)) == text
    # A non-breaking space corrupted as mojibake must come back as U+00A0.
    assert fix_persian_text(mojibake("\u00a0")) == "\u00a0"


def test_characters_are_not_reversed_or_duplicated(mojibake):
    text = "دیزاین چک"
    recovered = fix_persian_text(mojibake(text))
    assert recovered == text
    assert len(recovered) == len(text)
    assert recovered == text[::-1][::-1]


def test_empty_and_none_are_returned_unchanged():
    assert fix_persian_text("") == ""
    assert fix_persian_text(None) is None


def test_ascii_text_is_untouched():
    for text in (
        "Design Check",
        "Ticket #123 - fix the bug",
        "http://jira.example.com/browse/DC-1",
        "1234567890",
    ):
        assert fix_persian_text(text) == text


def test_already_correct_persian_is_untouched():
    for text in (
        "نام پزشک",
        "منصوره صفدری",
        "دکتر علیرضا دادپی",
        "مقصد(پی‌ال‌پی پزشکان)",
        "سلام دنیا",
        "سلام",
    ):
        assert fix_persian_text(text) == text
        # Text containing the Persian yeh is positively identified as genuine.
        if "ی" in text:
            assert looks_like_mojibake(text) is False


def test_mixed_ascii_and_correct_persian_is_untouched():
    text = "مبلغ‌ها (total) — 42"
    assert fix_persian_text(text) == text


def test_unrecoverable_text_is_not_corrupted():
    # Its first byte is invalid in the source; we must leave it untouched.
    broken = "¯ظ‡ ظ†ط³ط¨طھ ط¨ظ‡ ط¯ظˆط±ظ‡â€Œظ‡ط§غŒ ط²ظ…ط§ظ†غŒ"
    assert fix_persian_text(broken) == broken


def test_looks_like_mojibake_flags(mojibake):
    assert looks_like_mojibake(mojibake("سلام دنیا")) is True
    assert looks_like_mojibake("سلام دنیا") is False
    assert looks_like_mojibake("plain") is False
    assert looks_like_mojibake("") is False
