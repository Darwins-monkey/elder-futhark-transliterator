"""Tests for the English -> Elder Futhark phonetic transliterator.

These pin the SOUND rules that distinguish the engine from a naive letter-swap.
Run with:  pytest
"""
from futhark import transliterate, transliterate_word, annotate, RUNES


def test_hard_c_is_k_rune():
    # 'c' before a consonant/back-vowel is a /k/ -> kaunan, not a separate glyph
    assert transliterate("cat") == "ᚲᚨᛏ"
    assert transliterate("Microsoft") == "ᛗᛁᚲᚱᛟᛊᛟᚠᛏ"


def test_soft_c_is_s_rune():
    # 'c' before e/i/y is an /s/ -> sowilo; the magic-e softens c AND is then dropped
    assert transliterate_word("voice") == "ᚠᛟᛁᛊ"               # v->f, soft c->s, silent e gone
    assert transliterate_word("city").startswith(RUNES["s"])


def test_consonant_digraphs_collapse_to_one_rune_by_sound():
    assert transliterate("th") == "ᚦ"                          # thurisaz
    assert transliterate_word("alphabet") == "ᚨᛚᚠᚨᛒᛖᛏ"          # ph -> fehu (/f/)
    assert transliterate_word("boeing").endswith("ᛜ")          # ng -> ingwaz
    assert "ᚲ" in transliterate_word("lockheed")               # ck -> kaunan


def test_silent_trailing_e_dropped():
    assert transliterate_word("apple") == "ᚨᛈᛚ"                # no trailing ehwaz
    assert not transliterate_word("apple").endswith(RUNES["e"])


def test_double_letters_collapse():
    assert transliterate_word("summer") == "ᛊᚢᛗᛖᚱ"             # mm -> one mannaz


def test_v_maps_to_fehu_and_y_vowel_to_isaz():
    assert transliterate_word("nvidia") == "ᚾᚠᛁᛞᛁᚨ"            # v->ᚠ
    assert transliterate_word("myth") == "ᛗᛁᚦ"                 # y as vowel -> isaz, th digraph


def test_spacing_and_unknown_passthrough():
    out = transliterate("Hello World!")
    assert " " in out and out.endswith("!")                    # punctuation/space preserved


def test_deterministic_and_nonempty():
    a = transliterate("Odin Thor")
    b = transliterate("Odin Thor")
    assert a == b and a.strip()


def test_annotate_returns_legend():
    res = annotate("Apple")
    assert res["runes"] == "ᚨᛈᛚ"
    assert "ᚨ" in res["legend"] and res["legend"]["ᚨ"] == "ansuz"


def test_empty_input():
    assert transliterate("") == ""
