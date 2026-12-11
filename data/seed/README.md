# Seed data

Real, openly licensed Schedules of Activities to develop and test against: the **CDISC USDM v4.0.0
example studies** from [`cdisc-org/DDF-RA`](https://github.com/cdisc-org/DDF-RA/tree/v4.0.0/Documents/Examples) (tag `v4.0.0`).

```bash
make seed-fetch   # download the protocol PDFs (not committed) and verify every hash
make seed-verify  # check all files against manifest.json
```

| Study | USDM JSON | Protocol PDF | Visits | Activities | X marks (main SoA) | Conditions | Sub-timelines |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CDISC Pilot LZZT (xanomeline TTS, Alzheimer's) | committed | fetched | 12 | 36 | 122 | 2 | 3 |
| Eli Lilly NCT03421379 (nasal glucagon, diabetes) | committed | fetched | 7 | 34 | 56 | 25 | 2 |
| Alexion NCT04573309 (ALXN1840, Wilson disease) | committed | fetched | 50 | 44 | 377 | 26 | 4 |
| Observational SCOPE1 (synthetic test data) | committed | — | 6 | 4 | 9 | 3 | — |

Each study with a PDF is a **pair**: the source protocol and its correct USDM. That is what lets
the workbench measure extractor accuracy against a known answer.

## Licensing

- **USDM JSON files**: MIT, Copyright (c) 2022 CDISC. They are copied unchanged; the hashes are in `manifest.json`.
- **Protocol PDFs**: copyright of their sponsors (Eli Lilly and Company; Alexion). CDISC publishes them in the
  DDF-RA repository, but they are **not** redistributed here. `make seed-fetch` downloads them from the pinned
  tag into `data/seed/pdf/`, which is git-ignored.

## Updating to a new USDM release

1. Bump `source.tag` / `source.base_url` in `manifest.json`.
2. Re-download the JSONs, update every `sha256`, and refresh the table above.
3. Note any model changes in `docs/usdm-notes.md`.
