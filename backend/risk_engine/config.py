"""Model settings. Values reproduce the original research configuration unless marked NEW."""
from __future__ import annotations

# --- GARCH / VaR (GARCH_Volatility_VaR.ipynb, cell 2) -----------------------
WINDOW = 500            # rolling estimation window, trading days
REFIT_EVERY = 1         # parameters refitted daily
DIST = "t"              # Student-t innovations
EWMA_LAMBDA = 0.94      # RiskMetrics decay
HIST_WINDOW = 21        # historical-volatility window, trading days
VAR_LEVELS = (0.99, 0.95)
TRADING_DAYS = 252
JUMP_THRESHOLD = 20.0   # |daily log return| in % flagged for corporate-action review
TEST_SIGNIFICANCE = 0.05  # pass if p-value > 0.05 (Kupiec, Christoffersen)

# --- NEW in this project (not part of the original research) ----------------
HS_WINDOW = 500          # historical-simulation VaR look-back, same length as the GARCH window
MPOR_DAYS = 2            # illustrative margin period of risk used to scale 1-day VaR
SHARP_INCREASE_5D = 0.25  # flag a 5-day relative margin-proxy increase above 25%

# --- K-means (KMeans.py) ----------------------------------------------------
K = 4
KMEANS_RANDOM_STATE = 42
KMEANS_N_INIT = 10
KMEANS_WINDOWS = tuple(
    {"name": str(y), "start": f"{y-1}-01-01", "end": f"{y}-01-01"} for y in range(2020, 2025)
)
