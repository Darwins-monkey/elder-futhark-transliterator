# Elder Futhark Transliterator

Render English text in runes **by sound, not by letter**.

**[▶ Try the live demo](https://Darwins-monkey.github.io/elder-futhark-transliterator/)**  ·  pure Python, zero dependencies

```
Microsoft  ->  ᛗᛁᚲᚱᛟᛊᛟᚠᛏ
philosophy ->  ᚠᛁᛚᛟᛊᛟᚠᛁ
quick      ->  ᚲᚹᛁᚲ
voice      ->  ᚠᛟᛁᛊ
```

## Why this isn't a letter-swap

The obvious way to "write in runes" is to map each Latin letter to a rune. It's
also wrong. The Elder Futhark is a **phonetic** alphabet — one rune per *sound* —
and English spelling lies about its sounds:

- the `c` in **Microsoft** is a /k/ (`ᚲ`), but the `c` in **voice** is an /s/ (`ᛊ`)
- the `ph` in **philosophy** is a single /f/ (`ᚠ`), not `p` + `h`
- the `x` in **box** is really /ks/ (`ᚲᛊ`)
- the trailing `e` in **voice** is silent — but it still *softens* the `c` before it

A 1:1 substitution renders all of these as gibberish to anyone who can actually
read the script. This engine applies the orthographic → sound rules first, then
maps to runes.

## Rules it implements

| Rule | Example | Result |
|------|---------|--------|
| Consonant digraphs → one rune | `th ng sh ph ck ch wh qu x` | `thing` → `ᚦᛁᛜ` |
| Hard vs. soft `c` | `cat` vs `city` | `ᚲ…` vs `ᛊ…` |
| Silent trailing `e` dropped | `apple` | `ᚨᛈᛚ` (no trailing rune) |
| …but "magic e" still softens | `voice` | soft `c` → `ᛊ`, then `e` dropped |
| Doubled letters collapse | `summer` | `mm` → one `ᛗ` |
| `v`→`ᚠ`, `y`-as-vowel→`ᛁ` | `nvidia`, `myth` | `ᚾᚠᛁᛞᛁᚨ`, `ᛗᛁᚦ` |

## Usage

**Python API**

```python
from futhark import transliterate, annotate

transliterate("Cast the bones")     # 'ᚲᚨᛊᛏ ᚦᛖ ᛒᛟᚾᛊ'
annotate("Odin")                    # {'text': 'Odin', 'runes': 'ᛟᛞᛁᚾ',
                                    #  'legend': {'ᛟ': 'othala', 'ᛞ': 'dagaz', ...}}
```

`transliterate` never raises; spacing, punctuation, and unknown characters pass
through unchanged.

**Command line**

```bash
python cli.py Microsoft Apple
echo "cast the bones" | python cli.py
python cli.py --legend Odin          # also prints the rune -> name legend
```

**Web** — open `index.html` in any browser (it's fully self-contained; the logic
is ported to JavaScript and verified byte-for-byte against the Python engine).

## Tests

```bash
pip install pytest
pytest
```

The tests pin the *sound* rules specifically — the cases where this engine and a
naive letter-swap diverge.

## Honest limitations

This is **rules-based orthographic-phonetic**, not full IPA. It's deterministic,
consistent, and correct for the common cases, but truly irregular pronunciations
(e.g. *Xerox*, *Nike*) would need a real pronunciation dictionary (CMUdict)
layered on top — a natural future upgrade. The rune inventory is the standard
Elder Futhark (24 runes, Common-Germanic values).

## License

MIT — see [LICENSE](LICENSE).
