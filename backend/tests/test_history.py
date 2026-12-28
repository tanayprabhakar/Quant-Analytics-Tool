"""The price history endpoint, with the database and Yahoo Finance replaced."""
import sys
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app


class NoNewPrices:
    def __init__(self, symbol):
        pass

    def history(self, **kwargs):
        return pd.DataFrame()


def test_days_without_a_price_are_left_out(monkeypatch):
    stored = pd.DataFrame(
        {
            "Date": pd.to_datetime(["2026-12-01", "2026-12-02", "2026-12-03"]),
            "Open": [1.0, None, 3.0],
            "High": [1.0, None, 3.0],
            "Low": [1.0, None, 3.0],
            "Close": [1.0, None, 3.0],
            "Volume": [100.0, None, None],
            "Dividends": 0.0,
        }
    )
    monkeypatch.setattr(app, "fetch_prices_from_db", lambda symbol: stored)
    monkeypatch.setattr(app.yf, "Ticker", NoNewPrices)
    monkeypatch.setattr(app, "API_KEY", "")

    response = TestClient(app.app, raise_server_exceptions=False).get("/india/history/RELIANCE.NS")

    assert response.status_code == 200
    assert [(p["Date"], p["Close"], p["Volume"]) for p in response.json()] == [
        ("2026-12-01", 1.0, 100),
        ("2026-12-03", 3.0, 0),
    ]
