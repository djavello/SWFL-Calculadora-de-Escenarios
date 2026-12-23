# SWFL MarketLab v20 | Statistics for the selected month

[Open the calculator](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site) · [Validation](../../VALIDATION.md) · [Backlog](../project-management/02_PRODUCT_BACKLOG.md)

Sites published version 20 on 23 December 2026 at 05:15 UTC at the existing public address. The Sites source revision is `e985c0288d6949a5b21cfc0a8673ad12335cf1b9`. This repository records the release evidence separately from the hosted source.

## Using the five tabs

| Tab | Question it answers |
| --- | --- |
| Overview | Where does the scenario start and how does it develop over four, five or six months? |
| Interpretation | What might the selected month's market conditions mean? |
| 14 indicators | Which individual measures change? |
| Relationships | How do cities compare under the selected adjustments? |
| Statistics | Given the values I set, what does the simulation return for the other measures this month? |

Choose **EN** or **ES**, a city and a starting month. The tabs share that month. Reset returns to October 2026. Reconstructed and estimated starting months are labeled separately.

With no adjustments, historical questions summarize observations in the available sample. A historical frequency describes how often something happened. It cannot establish a future probability.

After an edit, Statistics compares two versions of the selected month. The input summary shows direction and magnitude relative to the baseline. With up to three edits the headline names the conditions. With four to seven it refers to the full list directly above it. The result is a simulated association. It does not establish that changing one input causes the outcome.

Use **Highlights**, **Prices**, **Sales**, **Supply** or **Negotiation** to focus the questions. **More questions** expands additional results when available. The horizon controls later projections and does not move this comparison to the last projected month.

## Worked example

Both screenshots were captured locally in Chrome with the v20 dashboard, the existing Python synthetic fixture and English selected. The local harness substitutes Test0 for the public city list. These are demonstration values, unrelated to any city's actual sales. The captures show the edited state only.

### One input

Set October 2026 median sale price to $95,000. Sales remain at 53 at the displayed precision. A price change alone does not guarantee a change in the number of sales.

![One price adjustment and unchanged simulated sales](../screenshots/v20/single.png)

### Three inputs

Keep the price and set homes sold to 60 and new listings to 66. Sales are now an input. The highlighted question switches to available inventory. Both scenarios show 138 homes, while months of supply fall from 2.60 to 2.49. At the higher sales pace, the same stock covers less time. New listings count homes entering the market during the month. Inventory includes homes listed earlier that remain available.

![Three inputs, simulated inventory and months of supply](../screenshots/v20/combined.png)

## Verification and limits

| Scope | Evidence |
| --- | --- |
| Private v20 checks | 9 cities × 2 starting months × 10 input sets × 3 horizons × 2 languages = 1,080 render checks. The test checked the selected month, count of adjustments, missing text markers and consistency of starting values across horizons. |
| Public v20 browser | Cape Coral, January 2027. The price-only scenario and the same price with new listings edited matched the private sales results. Changing the second control updated the answer. |
| Public v20 browser | Cape Coral, October 2026. The three-input inventory result matched the private example. Switching to English preserved the values. |

Public checks covered these examples only. Automated checks did not grade every sentence or test every possible combination. The simulation engine and v3 source were unchanged. Statistics uses the existing simulation outputs without a Gemini request. No source workbook, production data extract or service credentials accompany these examples.
