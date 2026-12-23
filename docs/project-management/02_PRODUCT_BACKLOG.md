# Product Backlog

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Living backlog · Proposed order for analyst review

## Current order

The public calculator is operational. Version 20 is live. The optional AI experiment is outside the release path. Historical evidence gaps do not reopen completed work.

| Order / ID | Outcome and next action | Status | Dependency | Acceptance · evidence |
| --- | --- | --- | --- | --- |
| Release 20 | Answer single and combined adjustments in the selected month in English and Spanish | Complete | Same-month baseline | [E20](../integration/release-v20.md) |
| Release 19 | Add Statistics and share the starting month across tabs | Complete | Shared scenario state | [E20](../integration/release-v20.md) |
| Release 18 | Compare scenarios across cities in Relationships | Complete | Existing engine | [E20](../integration/release-v20.md) |
| Release 17 | Switch between English and Spanish while preserving scenario state | Complete | Release 16 | [E17](../integration/release-v17.md) |
| Release 16 | Publish the integrated calculator and confirm both comparison modes | Complete | PB04–PB06 | [E16](../integration/release-v16.md) |
| 1 · Optional Gemini pilot | Test Gemini Flash with synthetic inputs only. Check support for claims, latency, cache reuse and fallback. | Deferred | Free quota, no billing | Record actual responses and validation. Real inputs require separate permission. |
| 2 · PB07 | Seek dated early-stage records and review notes. Update chronology only where supported. | Pending evidence | Source availability | AC12 · E06 |
| 3 · Future visualizations | Further visualization changes are outside v20. | Deferred | Data rights and design review | Separate approval |
| 4 · Future indicators | Evaluate proposed additions beyond the current fourteen only after a model and contract review. | Deferred | Methodology and source evidence | Separate approval |
| 5 · Future functionality | Assess other intervention dates and a regional aggregate only if supported by the engine. | Deferred | Model support and validation | Separate approval |

PB04 verified synthetic transport. PB05 verified synthetic numerical agreement at display precision. The public deployment supersedes the v14 checkpoint. See E16.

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
| PB03 | Mapped all 14 outputs and seven edits locally. Live wiring followed in E16. | AC05 · E10 |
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
