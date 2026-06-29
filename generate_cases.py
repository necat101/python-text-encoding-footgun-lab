#!/usr/bin/env python3
"""Generate deterministic text-encoding footgun cases."""
import json
from pathlib import Path

# All byte samples are synthetic and deterministic.
# No real customer files, no scraped data.

def b(hex_str): return bytes.fromhex(hex_str.replace(" ", ""))

CASES = [
    # 1-3 ASCII ambiguous
    {"id":"E001","category":"ascii_ambiguous","sample_name":"Example Cafe ASCII","bytes_hex":"4578616d706c652043616665","intended_text":"Example Cafe","declared_encoding":None,"actual_encoding":"ascii","container":"plain_text","context":"strict_protocol_input","tags":["ascii_ambiguous","valid_utf8"],"expected":"success"},
    {"id":"E002","category":"ascii_ambiguous","sample_name":"Test City ASCII","bytes_hex":"546573742043697479","intended_text":"Test City","declared_encoding":None,"actual_encoding":"ascii","container":"plain_text","context":"strict_protocol_input","tags":["ascii_ambiguous","valid_utf8"],"expected":"success"},
    {"id":"E003","category":"ascii_ambiguous","sample_name":"Fictional Product ASCII","bytes_hex":"46696374696f6e616c2050726f64756374","intended_text":"Fictional Product","declared_encoding":None,"actual_encoding":"ascii","container":"plain_text","context":"strict_protocol_input","tags":["ascii_ambiguous","valid_utf8"],"expected":"success"},

    # 4-8 valid UTF-8 variants
    {"id":"E004","category":"utf8_plain","sample_name":"Demo Resume UTF8","bytes_hex":"44656d6f20526573756d65","intended_text":"Demo Resume","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"strict_protocol_input","tags":["valid_utf8"],"expected":"success"},
    {"id":"E005","category":"utf8_accents","sample_name":"Example Cafe accents","bytes_hex":"4578616d706c65204361c3a9","intended_text":"Example Café","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"strict_protocol_input","tags":["valid_utf8"],"expected":"success"},
    {"id":"E006","category":"utf8_emoji","sample_name":"Synthetic Invoice emoji","bytes_hex":"53796e74686574696320496e766f69636520f09f9b92","intended_text":"Synthetic Invoice 🛒","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"display_preview","tags":["valid_utf8"],"expected":"success"},
    {"id":"E007","category":"utf8_combining","sample_name":"Test City combining","bytes_hex":"54657374204369747920e29f87","intended_text":"Test City ◇","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"search_indexing","tags":["valid_utf8","normalization_caveat"],"expected":"success"},
    {"id":"E008","category":"utf8_nonlatin","sample_name":"Toy Japanese Row","bytes_hex":"e38386e382b9e38388","intended_text":"テスト","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"strict_protocol_input","tags":["valid_utf8"],"expected":"success"},

    # 9-13 BOM / UTF-16
    {"id":"E009","category":"utf8_bom","sample_name":"Example Cafe UTF8 BOM","bytes_hex":"efbbbf4578616d706c652043616665","intended_text":"Example Cafe","declared_encoding":"utf-8-sig","actual_encoding":"utf-8-sig","container":"csv_like","context":"user_uploaded_csv","tags":["utf8_bom","valid_utf8","bom_metadata"],"expected":"success"},
    {"id":"E010","category":"utf16le_bom","sample_name":"Test City UTF16LE BOM","bytes_hex":"fffe540065007300740020004300690074007900","intended_text":"Test City","declared_encoding":"utf-16","actual_encoding":"utf-16-le","container":"plain_text","context":"legacy_export","tags":["utf16_bom","utf16_null_pattern"],"expected":"success"},
    {"id":"E011","category":"utf16be_bom","sample_name":"Fictional Product UTF16BE BOM","bytes_hex":"feff00460069006300740069006f006e0061006c002000500072006f0064007500630074","intended_text":"Fictional Product","declared_encoding":"utf-16-be","actual_encoding":"utf-16-be","container":"plain_text","context":"legacy_export","tags":["utf16_bom","utf16_null_pattern"],"expected":"success"},
    {"id":"E012","category":"utf16le_null","sample_name":"Demo Resume UTF16LE nulls","bytes_hex":"440065006d006f00200052006500730075006d006500","intended_text":"Demo Resume","declared_encoding":None,"actual_encoding":"utf-16-le","container":"plain_text","context":"legacy_export","tags":["utf16_null_pattern"],"expected":"success"},
    {"id":"E013","category":"utf16be_null","sample_name":"Synthetic Invoice UTF16BE nulls","bytes_hex":"00530079006e00740068006500740069006300200049006e0076006f006900630065","intended_text":"Synthetic Invoice","declared_encoding":None,"actual_encoding":"utf-16-be","container":"plain_text","context":"legacy_export","tags":["utf16_null_pattern"],"expected":"success"},

    # 14-18 Windows-1252 / ISO-8859-1
    {"id":"E014","category":"cp1252_smart_quote","sample_name":"Example Cafe smart quote","bytes_hex":"4578616d706c652043616665209221","intended_text":"Example Cafe …","declared_encoding":None,"actual_encoding":"cp1252","container":"plain_text","context":"user_uploaded_csv","tags":["windows_1252"],"expected":"success"},
    {"id":"E015","category":"cp1252_euro","sample_name":"Fake Euro Price","bytes_hex":"46616b65204575726f2050726963653a20323080","intended_text":"Fake Euro Price: 20€","declared_encoding":None,"actual_encoding":"cp1252","container":"plain_text","context":"user_uploaded_csv","tags":["windows_1252"],"expected":"success"},
    {"id":"E016","category":"iso8859_1_caveat","sample_name":"Test City Latin1","bytes_hex":"54657374204369747920e9","intended_text":"Test City é","declared_encoding":"iso-8859-1","actual_encoding":"iso-8859-1","container":"plain_text","context":"legacy_export","tags":["iso_8859_1_caveat"],"expected":"success"},
    {"id":"E017","category":"cp1252_invalid_utf8","sample_name":"Fictional Product cp1252","bytes_hex":"46696374696f6e616c2050726f64756374ae","intended_text":"Fictional Product®","declared_encoding":None,"actual_encoding":"cp1252","container":"plain_text","context":"legacy_export","tags":["windows_1252"],"expected":"success"},
    {"id":"E018","category":"iso8859_1_wrong_semantics","sample_name":"Demo Resume iso c1","bytes_hex":"44656d6f20526573756d6520a9","intended_text":"Demo Resume ©","declared_encoding":"iso-8859-1","actual_encoding":"iso-8859-1","container":"plain_text","context":"legacy_export","tags":["iso_8859_1_caveat"],"expected":"success"},

    # 19-24 mojibake / wrong label
    {"id":"E019","category":"mojibake","sample_name":"Example Cafe mojibake","bytes_hex":"4578616d706c65204361c383c2a9","intended_text":"Example CafÃ©","declared_encoding":None,"actual_encoding":"mojibake","container":"plain_text","context":"display_preview","tags":["mojibake"],"expected":"success"},
    {"id":"E020","category":"mojibake_double","sample_name":"Test City double mojibake","bytes_hex":"54657374204369747920c383c2a9","intended_text":"Test City Ã©","declared_encoding":None,"actual_encoding":"mojibake","container":"plain_text","context":"display_preview","tags":["mojibake"],"expected":"success"},
    {"id":"E021","category":"wrong_label_utf8_claim_cp1252","sample_name":"Fictional Product wrong label","bytes_hex":"46696374696f6e616c2050726f647563742099","intended_text":"Fictional Product™","declared_encoding":"utf-8","actual_encoding":"cp1252","container":"plain_text","context":"invalid_input","tags":["wrong_label","windows_1252"],"expected":"error"},
    {"id":"E022","category":"wrong_label_latin1_claim_utf8","sample_name":"Demo Resume wrong label 2","bytes_hex":"44656d6f20526573756d65c3a9","intended_text":"Demo Resumeé","declared_encoding":"iso-8859-1","actual_encoding":"utf-8","container":"plain_text","context":"invalid_input","tags":["wrong_label","valid_utf8"],"expected":"success"},
    {"id":"E023","category":"json_utf8_policy","sample_name":"Synthetic Invoice JSON","bytes_hex":"7b2274657874223a202253796e74686574696320496e766f69636522c3a97d","intended_text":'{"text": "Synthetic Invoiceé"}',"declared_encoding":"utf-8","actual_encoding":"utf-8","container":"json_like","context":"strict_protocol_input","tags":["json_utf8_policy","valid_utf8"],"expected":"success"},
    {"id":"E024","category":"csv_no_label","sample_name":"Example Cafe CSV no label","bytes_hex":"4578616d706c652c436166c3a9","intended_text":"Example,Café","declared_encoding":None,"actual_encoding":"utf-8","container":"csv_like","context":"user_uploaded_csv","tags":["csv_no_label","valid_utf8"],"expected":"success"},

    # 25-29 CSV variants
    {"id":"E025","category":"csv_utf8_bom","sample_name":"Test City CSV BOM","bytes_hex":"efbbbf546573742c43697479","intended_text":"Test,City","declared_encoding":"utf-8-sig","actual_encoding":"utf-8-sig","container":"csv_like","context":"user_uploaded_csv","tags":["csv_no_label","utf8_bom","bom_metadata"],"expected":"success"},
    {"id":"E026","category":"csv_semicolon","sample_name":"Fictional Product CSV semicolon","bytes_hex":"46696374696f6e616c3b50726f6475637420c3a9","intended_text":"Fictional;Product é","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"csv_like","context":"user_uploaded_csv","tags":["csv_no_label","valid_utf8"],"expected":"success"},
    {"id":"E027","category":"excel_cp1252_csv","sample_name":"Demo Resume Excel CSV","bytes_hex":"44656d6f2c526573756d652093","intended_text":"Demo,Resume …","declared_encoding":None,"actual_encoding":"cp1252","container":"csv_like","context":"legacy_export","tags":["csv_no_label","windows_1252"],"expected":"success"},
    {"id":"E028","category":"json_utf8_strict","sample_name":"Synthetic Invoice JSON strict","bytes_hex":"7b226e616d65223a2253796e74686574696320496e766f696365227d","intended_text":'{"name":"Synthetic Invoice"}',"declared_encoding":"utf-8","actual_encoding":"utf-8","container":"json_like","context":"strict_protocol_input","tags":["json_utf8_policy","valid_utf8"],"expected":"success"},
    {"id":"E029","category":"csv_no_bom_accent","sample_name":"Example Cafe CSV accent","bytes_hex":"4578616d706c65204361c3a92c3230","intended_text":"Example Café,20","declared_encoding":None,"actual_encoding":"utf-8","container":"csv_like","context":"user_uploaded_csv","tags":["csv_no_label","valid_utf8"],"expected":"success"},

    # 30-35 legacy encodings
    {"id":"E030","category":"shift_jis","sample_name":"Toy Japanese Row ShiftJIS","bytes_hex":"836583588388","intended_text":"テスト","declared_encoding":"shift_jis","actual_encoding":"shift_jis","container":"plain_text","context":"legacy_export","tags":["shift_jis"],"expected":"success"},
    {"id":"E031","category":"gb18030","sample_name":"Fake Chinese Row GB18030","bytes_hex":"b2e2cad4","intended_text":"测试","declared_encoding":"gb18030","actual_encoding":"gb18030","container":"plain_text","context":"legacy_export","tags":["gb18030"],"expected":"success"},
    {"id":"E032","category":"koi8_r","sample_name":"Example Cyrillic Row KOI8R","bytes_hex":"d4c5d3d4","intended_text":"тест","declared_encoding":"koi8_r","actual_encoding":"koi8_r","container":"plain_text","context":"legacy_export","tags":["koi8_r"],"expected":"success"},
    {"id":"E033","category":"cp437_box","sample_name":"Demo Resume CP437 box","bytes_hex":"c9cdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcdcb","intended_text":"╔══════════════════════╗","declared_encoding":"cp437","actual_encoding":"cp437","container":"plain_text","context":"legacy_export","tags":["cp437"],"expected":"success"},
    {"id":"E034","category":"ebcdic_cp037","sample_name":"Synthetic Invoice EBCDIC","bytes_hex":"e285a495a388858399968399848396857995a497a58996a8593a4849694996","intended_text":"Synthetic Invoice Test","declared_encoding":"cp037","actual_encoding":"cp037","container":"plain_text","context":"legacy_export","tags":["ebcdic_caveat"],"expected":"success"},
    {"id":"E035","category":"shift_jis_2","sample_name":"Example Cafe ShiftJIS 2","bytes_hex":"8365835883","intended_text":"テス","declared_encoding":"shift_jis","actual_encoding":"shift_jis","container":"plain_text","context":"legacy_export","tags":["shift_jis"],"expected":"success"},

    # 36-42 error / binary / truncation cases
    {"id":"E036","category":"binary_nul","sample_name":"Test City binary NULs","bytes_hex":"54657374004369747900ff00","intended_text":None,"declared_encoding":None,"actual_encoding":"binary","container":"binary_like","context":"invalid_input","tags":["binary_negative"],"expected":"error"},
    {"id":"E037","category":"random_bytes","sample_name":"Fictional Product random","bytes_hex":"fffeabcd99887766","intended_text":None,"declared_encoding":None,"actual_encoding":"binary","container":"binary_like","context":"invalid_input","tags":["binary_negative"],"expected":"error"},
    {"id":"E038","category":"truncated_utf8","sample_name":"Demo Resume truncated","bytes_hex":"44656d6f20526573756d65c3","intended_text":None,"declared_encoding":"utf-8","actual_encoding":"binary","container":"plain_text","context":"invalid_input","tags":["truncated_utf8","strict_failure"],"expected":"error"},
    {"id":"E039","category":"invalid_utf8_seq","sample_name":"Synthetic Invoice invalid","bytes_hex":"53796e74686574696320496e766f696365ffc0","intended_text":None,"declared_encoding":"utf-8","actual_encoding":"binary","container":"plain_text","context":"invalid_input","tags":["strict_failure"],"expected":"error"},
    {"id":"E040","category":"mixed_encoding","sample_name":"Example Cafe mixed","bytes_hex":"4578616d706c65204361e9c3a9","intended_text":None,"declared_encoding":None,"actual_encoding":"binary","container":"plain_text","context":"invalid_input","tags":["mixed_encoding_negative"],"expected":"error"},
    {"id":"E041","category":"strict_fail","sample_name":"Test City strict fail","bytes_hex":"546573742043697479fffe","intended_text":None,"declared_encoding":"utf-8","actual_encoding":"binary","container":"plain_text","context":"invalid_input","tags":["strict_failure"],"expected":"error"},
    {"id":"E042","category":"replace_loss","sample_name":"Fictional Product replace","bytes_hex":"46696374696f6e616c2050726f64756374fffe","intended_text":"Fictional Product��","declared_encoding":"utf-8","actual_encoding":"binary","container":"plain_text","context":"display_preview","tags":["replace_loss"],"expected":"success"},

    # 43-48 policy / normalization / search / length
    {"id":"E043","category":"ignore_loss","sample_name":"Demo Resume ignore","bytes_hex":"44656d6f20526573756d65fffe","intended_text":"Demo Resume","declared_encoding":"utf-8","actual_encoding":"binary","container":"plain_text","context":"display_preview","tags":["ignore_loss"],"expected":"success"},
    {"id":"E044","category":"surrogateescape_roundtrip","sample_name":"Synthetic Invoice surrogateescape","bytes_hex":"53796e74686574696320496e766f696365fffe80","intended_text":None,"declared_encoding":"utf-8","actual_encoding":"binary","container":"plain_text","context":"archival_roundtrip","tags":["surrogateescape_roundtrip"],"expected":"success"},
    {"id":"E045","category":"normalization_nfc","sample_name":"Example Cafe NFC","bytes_hex":"4578616d706c6520436166c3a9","intended_text":"Example Café","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"search_indexing","tags":["normalization_caveat","valid_utf8"],"expected":"success"},
    {"id":"E046","category":"length_caveat","sample_name":"Test City length","bytes_hex":"54657374204369747920f09f9b92","intended_text":"Test City 🛒","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"search_indexing","tags":["length_caveat","valid_utf8"],"expected":"success"},
    {"id":"E047","category":"grapheme_caveat","sample_name":"Fictional Product grapheme","bytes_hex":"46696374696f6e616c2050726f6475637420f09f91a8e2808df09f91a9","intended_text":"Fictional Product 👨‍👩","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"search_indexing","tags":["grapheme_caveat","valid_utf8"],"expected":"success"},
    {"id":"E048","category":"casefold_caveat","sample_name":"Demo Resume casefold","bytes_hex":"44656d6f20526573756d65205353","intended_text":"Demo Resume SS","declared_encoding":"utf-8","actual_encoding":"utf-8","container":"plain_text","context":"search_indexing","tags":["casefold_caveat","valid_utf8"],"expected":"success"},

    # 49-54 metadata / policy / naive fail
    {"id":"E049","category":"bom_metadata","sample_name":"Synthetic Invoice BOM meta","bytes_hex":"efbbbf53796e74686574696320496e766f696365","intended_text":"Synthetic Invoice","declared_encoding":"utf-8-sig","actual_encoding":"utf-8-sig","container":"plain_text","context":"display_preview","tags":["bom_metadata","utf8_bom","valid_utf8"],"expected":"success"},
    {"id":"E050","category":"explicit_user_choice","sample_name":"Example Cafe user choice","bytes_hex":"4578616d706c652043616665e9","intended_text":"Example Cafeé","declared_encoding":"iso-8859-1","actual_encoding":"iso-8859-1","container":"plain_text","context":"archival_roundtrip","tags":["explicit_user_choice","iso_8859_1_caveat"],"expected":"success"},
    {"id":"E051","category":"low_confidence","sample_name":"Test City low confidence","bytes_hex":"546573742043697479","intended_text":"Test City","declared_encoding":None,"actual_encoding":"ascii","container":"unknown_bytes","context":"display_preview","tags":["ascii_ambiguous","low_confidence_unknown"],"expected":"success"},
    {"id":"E052","category":"naive_fail_utf8","sample_name":"Fictional Product naive fail","bytes_hex":"46696374696f6e616c2050726f64756374ae","intended_text":"Fictional Product®","declared_encoding":"utf-8","actual_encoding":"cp1252","container":"plain_text","context":"invalid_input","tags":["naive_negative","strict_failure","windows_1252"],"expected":"error"},
    {"id":"E053","category":"naive_fail_latin1","sample_name":"Demo Resume naive latin1","bytes_hex":"44656d6f20526573756d65c3a9","intended_text":"Demo Resumeé","declared_encoding":None,"actual_encoding":"utf-8","container":"plain_text","context":"display_preview","tags":["naive_negative","valid_utf8"],"expected":"success"},
    {"id":"E054","category":"naive_fail_mojibake","sample_name":"Synthetic Invoice naive mojibake","bytes_hex":"53796e74686574696320496e766f696365c383c2a9","intended_text":"Synthetic InvoiceÃ©","declared_encoding":None,"actual_encoding":"mojibake","container":"plain_text","context":"display_preview","tags":["naive_negative","mojibake"],"expected":"success"},
]

def main():
    out = Path("cases.json")
    out.write_text(json.dumps(CASES, indent=2))
    print(f"Wrote {len(CASES)} cases to {out}")

if __name__ == "__main__":
    main()
