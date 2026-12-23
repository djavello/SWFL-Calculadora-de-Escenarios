# SWFL MarketLab v17 | English and Spanish

[Open the calculator](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/) · [Scenario guide and v16 examples](release-v16.md) · [Project history](../project-management/11_VERSION_HISTORY.md)

## Change the language

Choose **EN** or **ES** in the header. A fresh browser starts in Spanish. When browser storage is available, the calculator remembers the language on that device. Reloading the page may reset the scenario.

| Spanish | English | What to check |
| --- | --- | --- |
| Panorama | Overview | Check the starting month, controls and chart legend. |
| Interpretación | Interpretation | Read the market summary for the selected month. |
| 14 indicadores | 14 indicators | Review individual values and their comparison labels. |
| Relaciones | Relationships | Review availability messages. Saved Gemini analyses retain their original language. |

To check an edit, change inventory, open Interpretation and switch languages. The city, month, horizon, active tab and edited inventory should stay in place. Prices remain in US dollars.

## Reading the comparison

With controls untouched, an estimated month is compared with October 2026. After an edit, the calculator compares the selected month with its unedited baseline. The horizon controls the subsequent projection. Switching languages leaves both the comparison and the projection intact.

## Release verification

| Environment | Coverage | Observed result |
| --- | --- | --- |
| Local Chrome, synthetic inputs | Nine city fixtures with horizons of four, five and six months distributed across cases. Seven controls and all four tabs exercised. | ES to EN and back preserved selections, input values and result rows. Switching languages triggered no additional requests. |
| Local Chrome, interaction checks | Reload after choosing English, pending price edit, invalid sales entry and reset | Language preference persisted. The pending edit survived switching. Validation and reset worked. |
| Local Chrome, English layout | Widths of 320, 390, 768, 1024, 1200 and 1440 pixels | No horizontal page overflow at the tested widths. |
| Public Sites, Bonita Springs | Overview, October 2026 with a six-month horizon. Switched to English and back to Spanish. | All four navigation labels switched. Visible numbers and form values remained unchanged. |

The live check covered one scenario. The synthetic checks sampled the horizons across cities. Neither check establishes the quality of generated analysis. Free-tier Gemini validation remains pending. Language selection does not authorize external processing of real data.

## Release boundary

Sites reported a successful deployment at 2026-12-23 01:51 UTC (2026-12-22 20:51 EST in Southwest Florida). Sites source revision `54d7f5cae57887eac3ba9aa605588a845e0c6d28` identifies the application separately from the GitHub documentation commit.

The interface localizes controls, dates, indicator names, chart labels, summaries and error messages. The existing [production architecture](../diagrams/04-production-v16.svg), Python engine, v3 dataset and API contract remain unchanged. Language selection requires no translation service.
