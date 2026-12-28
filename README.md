# Quant Analytics Tool

A research platform for Indian equities. It screens, compares and backtests 220+ NSE stocks, and shows how a portfolio would have behaved.

[Open the live app](https://quant-analytics-tool.vercel.app/). It runs on a free server that sleeps when idle, so the first load can take up to a minute.

## What it does

**Market Monitor** gives a quick read of the market: major indices, how many stocks are rising, momentum, and whether conditions look risk-on or risk-off.

**Stock Inspector** covers one stock at a time, with its price chart, performance, beta, drawdown and fundamentals.

**Screeners** compare every stock on momentum, volatility, trend and strength against the NIFTY 50.

**Research Lab** backtests momentum, low-volatility and value strategies side by side. It reports returns, Sharpe ratio, drawdowns and turnover, and splits results into bull, bear and sideways markets. A heatmap shows how much a result depends on the settings you picked.

**Portfolio** takes your holdings and weights, then shows return, volatility, beta, drawdown, correlations and which stocks drive the risk.

There is also a separate study in [`plot/`](plot) that uses a hidden Markov model to label NIFTY 50 market regimes.

## How a backtest works

On each rebalance date, stocks are ranked using only prices available up to that day. The top N are held in equal weights until the next rebalance. Trades take effect the following day, so a signal never earns the return that created it.

## Limits

These matter when reading any result:

- The stock list is today's, so companies that were delisted or dropped are missing. This flatters past returns.
- Trading costs, taxes and slippage are not included.
- Prices and fundamentals come from Yahoo Finance and can have gaps. The value strategy only works from the date fundamentals were first saved.

This is a research project, not investment advice.

## Built with

Python, FastAPI, pandas and PostgreSQL on the backend. React, Vite, Tailwind, Plotly and Lightweight Charts on the frontend. Hosted on Render and Vercel.

## Run it locally

You need Python 3.12+, Node 20+ and a PostgreSQL database.

```bash
# Backend
cd backend
pip install -r requirements.txt
echo "DATABASE_URL=postgresql://user:password@localhost:5432/quantdb" > .env
python run_migration.py            # create the tables
python batch_ingest_universe.py    # download 5 years of prices
python ingest_fundamentals.py      # download fundamentals
uvicorn app:app --reload
```

```bash
# Frontend, in a second terminal
cd frontend
npm install
npm run dev
```

Then open http://localhost:5173. API docs are at http://localhost:8000/docs.

## Tests

The backtests are checked against made-up prices where the right answer is known. Install the backend first.

```bash
pip install pytest
pytest backend/tests
```

## Credits

A team project. I built most of it.
