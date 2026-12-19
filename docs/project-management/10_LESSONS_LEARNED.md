# Lessons Learned

## [Release 16 · E16](../integration/release-v16.md)

A successful calculation can still display the wrong comparison. Check the reference and the values in every panel. Check the server revision pin before deployment and distinguish aggregate gains from city-level results.

## Earlier evidence

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Retrospective synthesis

## Findings from the evidence

These are retrospective interpretations of project records. No sprint retrospective meeting or private quotation is implied.

| Observation | Lesson | Follow-through |
| --- | --- | --- |
| E02 · All 864 rolling sums agree, but two free starting counts remain per flow. | Aggregate agreement cannot identify a unique monthly series. | PB06. Preserve input and export provenance alongside the aggregate check. |
| E04 · Ridge improved on the first forecast for 8 of 14 indicators and on carry-forward for 6. | A stronger result against one comparator can still fall short of a simple alternative. | D03. Report both comparisons and keep predictive claims limited. |
| E04 · Two sale-share outputs missed the conditional benchmark. | A conservative response weight is a policy choice whose effect needs separate evaluation. | R07. Keep the two outputs visibly exploratory. |
| E05 · Structural checks passed across 4,185 paths. | A passing model test says little about whether a browser displays the same calculation. | PB04–05. Record the execution path before comparing numbers. |
| E03, E08 · The interface and engine each have 14 fields but two definitions differ. | Field counts are insufficient for integration. | PB03. Approve a shared indicator dictionary. |
| E07, G01 · Site v1 and the first commit each fall on the preceding calendar day in Florida relative to UTC. | A date without an offset can move a milestone to the wrong day. | PB07. Preserve UTC instants and convert local dates consistently. |
| E06 · AI-assisted development has partial historical attribution. | A working script supports a technical claim but cannot establish who first proposed the mathematics. | Record the proposal, analyst decision and verification artifact in future reviews. |

## Next review question

Can the analyst reproduce one displayed result from a named engine version and a documented reference input? If the trace stops at the illustrative prototype, keep integration pending verification and record the missing step.
