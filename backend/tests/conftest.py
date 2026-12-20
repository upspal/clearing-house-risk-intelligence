import json
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
REF = BACKEND / "data" / "reference"


@pytest.fixture(scope="session")
def margin_results():
    from risk_engine import margin_pipeline
    return margin_pipeline.run_all()


@pytest.fixture(scope="session")
def peer_results():
    from risk_engine import peer_pipeline
    return peer_pipeline.run("accepted")


@pytest.fixture(scope="session")
def reproduction():
    return json.loads((REF / "reproduction_results.json").read_text())


@pytest.fixture(scope="session")
def dashboard(tmp_path_factory, margin_results):
    """Build the dashboard JSON into a temp dir (reusing the session's pipeline results)."""
    from risk_engine import build, margin_pipeline
    orig = margin_pipeline.run_all
    margin_pipeline.run_all = lambda rolling=None: margin_results
    try:
        out = tmp_path_factory.mktemp("build") / "risk_dashboard.json"
        build.build(out)
    finally:
        margin_pipeline.run_all = orig
    return out
