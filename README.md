# Clearing-House Risk Intelligence

> **Status: reproduction phase.** 5 of 6 published research results reproduce.
> The K-means Sharpe figure is awaiting an owner decision, so refactoring is paused.
> See [docs/reproduction_report.md](docs/reproduction_report.md).

A CCP-inspired risk-monitoring prototype built on two earlier research projects:

* [upspal/GARCH-Volatility-Estimation](https://github.com/upspal/GARCH-Volatility-Estimation): GARCH(1,1)-t volatility and VaR backtesting
* [upspal/K-Means-on-Stocks](https://github.com/upspal/K-Means-on-Stocks): yearly K-means peer clustering of NIFTY 50 stocks

The original repositories are referenced and executed from pinned clones. They are not copied.

## Reproduce the original research

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r backend/requirements.txt
./backend/scripts/fetch_sources.sh          # pinned, read-only clones in ../_sources
python backend/tests/reproduce.py           # ~40 s
```

*This project is an illustrative research prototype using historical equity data. It is not a production clearing-house margin methodology, regulatory model or investment recommendation.*
