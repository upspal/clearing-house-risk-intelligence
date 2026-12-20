# Clearing-House Risk Intelligence

A static risk-monitoring dashboard and a one-page committee note, both modelled on clearing-house (CCP) practice. They are built from two earlier research projects:

- **Margin Risk Monitor:**
  - GARCH(1,1)-t, EWMA and historical VaR models, compared and backtested with the Kupiec and Christoffersen tests
  - an illustrative VaR-derived margin proxy, with procyclicality diagnostics
  - stress-window replay
- **Peer Risk Map:**
  - yearly K-means clusters of NIFTY 50 stocks, mapped to explicit risk tiers
  - tier migration, a rule-based watchlist, and a comparison of sectors with clusters
- **Risk Committee Note:** a one-page PDF whose observations are generated from fixed rules.

> This project is an illustrative research prototype using historical equity data. It is not a production clearing-house margin methodology, regulatory model or investment recommendation.

**Live dashboard:** <https://upspal.github.io/clearing-house-risk-intelligence/>. It goes live once GitHub Pages is enabled; see [Deploy](#deploy).
**Committee note:** [`docs/risk_committee_note.pdf`](docs/risk_committee_note.pdf)

## Problem statement

Clearing houses set margins from volatility and VaR models. They have to show that those models:

- cover losses at the stated confidence level
- do not cluster their breaches
- do not drive margins up sharply in stress (procyclicality)

They also watch for members' exposures that move into riskier peer groups. The two source projects contain the core analytics, a GARCH-t VaR backtest and a K-means peer clustering, as notebooks and scripts. This project:

1. reproduces their published results from the original code
2. refactors the analytics into a tested package
3. extends them with the margin, procyclicality, stress, tier and watchlist views a risk function would use
4. publishes everything as one versioned JSON file, a static dashboard and a one-page note

## Intended users

- Risk analysts and model-validation staff who review VaR backtests and margin behaviour.
- Risk committee members who need a one-page summary with traceable numbers.
- Students and reviewers of the original research who want to see it reproduced and extended.

## Source research

| Repository | Pinned commit | Used for | Licence |
|---|---|---|---|
| [upspal/GARCH-Volatility-Estimation](https://github.com/upspal/GARCH-Volatility-Estimation) | `2b93786` | GARCH-t, EWMA and 21-day volatility, Kupiec and Christoffersen backtests, QLIKE | none stated |
| [upspal/K-Means-on-Stocks](https://github.com/upspal/K-Means-on-Stocks) | `8d5d79c` | Yearly K-means peer clustering of 50 NSE stocks | none stated |

Neither repository has a licence, so **no code is copied**. The originals are cloned read-only at pinned commits outside this repository by [`backend/scripts/fetch_sources.sh`](backend/scripts/fetch_sources.sh) and run unchanged as reproduction oracles. Everything in `backend/risk_engine` is an independent implementation, tested against their outputs. [`docs/source_inventory.md`](docs/source_inventory.md) records what each original contains, including defects found.

## Reproduction of published results

These values come from `python backend/tests/reproduce.py`, which runs the **original** code on the frozen data snapshot. The full report is [`docs/reproduction_report.md`](docs/reproduction_report.md).

| Published result | Published | Reproduced | Difference | Status |
|---|---|---|---|---|
| GARCH(1,1)-t 99% VaR average breach rate | 1.28% | 1.2768% | −0.0032 pp | PASS |
| EWMA 99% VaR average breach rate | 1.97% | 1.9663% | −0.0037 pp | PASS |
| GARCH-t: Kupiec and Christoffersen both pass | 4 / 4 | 4 / 4 | 0 | PASS |
| EWMA: Kupiec and Christoffersen both pass | 1 / 4 | 1 / 4 | 0 | PASS |
| QLIKE loss reduction vs 21-day historical vol | 4.9% | 4.915% | +0.015 pp | PASS |
| K-means k = 4, window 2024: highest cluster-average Sharpe | 3.07 | 3.0628 | −0.0072 | ACCEPTED (owner decision A) |

**About the K-means row.** The pinned code on raw closes gives **2.8427**, with 49 stocks because Yahoo no longer serves `TATAMOTORS.NS`. The closest configuration found gives **3.0628**: dividend-adjusted closes, with Tata Motors restored from `TMPV.NS`. The project owner accepted that configuration as the reference (decision A, 2026-12-20). The report includes a sensitivity grid. No published number is hard-coded in any analytical function.

On the same data, the refactored `risk_engine` matches the original outputs to about 1e-10 for the volatility forecasts. It produces identical backtest statistics and identical cluster assignments in all five K-means windows. These checks are in `backend/tests/test_equivalence.py`.

## Architecture

```mermaid
flowchart LR
  subgraph Sources["Original research (unmodified, pinned commits)"]
    G[GARCH-Volatility-Estimation]
    K[K-Means-on-Stocks]
  end
  Y[(Yahoo Finance snapshot)] --> D[backend/data]
  G -. executed by .-> R[tests/reproduce.py]
  K -. executed by .-> R
  D --> R --> REF[reference outputs]
  D --> E[risk_engine]
  REF -. equivalence tests .- E
  E --> B[risk_engine.build<br/>Pydantic schema 1.0.0]
  B --> J[(risk_dashboard.json)]
  J --> N[Risk Committee Note PDF]
  J --> F[Vite + React + ECharts]
  F --> P[GitHub Pages]
```

Models run once, offline, in Python. The dashboard is a static site that only reads `risk_dashboard.json`; it has no server and recomputes no model. Missing values are carried as `null` end to end and shown as "–" or an empty state, never as zero. See [`docs/architecture.md`](docs/architecture.md) and [`docs/data_dictionary.md`](docs/data_dictionary.md).

| Layer | Technology |
|---|---|
| Analytics | Python 3.13, arch 8.0.0, numpy, pandas, scipy, scikit-learn 1.5.2 |
| Contract | Pydantic v2, versioned schema (`1.0.0`), strict |
| Report | reportlab (one A4 page, overflow fails the build), matplotlib |
| Dashboard | Vite, React 19, TypeScript, Tailwind CSS v4, ECharts (SVG renderer), Inter |
| Tests and CI | pytest, Vitest and Testing Library, GitHub Actions, GitHub Pages |

## Methodology (summary)

Details and formulas are in [`docs/methodology.md`](docs/methodology.md).

**Volatility and VaR.** Four stocks are modelled: TCS, Infosys, Asian Paints and Bajaj Finance.

- GARCH(1,1) with Student-t errors is refitted daily on a rolling 500-day window.
- It is compared with EWMA (λ = 0.94), 21-day historical volatility and 500-day historical simulation.
- The out-of-sample period is 979 days, 2021-01-12 to 2024-12-30.
- One-day VaR is computed at 99% and 95%. A breach is a return below −VaR.

**Backtests.**

- Kupiec proportion-of-failures and Christoffersen independence, at 5% significance. A model passes when both pass, as in the original.
- Conditional coverage is shown for reference.
- Forecast accuracy uses QLIKE and MSE, with Diebold-Mariano tests.

**Margin proxy (illustrative).** The proxy is 99% VaR × √2, for an assumed two-day margin period of risk. It is **not** CCP initial margin. Procyclicality is measured by:

- peak-to-trough ratio
- largest 1-, 5- and 20-day increases
- days with a 5-day rise above 25%
- correlation of margin changes with prior returns

**Stress windows.**

- **COVID-19 (Feb–Jun 2020).** This window predates the out-of-sample period, so its out-of-sample VaR is shown as unavailable rather than filled in.
- **Adani / Hindenburg (Jan–Feb 2023).** Adani stocks are drawn from the peer universe.

**Peer clustering.** For each yearly window, five features are computed:

- annualised return
- volatility
- Sharpe ratio
- maximum drawdown
- MA50/MA200 ratio

The features are min-max scaled to [1, 10], then clustered with K-means (k = 4, `random_state=42`). The window named "2024" contains 2023 data, as in the original code.

The following are new to this project:

- **Risk tiers:** clusters are ranked within each window by standardised average volatility and drawdown depth.
- **Display alignment:** the Hungarian algorithm keeps colours stable across years; it is for display only.
- **Migration matrices.**
- **A four-rule watchlist.**
- **A sector comparison**, using a transcribed NSE sector table that is not part of the original research.

**Committee observations.** Four fixed rules (coverage, procyclicality, peer migration, breach clustering) choose at most three observations. Their text is filled from templates with computed values.

## Screenshots

| Overview | Margin Risk Monitor |
|---|---|
| ![Overview](docs/screenshots/overview.png) | ![Margin Risk Monitor](docs/screenshots/margin.png) |
| **Peer Risk Map** | **Peer Risk Map (dark mode)** |
| ![Peer Risk Map](docs/screenshots/peer.png) | ![Peer Risk Map, dark](docs/screenshots/peer-dark.png) |
| **Methodology** | **Risk Committee Note** |
| ![Methodology](docs/screenshots/methodology.png) | ![Risk Committee Note](docs/screenshots/risk-committee-note.png) |

## Example committee note

The current note ([PDF](docs/risk_committee_note.pdf)) makes three observations, all generated from the data:

1. **Coverage.** EWMA-normal 99% VaR was rejected by the Kupiec test for 3 of 4 instruments. Its average breach rate was 1.97% against 1.00% expected. GARCH-t passed both tests for 4 of 4 (1.28%).
2. **Procyclicality.** The GARCH-t margin proxy for Asian Paints rose 239% over five trading days (to 2021-05-17). Peak-to-trough ratios ran from 2.7× to 5.8× for GARCH-t, against 1.5× to 3.0× for 500-day historical simulation.
3. **Peer migration.** In the 2024 window (2023 data), ADANIENT.NS moved from Tier 2 to Tier 4. Its volatility rose from 37% to 76% and its maximum drawdown was −69%. Eleven stocks met at least one watchlist rule.

## Install

Requirements: git, plus Python 3.13 and Node.js 22, the versions tested locally and in CI.

```bash
git clone https://github.com/upspal/clearing-house-risk-intelligence.git
```

```bash
cd clearing-house-risk-intelligence && python -m venv ../.venv && . ../.venv/bin/activate
```

```bash
pip install -r backend/requirements.txt
```

```bash
cd frontend && npm ci && cd ..
```

## Reproduce the original research

```bash
bash backend/scripts/fetch_sources.sh
```

```bash
python backend/tests/reproduce.py
```

The first command clones the originals, read-only, into `../_sources`; set `CHRI_SOURCES_DIR` to change the location. The second runs in about 40 s and exits non-zero if any result fails. The frozen Yahoo snapshot is in `backend/data/`. To download a fresh one, run `python backend/scripts/fetch_data.py`; vendor revisions can then change results slightly.

## Build the data, the note and the dashboard

```bash
cd backend && python -m risk_engine.build && python -m risk_engine.reporting.generate_note && cd ..
```

```bash
cd frontend && npm run build
```

The backend command writes `frontend/public/data/risk_dashboard.json`, `docs/risk_committee_note.pdf` and a copy of the note in `frontend/public/`. The frontend build writes `frontend/dist`; preview it with `npm run preview`.

## Test

```bash
cd backend && python -m pytest -q
```

```bash
cd frontend && npm run typecheck && npm test
```

**Backend (42 tests).** They cover:

- the reproduction run, including the original code at the pinned commits
- equivalence of the refactored package with the original outputs
- no look-ahead in every forecast
- unit tests of the tests and metrics
- JSON schema validation, null handling and traceability
- the committee rules
- the one-page PDF

**Frontend (24 tests).** They cover:

- JSON loading and schema-version guard
- error and empty states
- instrument, date-range and VaR-level filtering
- chart option builders and SVG rendering
- page navigation

## Deploy

`.github/workflows/pages.yml` builds `frontend/` and deploys `frontend/dist` to GitHub Pages on every push to `main`. One-time setup: in the repository's **Settings → Pages → Build and deployment → Source**, choose **GitHub Actions**. Then re-run the workflow. `.github/workflows/ci.yml` runs the backend and frontend test suites.

To host the dashboard under another path, set `VITE_BASE` at build time, for example `VITE_BASE=/ npm run build`.

## Limitations

- **The margin proxy is illustrative.** It has no liquidity, concentration or stress add-ons, no portfolio offsets and no anti-procyclicality tools. It is not a CCP initial-margin model and makes no regulatory claim.
- **Coverage is narrow.** Module A covers four large-cap stocks over 2021–2024, and results may not generalise.
- **COVID-19 window.** It predates the out-of-sample period, so out-of-sample VaR, breaches and margin are unavailable there.
- **Christoffersen test.** The pass rule uses the independence test with 1 degree of freedom, as in the original research. Conditional coverage is reported separately.
- **EWMA warm-up.** EWMA values before the out-of-sample start are seeded from the first 500 returns, so they contain look-ahead. They are shown for context only and never backtested.
- **K-means reference data.** The reference uses dividend-adjusted prices and a substitute ticker for Tata Motors (owner decision A). The published 3.07 reproduces as 3.0628.
- **K-means windows are independent.** Cluster ids are arbitrary, tiers are relative within a window, and display alignment is cosmetic.
- **Sector labels.** They are a manually transcribed reference table, not part of the original research.
- **Price data.** It comes from a single Yahoo Finance snapshot, dated in `backend/data/provenance.json`, and may contain vendor errors.

## Attribution

The volatility and VaR backtesting methodology and the K-means peer-clustering methodology come from the two upspal research repositories listed above. This project reproduces them from their original code and extends them. It does not claim them as new work. The new parts are:

- the historical-simulation benchmark and the conditional-coverage test
- Diebold-Mariano tests
- the margin proxy and procyclicality diagnostics
- stress windows
- risk tiers, alignment, migration, the watchlist and the sector comparison
- the committee rules, the JSON contract, the PDF and the dashboard

Market data is from Yahoo Finance via yfinance and subject to Yahoo's terms. The code in this repository is MIT-licensed (see [LICENSE](LICENSE)); the licence does not extend to the original repositories or the data.

> This project is an illustrative research prototype using historical equity data. It is not a production clearing-house margin methodology, regulatory model or investment recommendation.
