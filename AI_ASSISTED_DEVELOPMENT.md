# Human decisions and generative AI assistance

## [Production scope · v16](docs/integration/release-v16.md)

Research assistance and runtime generation are separate. The selected-month reading uses calculated indicators. Gemini Flash testing for Relationships is pending free quota and is restricted to synthetic inputs.

## Research record

[Case study](README.md) · [Experiment log](EXPERIMENT_LOG.md) · [Validation](VALIDATION.md)

The analyst defined the question, chose the controls and accepted the final structural audit. ChatGPT assisted with mathematical exploration, drafting code and interpreting experiments. Codex helped recover the source, reproduce evaluations, review documentation and publish the approved work. The account below draws on partial conversation summaries and executable evidence. Individual equations cannot be attributed to a particular participant.

## Decision record

The recovered November 22–23, 2026 design discussions describe an interactive calculator. The following decisions are recorded for November 23 UTC.

| Analyst decision | How to check it |
| --- | --- |
| Preserve seven editable inputs and compute seven dependent indicators, including supply | [Control definitions](swfl_simulador_etapa6.py) and first-month assertions in the [audit](swfl_validacion_final_paso8.py) |
| Compare four-, five- and six-month paths | The audit compares common months across horizons. |
| Retain the multivariable engine and defer Monte Carlo | [Conditional response](MATHEMATICAL_MODEL.md) uses a deterministic linear solve. |
| Place charts on the left and controls on the right, with live updates and no initial scrolling | These are design criteria for a separate prototype. This Python package does not implement the interface. |

## Where review changed the interpretation

A favorable comparison with an earlier model can obscure a weak comparison with a simpler alternative. Ridge beat the first forecast on eight indicators but only beat carry-forward on six. The analyst retained the scenario framing. Similarly, the below-list and above-list shares performed poorly in conditional tests. A quarter-weight response expresses caution. It has no independent causal interpretation.

## Boundaries and accountability

- **Generative AI** assisted the development process. No language model runs inside the numerical engine.
- **Statistical reconstruction** estimates monthly levels under explicit constraints. Matching rolling totals cannot establish unique monthly observations.
- **Machine learning** appears in a separate supervised Ridge experiment. The final calculator uses conditional covariance and user-selected assumptions.
- **Human review** determined acceptance. Source hashes establish file integrity. Reproduced metrics establish agreement with reference calculations. Neither establishes forecast accuracy.

Raw conversations, market records and private spreadsheets are outside this repository. The early chronology and full prompt history remain incomplete.
