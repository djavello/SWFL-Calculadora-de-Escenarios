# Work Breakdown Structure

## [Release 16 · E16](../integration/release-v16.md)

Completed work includes the baseline adapter, shared comparison logic, private response checks, pinned server deployment and public browser verification. Synthetic AI validation is the remaining runtime work package.

## Earlier evidence

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Retrospective decomposition · Open work identified separately

## Deliverable hierarchy

![Five branches of the calculator work breakdown](diagrams/work-breakdown-structure.svg)

[Mermaid source](diagrams/work-breakdown-structure.mmd) · [Full SVG](diagrams/work-breakdown-structure.svg)

The codes below group work by deliverable. They do not represent historical stage numbers, elapsed time or sprint order.

| WBS | Work package | Completion evidence or boundary | Backlog |
| --- | --- | --- | --- |
| 1.1 | Data · Rolling flow checks | Completed · 864 totals reconciled (E02) | PB09 |
| 1.2 | Data · Reconstruction lineage | Pending evidence · missing input and export chain (E01) | PB06 |
| 2.1 | Modeling · Forecast benchmarks | Completed · first forecast and Ridge evaluation (E04) | PB10 |
| 2.2 | Modeling · Conditional engine | Implemented · simulator, conservative response and horizon logic (E03) | PB11 |
| 3.1 | Validation · Structural audit | Completed · paths, supply, counts and bounds (E05) | PB11 |
| 3.2 | Validation · Web parity | Pending · mappings and execution trace required (E08) | PB05 |
| 4.1 | Interface · Prototype | Published · site v14 (E07, E11) | PB12, PB16 |
| 4.2 | Interface · Indicator contract | Mapping and local adapter verified · live parity pending (E10, E11) | PB03, PB18 |
| 4.3 | Interface · Integration check | Pending verification · prototype displays a disconnect notice (E08) | PB04 |
| 5.1 | Governance · Scientific architecture | Published · G03 and G04 | PB13 |
| 5.2 | Governance · Dashboard diagrams | Completed · dashboard review (E08) | PB02 |
| 5.3 | Governance · Management records | Completed · management package (E09) | PB01 |
| 5.4 | Governance · Historical recovery | Pending evidence · early records incomplete (E06) | PB07 |
| 5.5 | Governance · Publication check | Completed · current documentation scope (R05) | PB08 |

The analyst owns all work packages. PB03 → PB04 → PB05 is a proposed verification sequence. No task duration or critical path is inferred.
