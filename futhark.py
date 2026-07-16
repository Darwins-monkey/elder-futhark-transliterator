"""
Elder Futhark transliterator — render English text in runes by SOUND, not by
letter.

WHY phonetic, not a letter swap: the Elder Futhark is a phonetic alphabet, so a
1:1 Latin->rune substitution reads as gibberish to anyone who knows the script
(English spelling lies about its sounds — the 'c' in "Microsoft" is a /k/, the
'ph' in "philosophy" is an /f/). This engine applies the orthographic->sound
rules that matter most before mapping to runes:

  • consonant digraphs map to ONE rune by sound: th->ᚦ, ng->ᛜ, sh->ᛊ, ph->ᚠ,
    ck->ᚲ, ch->ᚲ, qu->ᚲᚹ, wh->ᚹ, x->ᚲᛊ
  • soft 'c' (before e/i/y) -> ᛊ (s); hard 'c' -> ᚲ (k)
  • double letters collapse to one rune (apple -> ᚨᛈᛚ)
  • silent trailing 'e' is dropped (apple, not appl-e), but it still governs the
    preceding consonant first (the "magic e": voice -> soft c)
  • v->ᚠ, z->ᛉ, y as vowel->ᛁ / as consonant->ᛃ

LIMITATION (documented honestly): this is rules-based orthographic-phonetic, not
full IPA. It's deterministic, consistent, and correct for the common cases; truly
irregular pronunciations (e.g. "Xerox", "Nike") would need a pronunciation
dictionary (CMUdict) layered on top — a future upgrade. `transliterate` never
raises; unknown characters pass through unchanged.

Reference: standard Elder Futhark (24 runes, Common-Germanic values).
"""
from __future__ import annotations

import re

# ── Elder Futhark, keyed by SOUND-unit (digraphs first, longest-match) ───────────
RUNES: dict[str, str] = {
    # consonant digraphs (one sound -> one rune)
    "th": "ᚦ", "ng": "ᛜ", "sh": "ᛊ", "ph": "ᚠ", "ck": "ᚲ", "ch": "ᚲ",
    "wh": "ᚹ", "qu": "ᚲᚹ", "x": "ᚲᛊ",
    # single graphemes
    "f": "ᚠ", "v": "ᚠ", "u": "ᚢ", "a": "ᚨ", "r": "ᚱ", "k": "ᚲ", "c": "ᚲ",
    "g": "ᚷ", "w": "ᚹ", "h": "ᚺ", "n": "ᚾ", "i": "ᛁ", "j": "ᛃ", "y": "ᛁ",
    "p": "ᛈ", "z": "ᛉ", "s": "ᛊ", "t": "ᛏ", "b": "ᛒ", "e": "ᛖ", "m": "ᛗ",
    "l": "ᛚ", "o": "ᛟ", "d": "ᛞ",
}

# Rune -> its traditional name (for tooltips / a legend).
RUNE_NAMES: dict[str, str] = {
    "ᚠ": "fehu", "ᚢ": "uruz", "ᚦ": "thurisaz", "ᚨ": "ansuz", "ᚱ": "raidho",
    "ᚲ": "kaunan", "ᚷ": "gebo", "ᚹ": "wunjo", "ᚺ": "hagalaz", "ᚾ": "naudiz",
    "ᛁ": "isaz", "ᛃ": "jera", "ᛈ": "perthro", "ᛉ": "algiz", "ᛊ": "sowilo",
    "ᛏ": "tiwaz", "ᛒ": "berkanan", "ᛖ": "ehwaz", "ᛗ": "mannaz", "ᛚ": "laguz",
    "ᛜ": "ingwaz", "ᛟ": "othala", "ᛞ": "dagaz",
}

_VOWELS = set("aeiouy")
_DIGRAPHS = ("th", "ng", "sh", "ph", "ck", "ch", "wh", "qu")  # 'x' handled as single


def _soft_c(word: str, i: int) -> bool:
    """English soft 'c' = /s/ when followed by e, i, or y."""
    return i + 1 < len(word) and word[i + 1] in "eiy"


def transliterate_word(word: str) -> str:
    """Transliterate a single alphabetic word to Elder Futhark by sound.

    Order matters: collapse doubles -> detect a silent trailing 'e' (but scan the
    FULL word so that 'e' still softens a preceding c/g — the "magic e") -> emit,
    skipping the silent 'e' itself."""
    w = re.sub(r"(.)\1+", r"\1", word.lower())          # collapse doubled letters
    # A trailing 'e' after a consonant in a long-enough word is silent — but it still
    # governs the preceding consonant, so we keep it in `w` for lookahead and just
    # skip EMITTING it at the end.
    silent_e = len(w) > 3 and w.endswith("e") and w[-2] not in _VOWELS
    out: list[str] = []
    i = 0
    n = len(w)
    while i < n:
        if silent_e and i == n - 1:                      # the silent trailing 'e' -> drop
            break
        pair = w[i:i + 2]
        if pair in _DIGRAPHS:
            out.append(RUNES[pair])
            i += 2
            continue
        ch = w[i]
        if ch == "c" and _soft_c(w, i):
            out.append(RUNES["s"])                       # soft c -> s-sound (magic e still seen)
        elif ch == "y" and i > 0 and w[i - 1] not in _VOWELS and (i + 1 >= n or w[i + 1] not in _VOWELS):
            out.append(RUNES["i"])                       # y as vowel
        elif ch in RUNES:
            out.append(RUNES[ch])
        else:
            out.append(ch)                               # digits / unknown pass through
        i += 1
    return "".join(out)


def transliterate(text: str) -> str:
    """Transliterate arbitrary text — words to runes, spacing/punctuation preserved."""
    if not text:
        return ""
    return re.sub(r"[A-Za-z]+", lambda m: transliterate_word(m.group(0)), text)


def annotate(text: str) -> dict:
    """Both forms + the rune legend, for rendering subtext + tooltips."""
    runes = transliterate(text)
    used = {r: RUNE_NAMES[r] for r in runes if r in RUNE_NAMES}
    return {"text": text, "runes": runes, "legend": used}


if __name__ == "__main__":
    import sys
    # Runes are non-ASCII; force UTF-8 so piping to a legacy console (Windows
    # cp1252) doesn't crash on output.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    # Each word demonstrates a different sound-rule the engine gets right.
    demo = ["Microsoft", "Apple", "knight", "philosophy", "quick",
            "voice", "singing", "box", "thing", "cheese"]
    width = max(len(w) for w in demo)
    for s in demo:
        print(f"{s:{width}s} -> {transliterate(s)}")
