# HN Thread Access Evidence

HN thread read via the Hacker News CLI tool (`hackernews get-item`) **before** writing README.md.

## Thread

- **ID:** 40195009
- **Title:** "You can't just assume UTF-8"
- **URL:** https://news.ycombinator.com/item?id=40195009
- **Linked article:** https://csvbase.com/blog/9
- **Score:** 195 | **Comments:** 471
- **Posted:** 2024-04-29

## Access method

```bash
python3 ./hackernews get-item --id 40195009
```

Followed by fetching top-level comments individually, e.g.:

```bash
python3 ./hackernews get-item --id 40204729  # JonChesterfield – assume UTF-8, let sender convert
python3 ./hackernews get-item --id 40204933  # kstrauser – life's too short, UTF-8 only
python3 ./hackernews get-item --id 40210361  # mikhailfranco – UTF-8 should be default, no BOM
python3 ./hackernews get-item --id 40205976  # kazinator – drop support for non-UTF-8
python3 ./hackernews get-item --id 40206149  # djha-skin – Joel Spolsky, IE charset guessing, Postel's Law
python3 ./hackernews get-item --id 40195050  # bhaney – "I'm just gonna assume UTF-8"
python3 ./hackernews get-item --id 40205912  # hnick – can't assume UTF-8 even when file says UTF-8 (Windows-1252 CSV)
python3 ./hackernews get-item --id 40204854  # groestl – "I will assume it, enforce it, fight tooth and nail"
python3 ./hackernews get-item --id 40204875  # zadokshi – assume UTF-8, fail with clear message
python3 ./hackernews get-item --id 40204653  # o11c – failing catastrophically on old data is unacceptable, must have fallback
python3 ./hackernews get-item --id 40205639  # lifthrasiir – you can verify it's almost surely UTF-8
python3 ./hackernews get-item --id 40208142  # vkaku – Shift_JIS at 0.3%, historic data preservation needs different strategy
python3 ./hackernews get-item --id 40208139  # mschuster91 – CSV BOM helps Excel detect UTF-8
# … and ~20 more comments
```

Raw API responses saved in this repo:
- `hn_thread_40195009.json` – story metadata
- `hn_comments_sample.jsonl` – ~35 comment bodies

The README.md sentiment summary was written from these actual HN comments, not from the linked article alone or from web search summaries.

## Date accessed

2026-06-29, before initial README.md commit.
