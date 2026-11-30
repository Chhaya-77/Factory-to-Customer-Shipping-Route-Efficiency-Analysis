# Nassau Candy Distributor — Factory-to-Customer Shipping Route Efficiency

**Live dashboard:** https://chhaya-77.github.io/Factory-to-Customer-Shipping-Route-Efficiency-Analysis/
**Research paper:** https://chhaya-77.github.io/Factory-to-Customer-Shipping-Route-Efficiency-Analysis/Nassau%20Candy%20-%20Research%20Paper.pdf

A Streamlit dashboard that turns the supplied order and shipment file into
route-level operational intelligence: which factory-to-customer lanes are fast,
which are slow, where reliability breaks down, and what to change.

**Data:** 10,194 shipment lines / 8,549 orders, 2 Jan 2024 – 31 Dec 2025,
5 factories, 49 US states and 10 Canadian provinces.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

Python 3.10 or newer. Nothing else is needed — the dataset ships in `data/`.

## What is in the dashboard

**Route efficiency** — the eight fastest and eight slowest routes at the current
volume floor, a volume-against-lead-time scatter, and the route leaderboard with
shipments, average, median, standard deviation, late rate, efficiency score and
confidence.

**Geographic map** — a US state choropleth (lead time, late rate or volume), the
five factory locations, a bottleneck watchlist ranked by volume × lateness, and
a factory → region corridor matrix with the worst corridor outlined.

**Ship mode comparison** — per-mode cards, average lead time and slippage
against each mode's window, and the cost–time table (manufacturing cost and
gross profit per unit).

**Route drill-down** — any route, its KPIs, how it compares with its state, the
last 30 orders as an order-date → ship-date timeline, and the order records.

**Filters** — order date range, region, state, ship mode, factory, lead-time
threshold and minimum route volume. Every module and KPI recomputes together.

## The one thing to know about the data

The ship-date column is corrupted: recorded ship dates fall two to five years
after their orders, so raw durations are 904–1,642 days and nothing appears on
time. The corruption is a whole-year offset plus a constant 174-day shift. The
shift is read off the data (smallest remainder) and removed, which recovers
lead times of 0–11 days that rank the ship modes in exactly the order they are
sold (Same Day 0.38, First Class 2.55, Second Class 3.57, Standard Class 5.32
days). The repair, its validation and the one assumption behind lateness
(service windows of 1 / 3 / 4 / 7 days) are printed at the foot of the app under
"Data and method".

## Files

```
app.py                  Streamlit application
pipeline.py             cleaning, lead-time repair, aggregation, KPIs
data/nassau_candy.csv   source data
.streamlit/config.toml  theme
docs/                   index.html (the deployed dashboard) and the two PDFs
requirements.txt
```

## Headline findings

- Average lead time 4.29 days; 90.1% of shipments inside their mode's window.
- Mode moves lead time far more than geography: 0.38–5.32 days across modes
  against a 1.47-day spread across all 58 benchmarked routes and 0.14 days
  across regions.
- Second Class is slower than First Class on 53 of the 55 routes carrying both,
  and accounts for more than half of all late shipments.
- Lead time rose from 4.07 to 4.45 days between 2024 and 2025 and the late rate
  from 5.5% to 13.0%, with the mode mix almost unchanged.
