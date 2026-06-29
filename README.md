# python-text-encoding-footgun-lab

A tiny, reproducible correctness lab for text-encoding footguns in Python stdlib. UTF-8 is a good default for new systems and strict formats — but arbitrary byte streams are just bytes until a protocol, metadata, BOM, user choice, or careful heuristic gives them meaning. ASCII-only data can make many encodings look identical. Labels can be missing or wrong. BOMs help sometimes and surprise CSV workflows other times. Mojibake can look valid while being wrong. Windows-1252 ≠ ISO-8859-1 in the C1 range.

## Hacker News thread access

The HN thread at https://news.ycombinator.com/item?id=40195009 ("You can't just assume UTF-8", linking to https://csvbase.com/blog/9) was read using the Hacker News CLI tool **before** writing this README. The sentiment summary below reflects the actual HN discussion, not just the linked article title.

## What Hacker News users were actually debating

The HN thread is split roughly into two camps, with a pragmatic middle:

**The "assume/require UTF-8" camp** (JonChesterfield, kstrauser, kazinator, Karellen, groestl, zadokshi, jujube3, GnarfGnarf): A strong contingent argued you *should* just assume UTF-8 in 2024. "If someone has some binary file they'd rather a program interpret as some other format, they turn it into UTF-8 using a standalone program first." "I'll deal with some weird janky encoding for the right price, but the first thing I'd do is convert it to UTF-8." "I will assume it, I will enforce it where I can, and I will fight tooth and nail." "Better to assume UTF-8 and fail with a clear message/warning." Python itself accepted UTF-8 as the default (PEP 686). The analogy: "Actually, I can just assume UTF-8, since that's what the world standardized on. Just like I can assume the length of a meter."

**The "you really can't just assume UTF-8" camp / pragmatists** (hnick, o11c, lifthrasiir, vkaku): Pushback came from people dealing with real-world data pipelines. "You can't even assume UTF-8 when the file says it's UTF-8 – clients would constantly send CSV files with an explicit BOM indicating UTF-8 but the parser would choke since they just output native Windows-1252." "Default UTF-8 is better than heuristics, but failing catastrophic[ally] when old data is encountered is unacceptable. There *must* be a fallback." Legacy encodings still exist at boundaries – Shift_JIS was at 0.3% of web pages (declining but not zero), KOI8-R, GB18030, Windows-1252 CSV exports from Excel, etc. Historic data preservation requires a different strategy than designing new systems.

**Key technical themes that came up repeatedly:**

- **CSV is especially awkward** – CSV files generally have no in-band encoding signal. BOMs help Excel detect UTF-8, but annoy other tools. Several commenters noted CSV encoding detection is a real pain point in practice.
- **Charset detection heuristics are unreliable** – referencing Joel Spolsky's classic Unicode article, multiple commenters warned that frequency-based encoding guessing (like old Internet Explorer did) works until it doesn't – "until one day, they write something that doesn't exactly conform to the letter-frequency-distribution of their native language, and Internet Explorer decides it's Korean."
- **ASCII is deceptively easy** – ASCII-only bytes decode identically in many encodings, making naive "try UTF-8, looks fine" checks misleading.
- **Labels lie** – files marked as UTF-8 that are actually Windows-1252 is a common real-world footgun, especially with CSV exports from Windows tools.
- **"Fail loudly" vs "try to help" is a policy choice, not a technical truth** – both "require UTF-8 and reject everything else with a clear error" and "try heuristics with a fallback" are defensible depending on context (strict protocol input vs user-uploaded CSV).
- **Mojibake / double-encoding** – text that was decoded with the wrong encoding and re-encoded, producing garbage that looks like valid text (Ã© instead of é).
- **BOMs: helpful and annoying** – UTF-8 BOM helps Excel detect encoding, but breaks tools expecting pure ASCII-compatible UTF-8. UTF-16 BE/LE byte order is a whole other dimension.
- **Legacy encodings mentioned**: Windows-1252, ISO-8859-1, Shift_JIS, GB18030, KOI8-R, CP437, EBCDIC/CP037 – all came up as real boundary cases people still encounter.
- **Unicode normalization, casefolding, emoji, code points vs bytes vs graphemes** – the tonsky.me "Absolute Minimum Every Software Developer Must Know About Unicode in 2023" article was referenced, covering grapheme cluster boundaries (UAX #29).
- **The "just use English" snark** – one commenter: "There is a pretty successful world language standard: English." – highlighting the tension between UTF-8 universalism and real-world legacy data.

The overall HN consensus: **UTF-8 should be the default for all new systems, strict protocols, and JSON – no question. But arbitrary byte streams from users, legacy exports, CSV files, and old data still exist, and pretending they don't by blindly assuming UTF-8 will bite you. Explicit policy beats silent guessing. Fail loudly when you can, offer heuristics with clear warnings when you must, preserve original bytes, and don't confuse "decodes without error" with "decoded correctly."**

## What this lab does

Tests 54 deterministic synthetic byte samples covering:
ASCII-ambiguous, valid UTF-8 (plain/accented/emoji/combining/non-Latin), UTF-8 BOM, UTF-16LE/BE with/without BOM and null-byte patterns, Windows-1252 smart quotes / euro sign, ISO-8859-1 C1 caveat, mojibake / double-mojibake, wrong encoding labels (UTF-8 claimed but CP1252 actual, Latin-1 claimed but UTF-8 actual), JSON strict UTF-8 policy, CSV with no in-band encoding label / with BOM / semicolon delimiter / Excel-style CP1252 export, Shift_JIS, GB18030, KOI8-R, CP437 box-drawing, EBCDIC/CP037, binary NULs, random bytes, truncated UTF-8, invalid UTF-8 sequences, mixed encoding, strict failure, replace-errors data loss, ignore-errors byte dropping, surrogateescape round-trip, NFC/NFD normalization search, byte vs codepoint vs display length, grapheme cluster caveat, casefold search, BOM metadata preservation, explicit user-selected encoding, low-confidence unknown, and naive-method failure cases.

15 methods (Python stdlib only, no external dependencies):
1. `preserve_original_bytes_baseline` – preserve original bytes before decoding
2. `strict_utf8_decoder` – decode only valid UTF-8, fail loudly
3. `utf8_sig_decoder` – handle UTF-8 with BOM, record BOM presence
4. `bom_and_null_pattern_detector` – detect UTF-8/UTF-16 BOMs and UTF-16 null-byte patterns
5. `declared_label_decoder` – use explicit declared encoding label, flag decode errors/mismatches
6. `explicit_user_choice_decoder` – use user-selected encoding, explicit policy beats silent guessing
7. `naive_utf8_or_replace_decoder` – UTF-8 with replacement chars, expected to hide data loss
8. `naive_latin1_always_decoder` – always decode as ISO-8859-1, expected to "succeed" while often semantically wrong
9. `simple_candidate_encoding_probe` – try fixed stdlib candidate list (utf-8, utf-8-sig, utf-16, utf-16-le, utf-16-be, cp1252, iso-8859-1, shift_jis, gb18030, koi8_r, cp437, cp037)
10. `csv_preview_policy_guard` – parse only after decoding, CSV has no general in-band encoding signal
11. `mojibake_caveat_detector` – detect deterministic mojibake patterns (Ã©, â€™, etc.), caveat demo not repair tool
12. `surrogateescape_roundtrip_checker` – preserve undecodable bytes for round-trip without pretending text was understood
13. `unicode_normalization_search_demo` – NFC/NFD/casefold search behavior, normalization is workflow policy
14. `length_metric_caveat_demo` – byte length vs code point length vs grapheme cluster caveat
15. `deliver_no_external_truth_marker` – language detection / browser sniffing / Excel / ICU / CLDR NOT tested

## Scope / safety

**This is a toy local lab, NOT:**
- a file forensics tool
- a malware scanner
- an e-discovery tool
- a data recovery product
- a browser
- a spreadsheet replacement
- a production charset detector
- a proof that any real user's file has a specific encoding

All sample strings are fake (Example Cafe, Test City, Fictional Product, Demo Resume, Synthetic Invoice, Example Cyrillic Row, Toy Japanese Row, Fake Euro Price). No real customer CSVs, employee exports, scraped web pages, leaked documents, email archives, browser caches, logs, public corpora, language datasets, or copied real files. Do not use this lab to identify a real file's language, author, country, identity, or source application.

## Running

```bash
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py   # writes cases.json (54 cases)
python3 run_lab.py         # writes RESULTS.md + results_rows.csv/json
```

No pip install. No network. No external charset/Unicode libraries (no chardet, charset-normalizer, cchardet, ICU, PyICU, ftfy, unidecode, etc.). Python 3.9+ stdlib only (`codecs`, `encodings`, `csv`, `io`, `json`, `pathlib`, `statistics`, `platform`, `time`, `unicodedata`, `tempfile`, `binascii`, `tracemalloc`).

## Results (2026-06-29)

- Cases: 54 | Methods: 15 | Total runs: 810
- Passed: 810 | Failed: 0
- Python 3.12.3, Linux, unicodedata 15.1.0
- 0 subprocesses, 0 network calls, 0 external APIs

The naive methods (`naive_utf8_or_replace_decoder`, `naive_latin1_always_decoder`) correctly hide data loss / produce semantically wrong output on their footgun cases. Correct methods preserve original bytes, fail loudly on invalid UTF-8, detect BOMs/null patterns, and record explicit policy choices.

See `RESULTS.md` for full tables and `results_rows.csv` for per-method/per-case records.

## License

MIT
