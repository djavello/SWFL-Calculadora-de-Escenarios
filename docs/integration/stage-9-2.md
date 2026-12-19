# Scenario Lab · Integration record

> Historical checkpoint. Deployment status and operating instructions are maintained in the [v16 release record](release-v16.md).

**2026-12-16 · Local work only · Phases 9.2.1 and 9.2.2**

## 9.2.1 · Recovery checkpoint

The [existing public site](https://swfl-calculadora-escenarios-dayron.cloudygate16.chatgpt.site/) is a static Cloudflare-backed Sites project. Version 13 points to source commit `79f00b53e3d34b84d6a4c5bdca122ccf5aa2fc04`. This is a separate history from the Python repository. The existing [visual reference](../diagrams/dashboard.jpg) records the desktop layout.

The private archive `backups/v13/SWFL-Calculator-Sites-v13-exact.zip` was restored to a temporary directory. All four files matched their Git blobs byte for byte. The local manifest records the site identity, archive digest and file digests. The archive SHA-256 is `d642c1b8fd347ca69ed10da4755c1c26f2019e2ef5723a1227c9b1d2029cf607`. This verifies source recovery only. It does not exercise a live rollback or capture platform secrets.

For recovery, verify the digest and manifest first, then extract in an isolated directory with no public server. Recheck the four files against the recorded commit. Retain the original unchanged. Do not deploy its entire static directory. An unused v13 asset contained estimates matching three v3 flow series. [Sites v14 removed it](local-service.md). See R08. Future publication must use an explicit asset allowlist, review of output rights and a separate authorization.

## 9.2.2 · Indicator contract

[Offline mapping](../../integration/indicator_contract.py) · [Read-only check](../../integration/verify_contract.py) · [Python source](../../swfl_simulador_etapa6.py)

Keep the two existing groups of seven. Position is one-based here. The code uses the zero-based DISPLAY index. Read each value by its original Python label. Never pair arrays by position. The table specifies display precision for the future interface. Values passed through the contract retain full precision.

| UI slot | Key | Python index | Target meaning | Unit · decimals | Role |
| ---: | --- | ---: | --- | --- | --- |
| 1 | price | 0 | Median sale price | USD · 0 | Input |
| 2 | sales | 1 | Homes sold | homes · 0 | Input |
| 3 | listings | 2 | New listings | homes · 0 | Input |
| 4 | inventory | 3 | Inventory | homes · 0 | Input |
| 5 | pending | 4 | Pending sales | homes · 0 | Input |
| 6 | days | 5 | Median days on market | days · 1 | Input |
| 7 | asking | 8 | Median new listing price | USD · 0 | Input |
| 8 | supply | 6 | Months of supply | months · 2 | Derived |
| 9 | sqft | 7 | Median sale price per square foot | USD/ft² · 2 | Conditional |
| 10 | ratio | 9 | Average sale-to-list ratio | % · 2 | Conditional |
| 11 | above | 12 | Share sold above list | % · 2 | Conditional |
| 12 | below | 10 | Share sold below list | % · 2 | Conditional |
| 13 | inventoryOver60 | 11 | Inventory over 60 days | % · 2 | Conditional |
| 14 | originalListRatio | 13 | Average sale-to-original-list ratio | % · 2 | Conditional |

Slot 13 replaces days to pending. Slot 14 replaces the pending-to-sold ratio. Neither old field is converted. The approved Python outputs replace their meanings and units. Use median wording on price cards and chart labels. Percentage levels already use 0–100 units for shares. Ratios may exceed 100. Distinguish relative change (%) from percentage-point differences. Round only for presentation. Retain compact monetary labels where space requires and show full values in detail.

- Submit only explicitly edited values, with positive whole counts. Reset sends an empty edit set. Untouched fields must remain free to respond. Keep price, sales, inventory and supply as the four cards.
- Select one of nine cities. The all-cities option has no audited aggregation rule. No weekly or arbitrary-date projection is supported by this contract.
- November 2026 is month one. Four, five and six months end in February, March and April 2027. Label the horizon as inclusive. Compare each monthly pair for the same city and date. The first point carries the requested edit. If the cards show the endpoint, identify its month and keep initial input values distinct.
- Use the same keys for the comparison bars, trend selector, analysis, indicator details and relationships. The existing illustrative script is not the source of future model values.

### Local checks

With the private archive and v3 workbook in their original paths and the Stage 8 dependencies available, run `python -B -m integration.verify_contract` from the repository root with assertions enabled. The check extracts the actual v13 row labels and control order and verifies the Python keys and horizons. Nine cities × three horizons × nine cases (baseline, seven single edits and one combined edit) yielded 243 paths, 1,215 monthly rows and 34,020 unchanged numeric values across both series. Four invalid input cases were rejected. No records were exported.

These tests check the adapter, not browser parity. PB04 and PB05 remain open. The full Stage 8 regression suite and visual acceptance belong to later phases.

## Hosting assessment · No provisioning

| Option | Technical finding | Decision |
| --- | --- | --- |
| Existing Sites project | The v13 manifest serves static files from dist. There is no Python process. Sites supports a JavaScript Worker entry point and outbound HTTPS. | Keep the site and slug. A same-origin route to a separate authenticated Python service could preserve the URL. No live migration was tested. |
| Local Python | The approved Python installation ran the original simulator, NumPy and openpyxl with the private workbook. | Preferred first test environment. No additional hosting bill or public endpoint. |
| Render Free | [Python version selection](https://render.com/docs/python-version) supports pinning the tested interpreter. [Free service limits](https://render.com/docs/free) include 750 hours per workspace per month, sleep after 15 idle minutes and ephemeral storage. | Candidate for a synthetic-data pilot. Measure cold start and memory. No private workbook in the image or public repository. |
| Koyeb Free | [One free web instance](https://www.koyeb.com/docs/reference/instances) offers 512 MB RAM and 0.1 vCPU, sleeping after one idle hour. [Card verification](https://www.koyeb.com/docs/faqs/pricing) applies. | Secondary test option only. No account or payment details supplied. |
| Standalone Cloudflare Python Workers | [Python packages](https://developers.cloudflare.com/workers/languages/python/packages/) run under Pyodide with package constraints. [Workers Free limits](https://developers.cloudflare.com/workers/platform/limits/) include 128 MB and 10 ms request CPU. | Separate platform capability. Compatibility with the existing Sites deployment, the original wheel versions and calibration cost remains unverified. |

Before any remote trial, check allowed use of the inputs and outputs, host privacy, service authentication, quotas and paid overage behavior. For an approved pilot, start with synthetic fixtures, deny direct anonymous access to the calculation service and measure startup and warm request performance. Never fall back to illustrative results on failure. No service was registered, purchased or deployed.
