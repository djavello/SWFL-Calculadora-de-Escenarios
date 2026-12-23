# Acceptance Criteria

## [Release 20 · E20](../integration/release-v20.md)

Passed in the private suite for the tested inputs across nine cities and two languages. Each edited question uses the selected month, keeps all changes visible and compares with the same-month baseline. Three public Cape Coral examples matched the private results. See E20 for coverage limits.

## [Release 17 · E17](../integration/release-v17.md)

Passed in synthetic tests. Switching languages preserves the active tab, selected indicator, scenario values and controls without a new calculation request. A separate live check confirmed visible value continuity on Overview.

## [Release 16 · E16](../integration/release-v16.md)

Accepted for v16: identical complete responses for 27 local comparisons, matching reference periods across panels, preserved inputs and a live Fort Myers check. Pending separately: synthetic Gemini quality, latency, caching and fallback checks.

## Earlier evidence

[Scenario Lab · Project Management](README.md) / [Evidence register](README.md#evidence-register) · Retrospective checks and proposed completion criteria

## Acceptance matrix

AC01–04 and AC13 summarize recorded checks. AC05–12 are proposed review criteria. A pending evidence item identifies a missing record and carries no finding about whether an earlier task occurred.

| ID | Check and pass condition | Current disposition |
| --- | --- | --- |
| AC01 | Sum each three-month window for sales, new listings and pending sales across nine cities. Require all 864 totals to agree. | Passed · E02. Monthly uniqueness remains unproven. |
| AC02 | Reproduce the 28 forecast MAEs at three decimals and 42 Ridge MAEs at four decimals. Record the carry-forward benchmark. | Passed · E04. This verifies reproduction only. |
| AC03 | Run the Stage 8 audit with assertions enabled. Require 4,185 paths, 20,925 rows, 12,852 first-month checks, zero unchanged-baseline difference and no unexpected supply directions. | Passed · E05. Structural acceptance only. |
| AC04 | Inspect the seven sliders, horizon options, a city change, a displayed comparison and reset. | Observed · E08. Illustrative behavior only. |
| AC05 | Map all 14 displayed and modeled fields by unit, definition, date and rounding. Resolve or label each unmatched metric. | Mapped locally · PB03, E10 |
| AC06 | Trace a reproducible input to the engine version, reference input, output record and displayed result. Record any missing link. | Passed for the synthetic API trace · PB04, E14. Browser display and numerical parity pending. |
| AC07 | After AC06 passes, compare unedited and edited results across nine cities and three horizons. Require agreement at the approved display precision for every mapped field and flag missing results. | Passed at mapped precision for synthetic inputs only · PB05, E15. Six raw differences. |
| AC08 | Check three dashboard diagrams, their editable sources, the screenshot and the distinction between visual and model evidence. Require analyst approval. | Reviewed for publication · PB02 |
| AC09 | Review eleven management documents, three Mermaid sources and three SVGs. Check links, UTC conversions and evidence gaps. Require analyst approval. | Approved structure and diagrams · PB01 |
| AC10 | Inspect the approved change set for private records, secrets, archives and raw conversations. Require no unresolved findings and publication authorization. | Screened and authorized · PB08 |
| AC11 | Establish the input identity, transformation sequence and export steps. Compare all city-month keys and values with v3. | Evidence incomplete · PB06 |
| AC12 | Support each recovered milestone with a source and date precision. Mark unresolved history explicitly. | Partial · PB07 |
| AC13 | Publish scientific SVG and Mermaid with a separate Ridge branch, cross-stage assistance and structural validation label. | Published · G03–G04 |
| AC14 | Restore the v13 ZIP and compare every file against its Git blob. | Passed · PB14 |
| AC15 | Identify the deployed runtime and free alternatives with constraints. | Reviewed · PB15 |
| AC16 | Confirm removal of exposed static records and verify the public asset allowlist. | Passed · PB16, E11 |
| AC17 | Measure private service startup, memory and request latency with synthetic inputs. | Passed locally and on Render Free with synthetic inputs · PB17, E12–E13 |
| AC18 | Compare all monthly fields over local HTTP against direct Stage 8 simulation. | Passed · PB18, E11 |

## Definition of done for future work

An increment needs a scoped backlog ID, a reproducible check, an evidence reference, an analyst decision and a privacy review. Record release status separately. For numerical changes, retain the input version and check the baseline, edited results and regression evidence before acceptance.
