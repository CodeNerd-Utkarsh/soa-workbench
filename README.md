# SoA Workbench

Review and mark **machine-extracted Schedules of Activities (SoA)** from clinical-trial protocols,
then export them as **CDISC USDM v4** study definitions.

Extractors (rule-based or LLM) get most SoA cells right, but nobody knows *which* cells.
SoA Workbench runs two independent extractions, sends a reviewer only the cells where they
disagree or are unsure, links every cell to its spot on the PDF page, and measures how accurate each extractor really is.

> Status: **planning**. See [`docs/plan.md`](docs/plan.md) and the [project board](https://github.com/users/CodeNerd-Utkarsh/projects/5).

## Why USDM

An SoA isn't stored as a grid in USDM. It is a timeline:

| You see | USDM v4 |
| --- | --- |
| Visit column | `Encounter`, placed by a `ScheduledActivityInstance` |
| Procedure row | `Activity` |
| An **X** in a cell | the activity's id is in `ScheduledActivityInstance.activityIds` |
| "Day 15 ± 2" | `Timing` with `windowLower` / `windowUpper` |
| Footnote "WOCBP only" | `Condition` with `appliesToIds` |

## Docs

- [`docs/project03.md`](docs/project03.md): vision, requirements (FR-*), USDM mapping
- [`docs/plan.md`](docs/plan.md): milestones, issues, Definition of Done

## Data

Seed data: the CDISC USDM v4 example studies (MIT); see [`data/seed/`](data/seed/README.md). Run `make seed-fetch` for the protocol PDFs.

Only public protocols (e.g. ClinicalTrials.gov). No confidential or employer documents.

## License

[Apache-2.0](LICENSE)
