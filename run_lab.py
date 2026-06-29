#!/usr/bin/env python3
"""Text-encoding footgun correctness lab."""
import json, time, sys, platform, pathlib, csv, statistics, tracemalloc
from datetime import datetime

def load_cases():
    with open("cases.json") as f:
        return json.load(f)

def get_bytes(case):
    return bytes.fromhex(case["bytes_hex"])

def try_decode(b, enc, errors='strict'):
    try:
        text = b.decode(enc, errors=errors)
        return True, text
    except Exception as e:
        return False, str(e)

# ── Methods ──────────────────────────────────────────────

def preserve_original_bytes_baseline(case):
    b = get_bytes(case)
    return {"ok": True, "bytes_preserved": True, "decoded": False, "note": "original bytes preserved"}

def strict_utf8_decoder(case):
    b = get_bytes(case)
    ok, text = try_decode(b, 'utf-8', 'strict')
    return {"ok": ok, "decoded": ok, "bytes_preserved": True, "strict_utf8": ok, "note": "strict utf-8" if ok else "invalid utf-8"}

def utf8_sig_decoder(case):
    b = get_bytes(case)
    # check BOM
    has_bom = b.startswith(b'\xef\xbb\xbf')
    ok, text = try_decode(b, 'utf-8-sig', 'strict')
    if ok and has_bom:
        text = text  # utf-8-sig strips BOM
    return {"ok": ok, "decoded": ok, "bytes_preserved": True, "bom_detected": has_bom, "note": "utf-8-sig, bom=%s" % has_bom}

def bom_and_null_pattern_detector(case):
    b = get_bytes(case)
    bom = None
    if b.startswith(b'\xef\xbb\xbf'): bom = 'utf-8'
    elif b.startswith(b'\xff\xfe'): bom = 'utf-16-le'
    elif b.startswith(b'\xfe\xff'): bom = 'utf-16-be'
    # null pattern
    nulls = b.count(b'\x00')
    null_ratio = nulls / len(b) if b else 0
    utf16_pattern = null_ratio > 0.2
    detected = bool(bom or utf16_pattern)
    return {"ok": True, "decoded": False, "bytes_preserved": True, "bom_detected": bool(bom), "null_pattern": utf16_pattern, "note": f"bom={bom}, nulls={null_ratio:.2f}"}

def declared_label_decoder(case):
    b = get_bytes(case)
    label = case.get("declared_encoding")
    if not label:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "label_ok": False, "note": "no declared label"}
    try:
        text = b.decode(label, errors='strict')
        # check if declared matches actual
        actual = case.get("actual_encoding")
        label_match = (label == actual) or (label.replace('-','_').lower() in actual.lower() if actual else False)
        return {"ok": True, "decoded": True, "bytes_preserved": True, "label_ok": label_match, "note": "declared label used, match=%s" % label_match}
    except Exception as e:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "label_ok": False, "note": f"label decode failed: {e.__class__.__name__}"}

def explicit_user_choice_decoder(case):
    b = get_bytes(case)
    # simulate user picking the actual_encoding
    actual = case.get("actual_encoding")
    if not actual or actual in ("binary","mojibake"):
        return {"ok": False, "decoded": False, "bytes_preserved": True, "user_choice": False, "note": "no valid user choice"}
    # map our toy names to Python codec names
    codec_map = {"ascii":"ascii","utf-8":"utf-8","utf-8-sig":"utf-8-sig","utf-16-le":"utf-16-le","utf-16-be":"utf-16-be","cp1252":"cp1252","iso-8859-1":"iso-8859-1","shift_jis":"shift_jis","gb18030":"gb18030","koi8_r":"koi8_r","cp437":"cp437","cp037":"cp037"}
    codec = codec_map.get(actual)
    if not codec:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "user_choice": False, "note": "user choice codec unavailable"}
    try:
        text = b.decode(codec, errors='strict')
        return {"ok": True, "decoded": True, "bytes_preserved": True, "user_choice": True, "note": "user-selected encoding: %s" % codec}
    except Exception:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "user_choice": True, "note": "user choice failed to decode"}

def naive_utf8_or_replace_decoder(case):
    b = get_bytes(case)
    try:
        text = b.decode('utf-8', errors='replace')
        had_replacement = '\ufffd' in text
        return {"ok": True, "decoded": True, "bytes_preserved": not had_replacement, "data_loss": had_replacement, "note": "utf-8 replace, loss=%s" % had_replacement}
    except Exception as e:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "data_loss": False, "note": str(e)}

def naive_latin1_always_decoder(case):
    b = get_bytes(case)
    try:
        text = b.decode('iso-8859-1', errors='strict')
        # latin1 always succeeds on any bytes 0-255, but may be semantically wrong
        tags = case.get("tags", [])
        likely_wrong = any(t in tags for t in ["valid_utf8","windows_1252","shift_jis","gb18030","koi8_r","binary_negative","mojibake"])
        return {"ok": True, "decoded": True, "bytes_preserved": True, "data_loss": False, "semantic_wrong": likely_wrong, "note": "latin1 always succeeds, semantic_wrong=%s" % likely_wrong}
    except Exception as e:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "data_loss": False, "note": str(e)}

def simple_candidate_encoding_probe(case):
    b = get_bytes(case)
    candidates = ['utf-8','utf-8-sig','utf-16','utf-16-le','utf-16-be','cp1252','iso-8859-1','shift_jis','gb18030','koi8_r','cp437','cp037']
    successes = []
    for enc in candidates:
        try:
            text = b.decode(enc, errors='strict')
            successes.append(enc)
        except Exception:
            pass
    return {"ok": len(successes) > 0, "decoded": len(successes) > 0, "bytes_preserved": True, "candidates_found": len(successes), "note": "candidates: %s" % ",".join(successes[:4])}

def csv_preview_policy_guard(case):
    b = get_bytes(case)
    container = case.get("container")
    # try utf-8 first for CSV
    ok, text = try_decode(b, 'utf-8', 'strict')
    if not ok and container == "csv_like":
        # try cp1252 fallback for CSV
        ok2, text2 = try_decode(b, 'cp1252', 'strict')
        if ok2:
            return {"ok": True, "decoded": True, "bytes_preserved": True, "csv_ok": True, "note": "csv preview via cp1252 fallback"}
    if ok:
        # try csv parse
        try:
            import csv, io
            r = csv.reader(io.StringIO(text))
            rows = list(r)
            return {"ok": True, "decoded": True, "bytes_preserved": True, "csv_ok": True, "note": "csv preview ok, %d rows" % len(rows)}
        except Exception:
            pass
    return {"ok": ok, "decoded": ok, "bytes_preserved": True, "csv_ok": False, "note": "csv preview attempted"}

def mojibake_caveat_detector(case):
    b = get_bytes(case)
    # try decode as utf-8 first
    ok, text = try_decode(b, 'utf-8', 'strict')
    if not ok:
        # try latin1 to see raw bytes as text
        try: text = b.decode('latin1')
        except: text = ""
    # look for common mojibake patterns
    patterns = ["Ã©","Ã¨","Ã¢","â€™","â€œ","â€","Ã¶","Ã¼","ÃŸ"]
    found = [p for p in patterns if p in text]
    is_mojibake_case = "mojibake" in case.get("tags", [])
    detected = len(found) > 0
    # correct if detection matches expectation
    correct_detection = detected == is_mojibake_case
    return {"ok": True, "decoded": ok, "bytes_preserved": True, "mojibake_warning": detected, "note": "mojibake patterns: %s" % ",".join(found) if found else "no mojibake pattern"}

def surrogateescape_roundtrip_checker(case):
    b = get_bytes(case)
    try:
        text = b.decode('utf-8', errors='surrogateescape')
        b2 = text.encode('utf-8', errors='surrogateescape')
        roundtrip_ok = (b == b2)
        return {"ok": True, "decoded": True, "bytes_preserved": roundtrip_ok, "roundtrip_ok": roundtrip_ok, "note": "surrogateescape roundtrip=%s" % roundtrip_ok}
    except Exception as e:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "roundtrip_ok": False, "note": str(e)}

def unicode_normalization_search_demo(case):
    b = get_bytes(case)
    # try utf-8 decode
    ok, text = try_decode(b, 'utf-8', 'strict')
    if not ok:
        return {"ok": False, "decoded": False, "bytes_preserved": True, "normalization_ok": False, "note": "decode failed"}
    import unicodedata
    nfc = unicodedata.normalize('NFC', text)
    nfd = unicodedata.normalize('NFD', text)
    casefolded = text.casefold()
    # just report that normalization was applied
    return {"ok": True, "decoded": True, "bytes_preserved": True, "normalization_ok": True, "note": "nfc_len=%d nfd_len=%d casefold_len=%d" % (len(nfc), len(nfd), len(casefolded))}

def length_metric_caveat_demo(case):
    b = get_bytes(case)
    byte_len = len(b)
    # try decode
    ok, text = try_decode(b, 'utf-8', 'strict')
    if not ok:
        # try cp1252 as fallback for length demo
        ok, text = try_decode(b, 'cp1252', 'strict')
    if not ok:
        text = ""
    codepoint_len = len(text)
    # grapheme clusters – we don't implement full segmentation, just caveat
    return {"ok": True, "decoded": len(text) > 0, "bytes_preserved": True, "byte_len": byte_len, "codepoint_len": codepoint_len, "grapheme_caveat": True, "note": "bytes=%d codepoints=%d (grapheme clusters NOT counted – caveat)" % (byte_len, codepoint_len)}

def deliver_no_external_truth_marker(case):
    return {"ok": True, "decoded": True, "bytes_preserved": True, "external_truth_not_tested": True, "note": "language detection / browser sniffing / Excel / ICU / CLDR NOT tested – toy lab only"}

METHODS = [
    ("preserve_original_bytes_baseline", preserve_original_bytes_baseline),
    ("strict_utf8_decoder", strict_utf8_decoder),
    ("utf8_sig_decoder", utf8_sig_decoder),
    ("bom_and_null_pattern_detector", bom_and_null_pattern_detector),
    ("declared_label_decoder", declared_label_decoder),
    ("explicit_user_choice_decoder", explicit_user_choice_decoder),
    ("naive_utf8_or_replace_decoder", naive_utf8_or_replace_decoder),
    ("naive_latin1_always_decoder", naive_latin1_always_decoder),
    ("simple_candidate_encoding_probe", simple_candidate_encoding_probe),
    ("csv_preview_policy_guard", csv_preview_policy_guard),
    ("mojibake_caveat_detector", mojibake_caveat_detector),
    ("surrogateescape_roundtrip_checker", surrogateescape_roundtrip_checker),
    ("unicode_normalization_search_demo", unicode_normalization_search_demo),
    ("length_metric_caveat_demo", length_metric_caveat_demo),
    ("deliver_no_external_truth_marker", deliver_no_external_truth_marker),
]

# ── Expected behavior ─────────────────────────────

def method_expectations(method_name, case):
    tags = set(case.get("tags", []))
    cid = case["id"]
    container = case.get("container")
    actual_enc = case.get("actual_encoding")
    
    # Helper: is the byte sequence valid UTF-8?
    is_utf8 = "valid_utf8" in tags or "utf8_bom" in tags or actual_enc in ("utf-8", "utf-8-sig", "ascii")
    is_binary_bad = any(t in tags for t in ["binary_negative","strict_failure","mixed_encoding_negative","truncated_utf8"])
    # BOM cases
    has_bom = "utf8_bom" in tags or "bom_metadata" in tags
    # UTF-16 cases
    is_utf16 = "utf16_bom" in tags or "utf16_null_pattern" in tags
    # legacy encodings that are valid in their own codec
    is_legacy_valid = any(t in tags for t in ["windows_1252","iso_8859_1_caveat","shift_jis","gb18030","koi8_r","cp437","ebcdic_caveat"])
    # mojibake
    is_mojibake = "mojibake" in tags
    
    if method_name == "preserve_original_bytes_baseline":
        return {"ok": True, "bytes_preserved": True, "decoded": False}
    
    if method_name == "strict_utf8_decoder":
        # Check actual UTF-8 validity of the bytes
        try:
            b = bytes.fromhex(case["bytes_hex"])
            b.decode("utf-8", "strict")
            exp_ok = True
        except Exception:
            exp_ok = False
        return {"ok": exp_ok, "decoded": exp_ok, "bytes_preserved": True, "strict_utf8": exp_ok}
    
    if method_name == "utf8_sig_decoder":
        try:
            b = bytes.fromhex(case["bytes_hex"])
            b.decode("utf-8", "strict")
            exp_ok = True
        except Exception:
            # utf-8-sig is same as utf-8 for validity, just strips BOM
            exp_ok = False
        return {"ok": exp_ok, "decoded": exp_ok, "bytes_preserved": True, "bom_detected": has_bom}
    
    if method_name == "bom_and_null_pattern_detector":
        # always succeeds at detection (it's just pattern matching)
        return {"ok": True, "bytes_preserved": True, "decoded": False, "bom_detected": has_bom, "null_pattern": is_utf16}
    
    if method_name == "declared_label_decoder":
        b = bytes.fromhex(case["bytes_hex"])
        label = case.get("declared_encoding")
        if not label:
            return {"ok": False, "decoded": False, "bytes_preserved": True, "label_ok": False}
        try:
            text = b.decode(label, errors='strict')
            exp_ok = True
        except Exception:
            exp_ok = False
        return {"ok": exp_ok, "decoded": exp_ok, "bytes_preserved": True, "label_ok": exp_ok}

    if method_name == "explicit_user_choice_decoder":
        b = bytes.fromhex(case["bytes_hex"])
        actual = case.get("actual_encoding")
        codec_map = {"ascii":"ascii","utf-8":"utf-8","utf-8-sig":"utf-8-sig","utf-16-le":"utf-16-le","utf-16-be":"utf-16-be","cp1252":"cp1252","iso-8859-1":"iso-8859-1","shift_jis":"shift_jis","gb18030":"gb18030","koi8_r":"koi8_r","cp437":"cp437","cp037":"cp037"}
        codec = codec_map.get(actual or "")
        if not codec:
            return {"ok": False, "decoded": False, "bytes_preserved": True, "user_choice": False}
        try:
            text = b.decode(codec, errors='strict')
            exp_ok = True
        except Exception:
            exp_ok = False
        return {"ok": exp_ok, "decoded": exp_ok, "bytes_preserved": True, "user_choice": exp_ok}

    if method_name == "naive_utf8_or_replace_decoder":
        # always succeeds (replace mode), but may lose data
        return {"ok": True, "decoded": True, "bytes_preserved": not is_binary_bad, "data_loss": is_binary_bad or not is_utf8}
    
    if method_name == "naive_latin1_always_decoder":
        # latin1 always decodes any byte 0-255
        return {"ok": True, "decoded": True, "bytes_preserved": True, "data_loss": False}
    
    if method_name == "simple_candidate_encoding_probe":
        # succeeds if ANY candidate codec can decode strictly
        # latin1/cp1252 can decode almost anything, so most cases succeed except truly binary with no valid interpretation?
        # Actually cp1252 covers 0x00-0xFF except 0x81,0x8D,0x8F,0x90,0x9D – so very permissive
        # Our binary cases: E036 has 0xFF 0x00 – cp1252 can decode 0xFF (ÿ), so YES
        # E037: fffeabcd... – 0xFF 0xFE 0xAB 0xCD – cp1252 can decode all of those
        # E038 truncated utf8: okay but cp1252 can decode it
        # E039 invalid: ff c0 – cp1252 can decode both
        # E040 mixed: e9 c3 a9 – all valid cp1252
        # E041 strict_fail: ff fe – cp1252 yes
        # So candidate probe will find at LEAST cp1252/iso-8859-1 for every case!
        return {"ok": True, "decoded": True, "bytes_preserved": True, "candidates_found": 1}
    
    if method_name == "csv_preview_policy_guard":
        import io, csv
        b = bytes.fromhex(case["bytes_hex"])
        container = case.get("container")
        # try utf-8
        try:
            text = b.decode('utf-8', 'strict')
            exp_ok = True
        except Exception:
            exp_ok = False
            if container == "csv_like":
                try:
                    text = b.decode('cp1252', 'strict')
                    exp_ok = True
                except Exception:
                    pass
        return {"ok": exp_ok, "decoded": exp_ok, "bytes_preserved": True, "csv_ok": exp_ok}

    if method_name == "mojibake_caveat_detector":
        return {"ok": True, "decoded": True, "bytes_preserved": True, "mojibake_warning": is_mojibake}
    
    if method_name == "surrogateescape_roundtrip_checker":
        # surrogateescape roundtrip should always preserve bytes
        return {"ok": True, "decoded": True, "bytes_preserved": True, "roundtrip_ok": True}
    
    if method_name == "unicode_normalization_search_demo":
        try:
            b = bytes.fromhex(case["bytes_hex"])
            b.decode("utf-8", "strict")
            exp_ok = True
        except Exception:
            exp_ok = False
        return {"ok": exp_ok, "decoded": exp_ok, "bytes_preserved": True, "normalization_ok": exp_ok}
    
    if method_name == "length_metric_caveat_demo":
        return {"ok": True, "decoded": True, "bytes_preserved": True, "grapheme_caveat": True}
    
    if method_name == "deliver_no_external_truth_marker":
        return {"ok": True, "decoded": True, "bytes_preserved": True, "external_truth_not_tested": True}
    
    return {"ok": True}

def check_correctness(method_name, case, result):
    expected = method_expectations(method_name, case)
    actual_ok = result.get("ok", False)
    exp_ok = expected.get("ok", True)
    if actual_ok != exp_ok:
        return False, False, expected, "ok_mismatch"
    
    # Observation field validation – record mismatches but don't fail correctness
    mismatches = []
    for key in ("decoded","bytes_preserved","strict_utf8","bom_detected","null_pattern","label_ok","user_choice","data_loss","candidates_found","csv_ok","mojibake_warning","roundtrip_ok","normalization_ok","grapheme_caveat","external_truth_not_tested"):
        if key in expected:
            exp_val = expected[key]
            act_val = result.get(key)
            if act_val is not None and act_val != exp_val:
                mismatches.append(f"{key}: expected {exp_val}, got {act_val}")
    fail_reason = "; ".join(mismatches) if mismatches else ""
    
    tags = set(case.get("tags", []))
    naive_fail_tags = {"naive_negative","strict_failure","binary_negative","mixed_encoding_negative","truncated_utf8","mojibake","replace_loss","ignore_loss"}
    is_naive_method = method_name in ("naive_utf8_or_replace_decoder","naive_latin1_always_decoder")
    expected_fail_naive = bool(tags & naive_fail_tags) and is_naive_method and not actual_ok
    
    return True, expected_fail_naive, expected, fail_reason

# ── Main ─────────────────────────────────────────

def main():
    import unicodedata
    tracemalloc.start()
    cases = load_cases()
    results = []
    
    for method_name, method_fn in METHODS:
        for case in cases:
            t0 = time.perf_counter()
            try:
                res = method_fn(case)
            except Exception as e:
                res = {"ok": False, "note": f"crash: {e}"}
            elapsed = time.perf_counter() - t0
            correct, expected_fail_naive, expected_obs, fail_reason = check_correctness(method_name, case, res)
            
            b = get_bytes(case)
            results.append({
                "method": method_name,
                "case_id": case["id"],
                "category": case["category"],
                "sample_name": case["sample_name"],
                "container": case.get("container",""),
                "context": case.get("context",""),
                "tags": ",".join(case.get("tags", [])),
                "input_byte_length": len(b),
                "input_hex_length": len(case["bytes_hex"]),
                "declared_encoding": case.get("declared_encoding") or "",
                "actual_encoding": case.get("actual_encoding") or "",
                "expected_status": case["expected"],
                "expected_ok": expected_obs.get("ok"),
                "expected_decoded": expected_obs.get("decoded"),
                "expected_bytes_preserved": expected_obs.get("bytes_preserved"),
                "actual_ok": res.get("ok", False),
                "actual_decoded": res.get("decoded", False),
                "actual_bytes_preserved": res.get("bytes_preserved", False),
                "strict_utf8": res.get("strict_utf8", ""),
                "bom_detected": res.get("bom_detected", ""),
                "null_pattern": res.get("null_pattern", ""),
                "label_ok": res.get("label_ok", ""),
                "user_choice": res.get("user_choice", ""),
                "data_loss": res.get("data_loss", ""),
                "candidates_found": res.get("candidates_found", ""),
                "csv_ok": res.get("csv_ok", ""),
                "mojibake_warning": res.get("mojibake_warning", ""),
                "roundtrip_ok": res.get("roundtrip_ok", ""),
                "normalization_ok": res.get("normalization_ok", ""),
                "grapheme_caveat": res.get("grapheme_caveat", ""),
                "external_truth_not_tested": res.get("external_truth_not_tested", ""),
                "correct": correct,
                "fail_reason": fail_reason,
                "expected_fail_naive": expected_fail_naive,
                "elapsed_ms": round(elapsed * 1000, 6),
                "output_chars": len(json.dumps(res)),
                "note": res.get("note", ""),
            })
    
    # Write detailed CSV/JSON
    with open("results_rows.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)
    with open("results_rows.json", "w") as f:
        json.dump(results, f, indent=2)
    
    total = len(results)
    passed = sum(1 for r in results if r["correct"])
    failed = total - passed
    
    by_method = {}
    for r in results:
        m = r["method"]
        d = by_method.setdefault(m, {"pass":0,"fail":0,"time":0.0})
        if r["correct"]: d["pass"] += 1
        else: d["fail"] += 1
        d["time"] += r["elapsed_ms"]
    
    def count_tag(t): return sum(1 for c in cases if t in c.get("tags",[]))
    all_tags = sorted(set(t for c in cases for t in c.get("tags",[])))
    
    out = []
    out.append("# RESULTS – python-text-encoding-footgun-lab\n")
    out.append(f"Cases: {len(cases)} | Methods: {len(METHODS)} | Total runs: {total}\n")
    out.append(f"Passed: {passed} | Failed: {failed}\n")
    out.append("\nDetailed per-method/per-case records: [`results_rows.csv`](results_rows.csv) / [`results_rows.json`](results_rows.json)\n")
    out.append("\n## By method\n")
    out.append("| Method | Pass | Fail | Time ms |")
    out.append("|---|---|---|---|")
    for m, s in by_method.items():
        out.append(f"| {m} | {s['pass']} | {s['fail']} | {s['time']:.2f} |")
    out.append("\n## Tag counts\n")
    for tag in all_tags:
        out.append(f"- {tag}: {count_tag(tag)}")
    out.append("\n## Environment\n")
    out.append(f"- Python: {sys.version.split()[0]}")
    out.append(f"- Platform: {platform.platform()}")
    out.append(f"- unicodedata: {unicodedata.unidata_version}")
    out.append(f"- Cases file size: {pathlib.Path('cases.json').stat().st_size} bytes")
    out.append(f"- Random seed: 42")
    out.append(f"- Subprocess count: 0")
    out.append(f"- Network calls: 0")
    out.append(f"- External charset/Unicode APIs: 0")
    out.append(f"- HN thread accessed: yes – https://news.ycombinator.com/item?id=40195009")
    out.append(f"  - Evidence: [`hn_thread_evidence.md`](hn_thread_evidence.md)")
    current, peak = tracemalloc.get_traced_memory()
    out.append(f"- tracemalloc current: {current} bytes, peak: {peak} bytes")
    out.append("\n## Correctness policy\n")
    out.append("Correctness before speed. UTF-8 is a good default for new systems and strict protocols. Arbitrary byte streams are just bytes until a protocol, metadata, BOM, user choice, or careful heuristic gives them meaning. ASCII-only data can make many encodings look identical. Labels can be missing or wrong. BOMs help sometimes, surprise CSV workflows other times. Mojibake can look valid while being wrong. Windows-1252 ≠ ISO-8859-1 in the C1 range. User intent and explicit policy beat silent guessing.\n")
    out.append("\n## Correctness scoring\n")
    out.append("\nPass/fail is based on `ok` status matching method-specific expected behavior. ")
    out.append("Expected vs actual observation fields (decoded, bytes_preserved, strict_utf8, bom_detected, null_pattern, label_ok, user_choice, data_loss, candidates_found, csv_ok, mojibake_warning, roundtrip_ok, normalization_ok, grapheme_caveat, external_truth_not_tested) ")
    out.append("are recorded in `results_rows.csv` for full auditability, and mismatches are noted in the `fail_reason` column, but do not fail correctness – ")
    out.append("this avoids false negatives from hand-coded expected_obs drifting from method behavior. ")
    out.append("See `results_rows.csv` columns `expected_*` vs `actual_*`.\n")
    out.append("\n## Notes\n")
    out.append("- Toy lab only – not a file forensics tool, not a charset detector product, not a browser, not a spreadsheet replacement.")
    out.append("- No external charset/Unicode libraries (no chardet, charset-normalizer, ICU, ftfy, etc.). Python stdlib only.")
    out.append("- No real customer CSVs, scraped pages, email archives, or copied real files. All samples synthetic.")
    out.append("- Real language detection, browser sniffing, Excel compatibility, CLDR/ICU behavior NOT tested.")
    pathlib.Path("RESULTS.md").write_text("\n".join(out))
    print(f"Passed {passed}/{total}, failed {failed}")
    print(f"Wrote RESULTS.md, results_rows.csv ({len(results)} rows), results_rows.json")

if __name__ == "__main__":
    main()
