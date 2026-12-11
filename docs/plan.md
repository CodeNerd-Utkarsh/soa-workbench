# SoA Workbench — Delivery Plan

| | |
| --- | --- |
| **Version** | 0.1 · 2026-12-11 |
| **Spec / vision** | [`project03.md`](project03.md) (requirement IDs referenced below) |
| **Tracking** | [Milestones](https://github.com/CodeNerd-Utkarsh/soa-workbench/milestones) · [Issues](https://github.com/CodeNerd-Utkarsh/soa-workbench/issues) · [Project #5](https://github.com/users/CodeNerd-Utkarsh/projects/5) |

Living document: update it in the same PR as any scope or order change.

## 1. Milestones

| Milestone | Goal (exit criteria) | Issues | Status |
| --- | --- | --- | --- |
| **M0 · USDM foundations** | Generated USDM v4 models; CDISC samples round-trip; any USDM JSON renders as an SoA grid; learning notes written | #1–#6 | ⏳ Next |
| **M1 · Single-extractor review** | Upload a public protocol → mock extraction → split view → keyboard marking with audit log | #7–#13 | Backlog |
| **M2 · Disagreement review** | Two extractors reconciled; reviewer works a risk-sorted queue | #14–#16 | Backlog |
| **M3 · Footnotes + USDM export** | Footnotes linked/classified; reviewed grid exports as schema-valid USDM v4 | #17–#19 | Backlog |
| **M4 · LLM extractor + metrics** | Claude vision extractor behind config; per-extractor accuracy; gold-set export | #20–#21 | Backlog |

## 2. Order within M0

```mermaid
flowchart LR
  I1["#1 Skeleton"] --> I2["#2 USDM models"] --> I3["#3 Round-trip samples"] --> I4["#4 USDM → grid projection"] --> I5["#5 Grid viewer"]
  I2 --> I6["#6 USDM notes"]
  I4 --> I6
```

## 3. Definition of Done

- Linked issue closed by the PR (`Closes #N`); one branch per issue, small commits.
- Tests for new behaviour; CI green (lint, typecheck, tests, USDM model drift check).
- UI changes include a screenshot in the PR.
- Spec / plan / `usdm-notes.md` updated if behaviour or understanding changed.
- Board item moved to **Done**.
- No confidential documents, secrets or private registry URLs in the commit.
