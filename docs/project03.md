# SoA Workbench — extraction review & marking for clinical-trial Schedules of Activities

> Working name. Started 2026-12-11. Data model: **CDISC USDM v4.0.0** (latest tag on `cdisc-org/DDF-RA`).

## 1. Problem

Every clinical-trial protocol has a **Schedule of Activities (SoA)**: a grid with visits as columns,
procedures as rows, X marks in the cells, and footnotes that modify the Xs.
Turning that table (usually in a PDF) into structured data is the first step of digital protocol
work: EDC build, site budgets, patient calendars and USDM study definitions.

Extraction tools (rule-based or LLM) get perhaps 85–95% of cells right. The hard part is **trusting** the
output: the merged headers, continued pages, footnote superscripts, "Day −28 to −1" windows and
"every 3 cycles" rows are exactly where they fail. Today a person re-checks the whole grid by eye.

**SoA Workbench** shows a reviewer only what needs a human, records every decision with provenance,
measures how accurate the extractor actually is, and emits a valid **USDM v4** study definition.

## 2. Goals / non-goals

### Goals

1. Upload a protocol PDF → get an extracted SoA grid next to the source page.
2. **Disagreement-driven review**: run two independent extractions; route only disagreeing or low-confidence cells to the reviewer.
3. **Cell-level provenance**: every cell, header and footnote links to a bounding box on a PDF page.
4. Fast keyboard-first marking: accept / edit / flag / reject.
5. Footnotes as first-class objects, linked to the cells they modify.
6. Export valid **USDM v4 JSON** (validated against the official schema).
7. Per-document and per-extractor accuracy metrics computed from reviewer decisions.

### Non-goals (v1)

- Full protocol digitisation (objectives, eligibility, estimands). Only SoA plus the minimum study shell USDM needs.
- Multi-tenant SaaS, SSO, or 21 CFR Part 11 compliance. An audit trail exists, but it is not validated.
- Training custom ML models.

## 3. Data sources (public only)

- **ClinicalTrials.gov**: many studies attach full protocol PDFs (`Study Protocol` documents). Pull through the v2 API and pick 20–50 protocols with varied SoA layouts (oncology cycles, vaccine, pediatric, multi-part).
- **CDISC sample USDM files** in `cdisc-org/DDF-RA` and the `usdm` PyPI package examples, used as reference output.
- No employer or confidential protocols, ever. The repo may go public.

## 4. How the SoA maps to USDM v4 (the learning core)

The SoA grid is a **view** over a timeline graph:

| SoA concept | USDM v4 class | Key attributes |
| --- | --- | --- |
| Whole SoA | `ScheduleTimeline` (`mainTimeline=true`) | `instances`, `timings`, `entryId`, `exits` |
| Column header (visit) | `Encounter` | `name`, `label`, `type`, `previousId/nextId`, `scheduledAtId`, `transitionStartRule` |
| Column as a point in time | `ScheduledActivityInstance` | `encounterId`, `epochId`, `activityIds[]`, `defaultConditionId` |
| Row (procedure) | `Activity` | `name`, `label`, `definedProcedures[]` (`Procedure`), `biomedicalConceptIds`, `childIds` (row groups) |
| **An X in a cell** | membership: `activity.id ∈ instance.activityIds` | — |
| Phase band (Screening / Treatment / Follow-up) | `StudyEpoch` | `name`, `type` |
| "Day 15 ± 2" | `Timing` | `type`, `value` (ISO 8601 duration), `relativeFromScheduledInstanceId`, `windowLower/Upper`, `windowLabel` |
| Conditional footnote ("WOCBP only") | `Condition` | `text`, `appliesToIds[]` (activities / instances), `contextIds[]` |
| Plain footnote / remark | `CommentAnnotation` in `notes` | `text`, `codes` |
| Branch ("if PD → follow-up") | `ScheduledDecisionInstance` | `conditionAssignments` |
| Sub-schedule ("PK sampling on Day 1") | nested `ScheduleTimeline` via `Activity.timelineId` | — |

Containment: `Study → versions[StudyVersion] → studyDesigns[InterventionalStudyDesign] → {encounters, activities, epochs, scheduleTimelines}`; `StudyVersion.conditions` holds conditions.

**Provenance isn't in USDM.** Keep it in our own tables keyed by USDM `id`, and optionally emit it as
`ExtensionAttribute` (`url` = our namespace). Learning point: how USDM is meant to be extended.

Learning milestones baked into the plan: read the UML (`Deliverables/UML/dataStructure.yml`), generate pydantic models
from `Deliverables/API/USDM_API.json`, round-trip a CDISC sample file, then run the CDISC CORE rules on our output.

## 5. Users & core flow

Personas: **Extractor operator** (uploads, runs extraction), **Reviewer** (marks cells), **Adjudicator** (resolves reviewer conflicts; v2).

1. Upload PDF → app detects SoA page ranges (the user can override).
2. Extraction A and Extraction B run (different prompts/models, or a rule-based table parser vs an LLM).
3. **Reconcile**: align the two grids (row/column matching by normalized label + position) → each cell becomes `agree` / `disagree` / `only-A` / `only-B`, with a confidence.
4. **Review queue** sorted by risk: disagreements → low confidence → footnote-linked cells → the rest (sampled at N% for QA).
5. Reviewer marks cells; corrections update the canonical grid.
6. Footnote pass: confirm each superscript ↔ footnote link; classify each footnote (condition / timing note / remark).
7. Validate → export USDM v4 JSON, CSV and an annotated PDF.

## 6. Functional requirements

### Ingestion (FR-ING)

- FR-ING-1 Upload a PDF (≤50 MB); store it with a SHA-256 hash; render pages.
- FR-ING-2 Auto-detect candidate SoA pages (keyword + table-density heuristic); manual override.
- FR-ING-3 Handle SoAs split across pages (continued tables) and multiple SoAs (e.g. Part A / Part B, PK sub-schedule).

### Extraction (FR-EXT) — ports & adapters, so extractors are swappable

- FR-EXT-1 `Extractor` interface → an intermediate `GridDraft` (rows, columns, header tiers, cells, footnotes, bboxes, confidence).
- FR-EXT-2 Adapters: `mock` (fixtures, default, no network), `pdfplumber`/`camelot` rule-based, `llm` (Claude, vision on page images).
- FR-EXT-3 Every extracted element carries `page`, `bbox` and `extractor_run_id`.

### Reconciliation (FR-REC)

- FR-REC-1 Align rows/columns across the two drafts (normalized text + order; Hungarian match on similarity).
- FR-REC-2 Classify each cell's agreement; compute a risk score.
- FR-REC-3 A configurable sampling rate for "agreed" cells, so silent shared errors can still be caught.

### Review & marking (FR-REV)

- FR-REV-1 Split view: PDF page with bbox highlights ↔ editable grid. Selecting either side highlights the other.
- FR-REV-2 Keyboard: `A` accept, `E` edit, `F` flag + comment, `R` reject, `J/K` next/prev in queue, arrows to move.
- FR-REV-3 Cell states: `pending → accepted | corrected | flagged | rejected`; every change is an append-only audit event (who, when, before, after, reason).
- FR-REV-4 Edit the structure too: add/merge/split rows and columns, set row groups and epoch bands.
- FR-REV-5 Visit header editor: name, nominal day, window (−/+), relative-to.
- FR-REV-6 Progress bar: % of queue reviewed, items remaining by risk tier.

### Footnotes (FR-FN)

- FR-FN-1 List footnotes with their superscript keys; show every cell and header that references each one.
- FR-FN-2 Classify each footnote → `Condition` | `Timing note` | `CommentAnnotation`.
- FR-FN-3 For conditions, a structured `appliesToIds`/`contextIds` picker (and, in v2, an LLM-suggested rule).

### USDM (FR-USDM)

- FR-USDM-1 Map the canonical grid → USDM v4 objects (table in §4); stable, deterministic ids.
- FR-USDM-2 Validate output against `USDM_API.json`; show errors inline, linked back to cells.
- FR-USDM-3 Import an existing USDM JSON → render it as an SoA grid (proves the round-trip).
- FR-USDM-4 (v2) Run CDISC CORE USDM rules and show the results.

### Metrics (FR-MET)

- FR-MET-1 Per document: cells reviewed, correction rate, time spent, footnote link accuracy.
- FR-MET-2 Per extractor: precision/recall of X marks, header accuracy, and footnote-link accuracy against the reviewed ground truth.
- FR-MET-3 Export the reviewed gold set (PDF hash + canonical grid) as a benchmark dataset.

### Export (FR-EXP)

- FR-EXP-1 USDM JSON, flat CSV (activity × encounter), annotated PDF, metrics JSON.

## 7. Non-functional

- Runs fully offline in `mock` mode with fixture protocols. The LLM adapter is enabled only through config plus an API key.
- Reviewing a 40×25 grid stays responsive (<100 ms per keystroke action).
- Every reviewer action is reproducible from the audit log (event-sourced cell state).
- No PHI is involved, but treat uploads as confidential by default and keep them out of logs.

## 8. Proposed stack (mirrors RailSight, to reuse experience)

- **apps/web**: React + TypeScript + Vite + Tailwind + TanStack Query; `pdfjs-dist` for rendering + bbox overlay; a grid built from a custom virtualized table (tables like AG Grid fight merged headers).
- **apps/api**: FastAPI + SQLAlchemy 2 + Alembic, Python 3.13, `uv`; pydantic models **generated from `USDM_API.json`** (`datamodel-code-generator`); `pdfplumber` for words and bboxes.
- Postgres 16 (JSONB for drafts), local file store for PDFs (S3 later), background worker for extraction.
- Optional: `usdm` PyPI package (v0.67.0) as a cross-check and Excel import.
- CI: GitHub Actions (lint, tests, typecheck, schema validation of export fixtures).

## 9. Milestones

- **M0 — USDM foundations**: repo skeleton; generate USDM pydantic models; round-trip CDISC sample JSON; a "USDM → SoA grid" read-only renderer (FR-USDM-3). *Learning goal: understand the timeline graph.*
- **M1 — Single-extractor review**: PDF upload + render, mock extractor, split view, cell marking + audit log, CSV export.
- **M2 — Disagreement review**: second extractor (rule-based), reconciliation, risk-sorted queue, sampling.
- **M3 — Footnotes + USDM export**: footnote linking/classification, grid → USDM v4, schema validation with errors linked back to cells.
- **M4 — LLM extractor + metrics**: Claude vision adapter, per-extractor accuracy dashboard, gold-set export.
- **v2 ideas**: CORE rules, the SoA linter (endpoint-timepoint coverage, window overlaps, blood-volume totals), amendment diff, adjudication between two reviewers with inter-rater kappa.

## 10. Open questions

- Repo name and license (RailSight used Apache-2.0, public).
- Should M0 also cover the visual timeline view (a graph of instances + timings) as a learning tool?
- Which 20 ClinicalTrials.gov protocols make the fixture set? This is a selection script in M1.

## References

- CDISC DDF-RA (USDM model, API, IG, CT, rules): <https://github.com/cdisc-org/DDF-RA> (tag `v4.0.0`)
- USDM API (pydantic/FastAPI source): <https://github.com/cdisc-org/usdm_api>
- `usdm` Python package: <https://pypi.org/project/usdm/>
- USDM M11 resources: <https://github.com/data4knowledge/usdm_m11_resources>
