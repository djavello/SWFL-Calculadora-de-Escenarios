# Product Backlog

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Living backlog · Proposed order for analyst review

## Current order

This is the working queue for the analyst. The proposed order puts privacy remediation and field verification ahead of any claim that the web interface reproduces Python results. No item has a committed date, effort estimate or sprint assignment.

| Order / ID | Outcome and next action | Status | Dependency | Acceptance · evidence |
| --- | --- | --- | --- | --- |
| 1 · PB04 | Trace one request from controls to results. Identify the actual calculation path and any missing connection. | [HTTPS rejection and wake verified](../integration/sites-render.md). Server-only credential provisioning and authenticated trace pending | PB03, PB16 and PB17 | AC06 · R02 · E14 |
| 2 · PB05 | Compare reference and edited paths with the approved engine across cities and horizons. Record exceptions. | Pending | PB04 and a demonstrated calculation path | AC07 · R02 |
| 3 · PB06 | Recover the authorized CSV and export procedure, or document which lineage steps remain unknown. | Pending evidence | Source availability | AC11 · E01–E02 |
| 4 · PB07 | Seek dated early-stage records and review notes. Update chronology only where supported. | Pending evidence | Source availability | AC12 · E06 |

If PB04 confirms a missing implementation, return the gap to the analyst for a scope decision. PB05 remains blocked until a working path exists. The proposed verification activities have no implied authorization to change production.

## Completed evidence baseline

| ID | Completed outcome | Evidence |
| --- | --- | --- |
| PB16 | Removed the static dataset in v14 and checked cached and fresh responses | AC16 · E11 |
| PB17 | [Tested the synthetic Render Free service](../integration/render-results.md) with authenticated requests, rejection checks, a cold wake and memory sampling | AC17 · E12, E13 |
| PB18 | Prepared and tested the local Stage 8 HTTP adapter | AC18 · E11 |
| PB01 | Approved management structure, eleven records and three diagrams | AC09 · E09 |
| PB02 | Reviewed dashboard diagrams, editable sources and illustrative screenshot for publication | AC08 · E08 |
| PB03 | Mapped all 14 outputs and seven edits locally. No live wiring. | AC05 · E10 |
| PB08 | Screened this documentation change set for restricted material. Repeat for every release. | AC10 · R05 |
| PB09 | Checked the three rolling flow series | AC01 · E02 |
| PB10 | Reproduced forecast and Ridge comparisons | AC02 · E04 |
| PB11 | Accepted the structural audit | AC03 · E05 |
| PB12 | Published the prototype and inspected illustrative behavior | AC04 · E07–E08 |
| PB13 | Published the scientific architecture | AC13 · G03–G04 |
| PB14 | Restored and byte-checked the private Sites v13 source archive | AC14 · E10 |
| PB15 | Compared the static host and Python alternatives without provisioning | AC15 · E10 |

## Maintenance rule

Retain IDs when reordering. At review, record the actual UTC date, owner decision, evidence link and any changed dependency. Move an item to completed only when its criteria pass. Evidence recovery can close with an explicit gap report while the historical question stays unresolved.
