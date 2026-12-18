# Product Backlog

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Living backlog · Proposed order for analyst review

## Current order

This is the working queue for the analyst. The proposed order puts privacy remediation and field verification ahead of any claim that the web interface reproduces Python results. No item has a committed date, effort estimate or sprint assignment.

| Order / ID | Outcome and next action | Status | Dependency | Acceptance · evidence |
| --- | --- | --- | --- | --- |
| Closed · Statistical reliability | Retain original engine and v3. Explain historical associations in the dashboard. | Complete | Analyst approval | [Six-policy decision and automated protocol](../reliability.md) |
| 1 · Integration | [Local candidate verified](../integration/dashboard-candidate.md). Await approval before public release. Keep v3 local until remote processing is authorized. | Awaiting review | PB05 and PB06 | Browser and Python checks |
| 2 · PB07 | Seek dated early-stage records and review notes. Update chronology only where supported. | Pending evidence | Source availability | AC12 · E06 |
| 3 · Future visualizations | Consider historical chart context and dynamic relationship panels. | Deferred | Data rights and design review | Separate approval |
| 4 · Future indicators | Evaluate proposed additions beyond the current fourteen only after a model and contract review. | Deferred | Methodology and source evidence | Separate approval |
| 5 · Future functionality | Assess other intervention dates and a regional aggregate only if supported by the engine. | Deferred | Model support and validation | Separate approval |

PB04 verified synthetic transport. PB05 verified synthetic numerical agreement at display precision. The release candidate was tested locally. Public v14 remains separate.

## Completed evidence baseline

| ID | Completed outcome | Evidence |
| --- | --- | --- |
| PB16 | Removed the static dataset in v14 and checked cached and fresh responses | AC16 · E11 |
| PB04 | [Verified the private Worker and Python pilot](../integration/sites-render.md) across 243 authorized synthetic cases and two denial controls | AC06 · E14 |
| PB05 | [Compared 34,020 synthetic values](../integration/pb05-parity.md). Six one-ULP differences, zero display-precision mismatches | AC07 · E15 |
| PB06 | Statistical review closed by analyst approval. Retain original v3 for Port Charlotte (consistent with λ = 0.1). [Decision and limits](../../CHANGELOG.md#pb06-statistical-review) | AC11 · E01–E02 |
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
