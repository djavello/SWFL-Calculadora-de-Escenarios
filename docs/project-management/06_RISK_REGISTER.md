# Risk Register

## [Release 16 · E16](../integration/release-v16.md)

The server revision check initially blocked deployment and was updated to 94fc221. Retain the pin and verify it on releases. Residual risks include free-tier cold starts, uneven forecast accuracy across cities and external data handling. Keep real-data generation disabled.

## Earlier evidence

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Retrospective assessment · Current response plan

## Risk register and known issues

The analyst owns the responses below. Priorities are current qualitative judgments. High items can invalidate a product claim or expose restricted material. Medium items limit reproducibility or historical confidence. No historical probability scores are available.

| ID · Priority | Condition and consequence | Monitoring trigger | Response and closure evidence |
| --- | --- | --- | --- |
| R01 · High | Known discrepancy. Two UI fields differ from Python, so matching row counts can hide a wrong comparison (E03, E08). | Label, unit or aggregation changes | PB03 mapped the replacements locally. Verify their adoption in PB04–05. |
| R02 · High | Integration pending verification. Illustrative values could be read as audited results (E07–E08). | A claim of live model output or a new site version | PB04–05. Keep the prototype label until a traced calculation and parity checks pass. |
| R03 · High | Overlapping reconstruction and a reused test window limit forecast claims (E02, E04). | Predictive accuracy is claimed for actual observations | Retain the hypothetical description. Reopen AC02 if the pipeline changes. Require independent observations before a predictive claim. |
| R04 · Medium | Incomplete source lineage prevents exact regeneration of v3 (E01–E02). | New historical input or revised export | PB06. Compare authorized regenerated values by key and record exceptions. |
| R05 · High | Raw records, private notes or credentials could enter a public change (E01, E09). | Every proposed commit | PB08. Inspect staged names and content. Block release on any unresolved match. |
| R06 · Medium | Deployment dates or AI summaries may be mistaken for development history (E06, E07). | A new date, sprint or authorship claim | PB07. Require a named source, timestamp and scope. Keep unknowns explicit. |
| R07 · Medium | Weak conditional sale shares can be overinterpreted (E03–E04). | New comparison or change to response weights | Preserve the exploratory label. Review error against the previous-month benchmark before changing weights. |
| R08 · High | A pre-existing static asset was anonymously accessible and contained estimated series overlapping v3 (E10). | Any public build or rollback | Mitigated in v14 (PB16, E11). Check the static allowlist and cached bodies after each release. Review rights before sharing outputs. |

At each review, reassess the affected rows and link any change in treatment to the [decision log](07_DECISION_LOG.md). A mitigation in place does not automatically close the risk.
