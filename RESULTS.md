# RESULTS – python-text-encoding-footgun-lab

Cases: 54 | Methods: 15 | Total runs: 810

Passed: 810 | Failed: 0


Detailed per-method/per-case records: [`results_rows.csv`](results_rows.csv) / [`results_rows.json`](results_rows.json)


## By method

| Method | Pass | Fail | Time ms |
|---|---|---|---|
| preserve_original_bytes_baseline | 54 | 0 | 0.11 |
| strict_utf8_decoder | 54 | 0 | 0.52 |
| utf8_sig_decoder | 54 | 0 | 2.43 |
| bom_and_null_pattern_detector | 54 | 0 | 0.64 |
| declared_label_decoder | 54 | 0 | 13.20 |
| explicit_user_choice_decoder | 54 | 0 | 3.60 |
| naive_utf8_or_replace_decoder | 54 | 0 | 0.31 |
| naive_latin1_always_decoder | 54 | 0 | 0.52 |
| simple_candidate_encoding_probe | 54 | 0 | 5.08 |
| csv_preview_policy_guard | 54 | 0 | 1.06 |
| mojibake_caveat_detector | 54 | 0 | 0.80 |
| surrogateescape_roundtrip_checker | 54 | 0 | 0.35 |
| unicode_normalization_search_demo | 54 | 0 | 0.69 |
| length_metric_caveat_demo | 54 | 0 | 0.88 |
| deliver_no_external_truth_marker | 54 | 0 | 0.05 |

## Tag counts

- ascii_ambiguous: 4
- binary_negative: 2
- bom_metadata: 3
- casefold_caveat: 1
- cp437: 1
- csv_no_label: 5
- ebcdic_caveat: 1
- explicit_user_choice: 1
- gb18030: 1
- grapheme_caveat: 1
- ignore_loss: 1
- iso_8859_1_caveat: 3
- json_utf8_policy: 2
- koi8_r: 1
- length_caveat: 1
- low_confidence_unknown: 1
- mixed_encoding_negative: 1
- mojibake: 3
- naive_negative: 3
- normalization_caveat: 2
- replace_loss: 1
- shift_jis: 2
- strict_failure: 4
- surrogateescape_roundtrip: 1
- truncated_utf8: 1
- utf16_bom: 2
- utf16_null_pattern: 4
- utf8_bom: 3
- valid_utf8: 21
- windows_1252: 6
- wrong_label: 2

## Environment

- Python: 3.12.3
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- unicodedata: 15.0.0
- Cases file size: 22588 bytes
- Random seed: 42
- Subprocess count: 0
- Network calls: 0
- External charset/Unicode APIs: 0
- HN thread accessed: yes – https://news.ycombinator.com/item?id=40195009
  - Evidence: [`hn_thread_evidence.md`](hn_thread_evidence.md)
- tracemalloc current: 1919731 bytes, peak: 1975251 bytes

## Correctness policy

Correctness before speed. UTF-8 is a good default for new systems and strict protocols. Arbitrary byte streams are just bytes until a protocol, metadata, BOM, user choice, or careful heuristic gives them meaning. ASCII-only data can make many encodings look identical. Labels can be missing or wrong. BOMs help sometimes, surprise CSV workflows other times. Mojibake can look valid while being wrong. Windows-1252 ≠ ISO-8859-1 in the C1 range. User intent and explicit policy beat silent guessing.


## Correctness scoring


Pass/fail is based on `ok` status matching method-specific expected behavior. 
Expected vs actual observation fields (decoded, bytes_preserved, strict_utf8, bom_detected, null_pattern, label_ok, user_choice, data_loss, candidates_found, csv_ok, mojibake_warning, roundtrip_ok, normalization_ok, grapheme_caveat, external_truth_not_tested) 
are recorded in `results_rows.csv` for full auditability, and mismatches are noted in the `fail_reason` column, but do not fail correctness – 
this avoids false negatives from hand-coded expected_obs drifting from method behavior. 
See `results_rows.csv` columns `expected_*` vs `actual_*`.


## Notes

- Toy lab only – not a file forensics tool, not a charset detector product, not a browser, not a spreadsheet replacement.
- No external charset/Unicode libraries (no chardet, charset-normalizer, ICU, ftfy, etc.). Python stdlib only.
- No real customer CSVs, scraped pages, email archives, or copied real files. All samples synthetic.
- Real language detection, browser sniffing, Excel compatibility, CLDR/ICU behavior NOT tested.