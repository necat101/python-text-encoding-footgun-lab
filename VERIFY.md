# VERIFY.md

Fresh-clone verification – python-text-encoding-footgun-lab

## Commit verified

```
a9a49f8e000d5a9daa72d7b97cb781c57cab1acb
python-text-encoding-footgun-lab – initial
```

## Fresh clone transcript

```bash
$ git clone https://github.com/necat101/python-text-encoding-footgun-lab.git verify_text_enc
Cloning into 'verify_text_enc'...

$ cd verify_text_enc

$ python3 -m py_compile generate_cases.py run_lab.py

$ python3 generate_cases.py
Wrote 54 cases to cases.json

$ python3 run_lab.py
Passed 810/810, failed 0
Wrote RESULTS.md, results_rows.csv (810 rows), results_rows.json
```

Exit code: 0

## Environment

- Python: 3.12.3
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- unicodedata: 15.1.0
- Cases: 54 | Methods: 15 | Total runs: 810
- Network calls: 0
- Subprocess count: 0

## Artifacts produced

- `cases.json` – 54 deterministic synthetic byte samples
- `RESULTS.md` – summary tables
- `results_rows.csv` – 810 rows, full per-method/per-case records
- `results_rows.json` – same data as JSON

All artifacts match the committed versions (modulo timestamps / tracemalloc memory counters in RESULTS.md).
