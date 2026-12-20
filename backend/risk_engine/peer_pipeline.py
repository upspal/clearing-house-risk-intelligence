"""Module B pipeline: yearly clustering, tiers, display alignment, migration, watchlist, sectors."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from . import config
from .clustering import alignment, migration, sector_comparison, tiers, watchlist
from .clustering import features as ft
from .clustering import kmeans as km
from .data import snapshot
from .reference.sectors import SECTORS


@dataclass
class PeerResult:
    windows: list[km.WindowResult]
    stats: list[pd.DataFrame]
    tiers: list[pd.DataFrame]
    display_maps: list[dict]
    members: list[pd.DataFrame]        # per window: features + Cluster + tier + display_cluster + sector
    tier_migrations: list[dict]        # consecutive pairs
    cluster_migrations: list[dict]
    watchlists: list[dict]
    sector_comparison: list[dict]
    universe: list[str]
    variant: str


def run(variant: str = "accepted", k: int = config.K) -> PeerResult:
    panel = snapshot.kmeans_close_panel(variant)
    windows = [km.cluster_window(panel, w, k) for w in config.KMEANS_WINDOWS]
    stats = [km.cluster_stats(w) for w in windows]
    tier_tables = [tiers.tier_map(w.features) for w in windows]
    maps = alignment.align([w.features for w in windows])
    members = []
    for w, t, m in zip(windows, tier_tables, maps):
        f = w.features.copy()
        f["tier"] = f["Cluster"].map(t["tier"]).astype(int)
        f["display_cluster"] = f["Cluster"].map(m).astype(int)
        f["sector"] = [SECTORS.get(s) for s in f.index]
        members.append(f)

    tier_mig, clus_mig, wls = [], [], []
    for (wp, mp_), (wc, mc) in zip(zip(windows[:-1], members[:-1]), zip(windows[1:], members[1:])):
        pair = {"from": wp.name, "to": wc.name}
        tier_mig.append({**pair, "matrix": migration.transition_matrix(mp_["tier"], mc["tier"], k)})
        clus_mig.append({**pair, "matrix": migration.transition_matrix(mp_["display_cluster"],
                                                                     mc["display_cluster"], k)})
        wls.append({**pair, "items": watchlist.build(mp_, mc, k)})

    sector_cmp = []
    for w in windows:
        rets = ft.window_returns(ft.window_prices(panel, w.start, w.end))
        sector_cmp.append({"window": w.name, **sector_comparison.compare(w.features, SECTORS, rets)})
    return PeerResult(windows, stats, tier_tables, maps, members, tier_mig, clus_mig, wls, sector_cmp,
                      list(panel.columns), variant)
