# Project Charter

## [Release 16 · E16](../integration/release-v16.md)

The calculator was released on the existing public URL. Scope remains nine cities, seven inputs and fourteen outputs. The optional AI evaluation has a separate acceptance gate.

## Earlier evidence

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Retrospective charter · Proposed working agreement

## Product goal

Help an analyst compare a hypothetical housing baseline with a user-defined change for one of nine Southwest Florida cities over four, five or six months. The analyst should be able to trace an input through the calculation and understand the limits of the results.

**Current position.** The Python model passed structural checks. The published calculator identifies its values as illustrative. Integration is **pending verification**. A user cannot rely on the prototype as evidence of audited model output (E03, E05, E07).

## Scope and success measures

| Workstream | Deliverable and success measure | Evidence |
| --- | --- | --- |
| Data | Distinguish overlapping observations from reconstructed months. Preserve the 864 rolling flow totals. | E01–E02, AC01 |
| Research | Compare predictive alternatives with a simple benchmark and disclose the limitations. | E04, AC02 |
| Simulation | Preserve requested first-month edits and record 14 indicators on consistent paths. | E03, E05, AC03 |
| Product | Inspect the public controls and demonstrate numerical parity separately before declaring integration. | E07–E08, AC04–AC07 |
| Governance | Keep source records private and connect each material claim to evidence. | E06, E09, AC08–AC10 |

Only the scenario calculator is in scope. Publishing underlying market records, guaranteeing forecasts, adding unrelated products and attributing causal effects fall outside this charter.

## Individual Scrum adaptation

The analyst owns the goal, orders the backlog, selects work and accepts increments. The same individual may develop and review the implementation. Generative AI can propose alternatives, draft documentation and assist with tests. The analyst checks source evidence and retains approval authority. No independent reviewer or historical Scrum ceremony is assumed.

For future work, select a goal from the [backlog](02_PRODUCT_BACKLOG.md), agree on acceptance evidence, inspect progress and record review findings in the [sprint log](08_SPRINT_LOG.md). Update risks and decisions when assumptions change. Only record an iteration once its actual boundaries and scope are known.

## Approval boundary

The approved inventory supports this retrospective charter. Original kickoff, delivery commitments, effort and formal authorization dates remain undocumented. Approval of this package and permission to publish it are separate from acceptance of the statistical audit.
