"""Backtests on made-up prices, where the right answer is known."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import backtest_logic
import research_analytics

DATES = pd.bdate_range("2020-01-01", "2022-12-30")


def price_panel(daily_returns):
    returns = pd.DataFrame(daily_returns, index=DATES)
    return 100 * (1 + returns).cumprod()


@pytest.fixture
def run(monkeypatch):
    """Run both backtests on `prices`, holding one stock. Returns their final growth."""

    def _run(prices, factor="momentum"):
        monkeypatch.setattr(backtest_logic, "fetch_price_panel", lambda *a, **k: prices)
        monkeypatch.setattr(
            research_analytics.BacktestEngine,
            "fetch_data",
            lambda *a: (prices, pd.DataFrame()),
        )
        momentum = backtest_logic.run_backtest_momentum(None, 20, 1, "2021-01-01")
        research = research_analytics.do_backtest(
            None,
            {"factor": factor, "lookback_days": 20, "top_n": 1, "start": "2021-01-01", "end": "2022-12-30"},
        )
        assert "error" not in research
        return momentum["equity_curve"][-1]["value"], research["equity_curve"][-1]["portfolio"]

    return _run


def test_position_is_held_between_rebalances(run):
    prices = price_panel({"A": 0.001, "B": 0.0005, "C": 0.0})
    held = prices["A"].loc["2021-01-01":]
    expected = held.iloc[-1] / held.iloc[0]

    # Trades start the day after the first signal, so one day may be missed
    for growth in run(prices):
        assert growth == pytest.approx(expected, rel=0.003)


def test_never_invests_more_than_it_has(run):
    # All five stocks rise, and take turns to lead at 0.2% a day. One position can't earn
    # more than that, but keeping the old ones as well would.
    leader = (np.arange(len(DATES)) // 65) % 5
    prices = price_panel({s: np.where(leader == i, 0.002, 0.001) for i, s in enumerate("ABCDE")})
    limit = 1.002 ** len(prices.loc["2021-01-01":])

    for growth in run(prices):
        assert 1.0 < growth <= limit


def test_old_picks_are_sold(run):
    # A leads until day 400, then B. What A does after it was sold can't matter.
    day = np.arange(len(DATES))
    a = np.where(day < 400, 0.002, 0.0)
    b = np.where(day < 400, 0.0, 0.002)
    crash = a.copy()
    crash[600] = -0.5

    assert run(price_panel({"A": crash, "B": b})) == pytest.approx(run(price_panel({"A": a, "B": b})))


def test_indices_are_not_bought(run):
    prices = price_panel({"A": 0.0005, "B": 0.0, "^NSEI": 0.01})
    held = prices["A"].loc["2021-01-01":]

    for growth in run(prices):
        assert growth == pytest.approx(held.iloc[-1] / held.iloc[0], rel=0.003)


def test_value_says_when_there_are_no_fundamentals(monkeypatch):
    prices = price_panel({"A": 0.001, "B": 0.0005})
    fundamentals = pd.DataFrame(
        {"symbol": ["A"], "as_of_date": pd.to_datetime(["2026-03-13"]), "pe_ratio": [12.0], "market_cap": [1.0]}
    )
    monkeypatch.setattr(research_analytics.BacktestEngine, "fetch_data", lambda *a: (prices, fundamentals))
    params = {"factor": "value", "top_n": 1, "start": "2021-01-01", "end": "2022-12-30"}

    assert "13-03-2026" in research_analytics.do_backtest(None, params)["error"]

    fundamentals["as_of_date"] = pd.Timestamp("2021-06-01")
    assert "error" not in research_analytics.do_backtest(None, params)
