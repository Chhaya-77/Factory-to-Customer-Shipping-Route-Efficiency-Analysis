# Factory-to-Customer Shipping Route Efficiency
## Nassau Candy Distributor — analysis report

**Scope.** This report covers the full analytical programme set out in the
project brief: data cleaning and validation, feature engineering, route
definition and aggregation, efficiency benchmarking, geographic bottleneck
analysis, ship-mode performance, the five KPIs, and the Streamlit application
that carries all of it. It works from the supplied order file of 10,194 shipment
lines covering 8,549 orders between 2 January 2024 and 31 December 2025,
dispatched from five factories to customers in 49 US states and 10 Canadian
provinces.

**Deliverables in this project:** this report; the Streamlit dashboard
(`app.py`, with a desktop build in `dashboard.html` / `desktop_app.py`); and the
executive summary for public-sector stakeholders.

---

## 1. Data cleaning and validation

### 1.1 Date formats

Order and ship dates are stored as `dd-mm-yyyy` text. All 10,194 rows parse
cleanly under that format: 0 unparsed dates, 0 date fields in any other layout.
Dates were converted to a single calendar type before any duration was
calculated.

### 1.2 Invalid and negative lead times

At face value the file contains none that are negative and all that are
implausible: recorded ship dates run from June 2026 to June 2030 against order
dates in 2024–2025, so raw durations are 904 to 1,642 days.

The defect is systematic, not random, and is described in section 1.2.1. After
the repair, lead times fall between 0 and 11 days, with no negative values and
none beyond a 21-day plausibility ceiling. Nothing was discarded to achieve
that: the same 10,194 rows are carried through.

#### 1.2.1 The ship-date defect and its repair

For every row, the remainder of (ship − order) modulo 365 falls between 174 and
185 days. The variation inside that band is the only part that changes, which
means each ship date is the true ship date plus a whole number of years plus a
constant calendar shift.

The shift is read off the data rather than assumed: the smallest remainder is
174 days, and it belongs to a Same Day shipment, which cannot ship in the past.
Subtracting it leaves lead times of 0 to 11 days. Recovered ship dates (order
date plus recovered lead time) are then rebuilt so that every timeline in the
report and the application sits on one 2024–2025 calendar.

The repair is validated against something the data can be checked against — the
order of service the modes are sold on:

| Ship mode | Recovered lead time | Range | Share of volume |
| --- | --- | --- | --- |
| Same Day | 0.38 days mean | 0–2 days | 5.4% |
| First Class | 2.55 days mean | 1–5 days | 15.2% |
| Second Class | 3.57 days mean | 2–6 days | 19.4% |
| Standard Class | 5.32 days mean | 3–11 days | 60.0% |

The recovered values rank the modes in exactly the order of the service they
sell. The raw column cannot do that, which is the evidence that the repair
restores signal rather than inventing it.

### 1.3 Missing shipment records

No row is missing an order date, ship date, state, ship mode, sales value or
unit count: 0 missing cells across the fields the analysis uses. No duplicate
row identifiers exist. Had records been missing, the rule applied would have
been exclusion with a stated count rather than imputation, because an unknown
ship date cannot be reconstructed; in this file the rule was never triggered.

### 1.4 Standardising geographic fields

Three inconsistencies were handled. State and province names were trimmed of
whitespace and matched to a single reference list covering 49 US states plus the
District of Columbia and 10 Canadian provinces; all 49 US states matched map
geometry, and none failed to match. The file mixes two countries, so a country
flag separates them (200 Canadian shipments, 2.0% of volume). Region labels
(Atlantic, Gulf, Interior, Pacific) were used as supplied and cross-checked
against the state list — each state belongs to exactly one region.

Product names carried inconsistent hyphen spacing ("Wonka Bar
-Scrumdiddlyumptious"). They were normalised before the product-to-factory
lookup so that no line is silently dropped from the factory mapping: 15 of 15
products map to a factory.

### 1.5 Validation summary

| Check | Result |
| --- | --- |
| Rows read / retained | 10,194 / 10,194 |
| Dates parsed as dd-mm-yyyy | 10,194 of 10,194 |
| Negative or implausible lead times after repair | 0 |
| Missing values in the fields used | 0 |
| Duplicate row identifiers | 0 |
| Products mapped to a factory | 15 of 15 |
| US states matched to map geometry | 49 of 49 |
| Mode ordering test after repair | Passed |

### 1.6 The one assumption

The file records when an order shipped, not when it promised to. Lateness is
therefore measured against an assumed service window per mode: 1 day for Same
Day, 3 for First Class, 4 for Second Class and 7 for Standard. These are analyst
assumptions, not data. They set the level of every late percentage in this
report; they do not change which mode is worst, because the underlying lead
times are ordered the same way.

---

## 2. Feature engineering

**Shipping lead time.** Calculated per shipment as ship date minus order date
after the repair in section 1.2.1. Distribution: mean 4.29 days, median 4, 90th
percentile 7, range 0–11.

**Route by state.** Each shipment inherits its origin factory from the product
it contains, using the supplied product/factory correlation, and its destination
state from the customer record. The route key is `factory → customer state`.
196 such routes exist.

**Route by region.** The same construction with the customer's region instead of
state, giving 20 `factory → customer region` corridors used for the regional
view.

**Ship mode grouping.** Every shipment carries one of four modes — Same Day,
First Class, Second Class, Standard Class — and all mode-level statistics are
grouped on that field.

Two supporting fields were derived for analysis: an efficiency score (section
4) and a delay flag (section 8).

---

## 3. Exploratory analysis

**Volume and concentration.** The file holds 10,194 order lines across 8,549
orders, 38,654 units and $141,784 of sales, at a gross margin of 65.9%. Volume is
concentrated: two plants supply 96% of it (Lot's O' Nuts 5,692 shipments,
Wicked Choccy's 4,152) while Secret Factory, The Other Factory and Sugar Shack
account for 217, 100 and 33 between them. Any network-level average is therefore
dominated by those two plants, and factory comparisons outside them are
descriptive only.

**Mode mix.** Standard Class carries 60.0% of volume, Second Class 19.4%, First
Class 15.2% and Same Day 5.4%. The mix is stable across the two years, moving by
less than three points.

**Seasonality.** Monthly volume runs near 300 lines through early 2024 and peaks
at 830–848 in September, November and December 2025, consistent with a
confectionery calendar. Lead time does not rise with those peaks; the seasonal
effect is on volume, not service.

**Trend.** Average lead time rose from 4.07 days in 2024 to 4.45 days in 2025
(+9%), and the share of late shipments from 5.5% to 13.0% (more than double).
Because the mode mix barely moved, the deterioration is not a change in how
orders were shipped: performance inside the existing mix got worse.

**Distribution shape.** Lead time is concentrated between 3 and 6 days: median
4, 90th percentile 7, range 0–11. The distribution is not bimodal by geography
or by plant, which is the first sign that neither explains the spread.

## 4. Route definition and aggregation

A route is one factory shipping to one customer state, for example
`Wicked Choccy's → Ohio`. For every route the analysis aggregates:

| Measure | Definition |
| --- | --- |
| Total shipments | Count of order lines on the route |
| Average lead time | Mean of shipment lead times, in days |
| Lead-time variability | Standard deviation and 90th percentile of lead time |
| Delay frequency | Share of shipments beyond the mode's service window |
| Volume and value | Shipments, units, sales, gross profit |

Of the 196 routes, 58 carry at least 30 shipments and are used for benchmarking;
routes below that volume are reported but not ranked, because a handful of
orders can move an average by more than a day. Each route also carries a
confidence label derived from its volume: high at 100+ shipments, medium at
30–99, low below 30.

Volume is heavily concentrated. Two factories supply 96% of it — Lot's O' Nuts
5,692 shipments and Wicked Choccy's 4,152 — against 217 for Secret Factory, 100
for The Other Factory and 33 for Sugar Shack. Statements about "the network" are
in practice statements about those two plants.

---

## 5. Efficiency benchmarking

### 4.1 Ranking

Across the 58 benchmarked routes, average lead time spans 1.47 days: from 3.57
days to 5.04 days. The efficiency score normalises this to 0–100 inside the
current filter, where 100 is the fastest route on screen.

**Ten most efficient routes**

| Route | Shipments | Avg days | SD | % late |
| --- | --- | --- | --- | --- |
| Lot's O' Nuts → Rhode Island | 30 | 3.57 | 1.75 | 16.7 |
| Wicked Choccy's → Ohio | 189 | 3.80 | 1.96 | 9.5 |
| Lot's O' Nuts → Ohio | 262 | 3.82 | 1.98 | 9.2 |
| Wicked Choccy's → Connecticut | 31 | 3.87 | 2.34 | 6.5 |
| Wicked Choccy's → Ontario | 30 | 3.90 | 0.98 | 0.0 |
| Lot's O' Nuts → Massachusetts | 76 | 3.91 | 1.61 | 6.6 |
| Wicked Choccy's → Colorado | 70 | 3.91 | 1.42 | 8.6 |
| Secret Factory → California | 31 | 3.97 | 1.66 | 9.7 |
| Lot's O' Nuts → Connecticut | 47 | 4.00 | 2.09 | 12.8 |
| Lot's O' Nuts → Virginia | 109 | 4.02 | 1.71 | 4.6 |

**Ten least efficient routes**

| Route | Shipments | Avg days | SD | % late |
| --- | --- | --- | --- | --- |
| Wicked Choccy's → Indiana | 54 | 5.04 | 1.61 | 9.3 |
| Lot's O' Nuts → Minnesota | 43 | 5.00 | 1.40 | 14.0 |
| Wicked Choccy's → Minnesota | 45 | 4.91 | 1.94 | 31.1 |
| Wicked Choccy's → Tennessee | 67 | 4.91 | 1.37 | 4.5 |
| Lot's O' Nuts → New Jersey | 65 | 4.89 | 1.67 | 6.2 |
| Lot's O' Nuts → Oklahoma | 41 | 4.78 | 1.91 | 9.8 |
| Lot's O' Nuts → Tennessee | 109 | 4.76 | 1.56 | 11.0 |
| Lot's O' Nuts → Alabama | 34 | 4.74 | 1.52 | 11.8 |
| Wicked Choccy's → Oregon | 43 | 4.72 | 1.81 | 2.3 |
| Wicked Choccy's → Delaware | 49 | 4.71 | 1.55 | 10.2 |

Two things stand out. The spread between the best and worst route is about one
and a half days, while the spread between the fastest and slowest ship mode is
almost five days: route work is a small lever and mode assignment a large one.

And variability does not track the average. Wicked Choccy's → Connecticut
averages 3.87 days with a standard deviation of 2.34 days — fast on average,
unpredictable order to order. Washington repeats the pattern at volume: 221
shipments, 4.33 days, 20.4% late.

### 4.2 Comparison across ship modes

Benchmarked routes are not confined to one mode; each route carries a mix. The
mode comparison in section 7 is therefore the cleaner test of modal performance,
and it points the same way: the difference between modes on the same road is far
larger than the difference between roads.

---

## 6. Geographic bottleneck analysis

### 5.1 Regions

| Region | Shipments | Avg days | % late |
| --- | --- | --- | --- |
| Atlantic | 2,986 | 4.24 | 8.9 |
| Pacific | 3,253 | 4.27 | 11.0 |
| Gulf | 1,620 | 4.30 | 8.8 |
| Interior | 2,335 | 4.38 | 10.5 |

Region explains very little: a 0.14-day spread in lead time across populations
of two to three thousand shipments, and lateness within three points.

### 5.2 States

| State | Shipments | Avg days | % late |
| --- | --- | --- | --- |
| California | 2,001 | 4.19 | 10.0 |
| New York | 1,128 | 4.37 | 8.5 |
| Texas | 985 | 4.25 | 8.6 |
| Pennsylvania | 587 | 4.21 | 8.7 |
| Washington | 506 | 4.38 | 17.2 |
| Illinois | 492 | 4.45 | 13.0 |
| Ohio | 469 | 3.81 | 9.0 |
| Florida | 383 | 4.28 | 7.8 |

**High volume with poor performance.** Washington is the clearest case: 506
shipments, a 17.2% late rate and an average no better than the network. Illinois
follows at 492 shipments and 13.0% late.

**High average lead time.** Louisiana is the fastest sizeable state at 3.48 days;
New Mexico is the slowest at 5.14 days on 37 shipments.

**Concentration of late shipments.** California contributes the largest absolute
number of late shipments, about 200, simply because it is the largest market.
That is an exposure to manage, not a failure of the California lanes.

**Isolated congestion.** Missouri reports 37.9% of 66 shipments late. At that
volume it is one lane behaving oddly rather than a regional pattern, and it
should be checked before being reported as a trend.

### 5.3 Corridors

Across the 20 factory → region corridors, every lane with more than 100
shipments sits between 4.21 and 4.45 days. The worst by volume and lateness
combined is Lot's O' Nuts → Pacific: 1,813 shipments, 4.24 days, 10.0% late.
Nothing in the geography is broken; it is uniformly mediocre, which is why
geography is not where the improvement lies.

---

## 7. Ship mode performance

| Ship mode | Shipments | Share | Avg days | P90 | % late | Cost/unit | Profit/unit | Margin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Same Day | 547 | 5.4% | 0.38 | 1.0 | 2.4 | $1.22 | $2.38 | 66.1% |
| First Class | 1,548 | 15.2% | 2.55 | 4.0 | 14.6 | $1.28 | $2.45 | 65.7% |
| Second Class | 1,979 | 19.4% | 3.57 | 5.0 | 27.8 | $1.27 | $2.43 | 65.7% |
| Standard Class | 6,120 | 60.0% | 5.32 | 7.0 | 3.6 | $1.24 | $2.41 | 66.0% |

**Expedited versus standard.** Same Day and First Class average 0.38 and 2.55
days; Second and Standard Class average 3.57 and 5.32. The gap between the
fastest and slowest tier is 4.94 days, more than three times the whole spread
across geography.

**Second Class is dominated by First Class.** It is 1.02 days slower and late
27.8% of the time against 14.6%, while costing the same per unit and returning
the same margin. Tested lane by lane, this holds: of the 55 routes carrying at
least five shipments in both modes, Second Class is slower on 53. It also
accounts for 551 of the 1,011 late shipments in the network — more than half, on
a fifth of the volume.

**Standard Class is the reliable bulk.** Slowest, 60% of volume, and only 3.6%
of its shipments miss the seven-day window.

**Cost–time trade-off (descriptive).** Cost per unit varies by six cents across
a 14-fold difference in lead time, and margin by less than half a point. In this
file, buying speed does not cost more per unit and shipping slowly does not save
anything. That statement is limited to what the data holds: manufacturing cost
and gross profit, not freight or carrier cost.

---

## 8. Key performance indicators

| KPI | Definition | Value |
| --- | --- | --- |
| Shipping lead time | Ship date − order date, per shipment | Median 4 days, p90 7, range 0–11 |
| Average lead time | Mean lead time per route | 3.57–5.04 days across benchmarked routes |
| Route volume | Number of shipments per route | 196 routes; 58 with 30+ shipments |
| Delay frequency | % of shipments beyond the mode's window | 9.9% network; 2.4–27.8% by mode |
| Route efficiency score | Normalised lead-time performance, 0–100 | Computed per filter; 100 = fastest route on screen |

One trend indicator sits alongside them: average lead time rose from 4.07 days
in 2024 to 4.45 in 2025 and the late rate from 5.5% to 13.0%, while the mode mix
moved by less than three points (Standard Class 61.8% to 58.8%). A mix-neutral
decline of that size points at execution rather than policy.

---

## 9. The application

The Streamlit dashboard carries the analysis; a desktop build of the same
interface ships beside it.

**Route efficiency overview.** Average lead time by route as a ranked bar chart
of the eight fastest and eight slowest routes at the current volume floor, a
volume-against-lead-time scatter over all routes, and the route performance
leaderboard with shipments, average, median, standard deviation, late rate,
efficiency score and confidence.

**Geographic shipping map.** A US state choropleth that switches between lead
time, late rate and volume, with the five factory locations marked and every
state clickable as a filter; a bottleneck watchlist ranked by volume × lateness;
and the factory → region corridor matrix, where cells under 100 shipments are
faded and the worst corridor is outlined.

**Ship mode comparison.** Per-mode cards, average lead time and slippage against
each mode's window as bar charts with the network average marked, and the
cost–time table in section 7.

**Route drill-down.** Any route selectable, its KPIs, how it compares with its
state's average, the last 30 orders as an order-date → ship-date timeline, and
the order records behind it.

**User capabilities.** A date range filter, region and state selectors, a ship
mode filter (plus factory), a lead-time threshold slider that re-drives the
"over threshold" KPI and the slow-route flags, and a minimum-route-volume
control for the leaderboards. Every filter re-runs all four modules and the KPI
strip together.

**What the application does not show.** The validation table (section 1.5) and
the service-window assumption (section 1.6) are documented here rather than on
screen, so the dashboard stays to the brief's four modules and five KPIs.

---

## 10. Key insights

1. **Mode moves service far more than geography does.** Lead time spans 0.38 to
   5.32 days across the four modes, 1.47 days across all 58 benchmarked routes,
   and 0.14 days across the four regions.
2. **Second Class is dominated by First Class.** One day slower, 27.8% late
   against 14.6%, same cost per unit and same margin, and slower on 53 of the 55
   routes that carry both.
3. **More than half of all lateness sits in one mode.** Second Class accounts for
   551 of the network's 1,011 late shipments on 19.4% of volume.
4. **Standard Class is reliable where the volume is.** 60% of shipments and 3.6%
   late; the promise is being kept on the bulk of the business.
5. **There is no cost penalty for speed in this file.** Cost per unit varies by
   six cents across a 14-fold difference in lead time.
6. **Performance worsened in 2025 without a mix change.** 4.07 to 4.45 days and
   5.5% to 13.0% late, with the mode mix moving less than three points.
7. **Variability is a separate problem from speed.** Wicked Choccy's →
   Connecticut averages 3.87 days with a 2.34-day standard deviation; customers
   cannot plan against an average like that.

## 11. Recommendations

1. **Re-tier Second Class volume into First Class where the lane supports it.**
   Same cost per unit, one day faster, and roughly half the lateness on 53 of 55
   lanes tested. This is the change with the largest measurable effect: it
   addresses more than half of the network's late shipments.
2. **Leave Standard Class alone.** At 60% of volume and 3.6% late it is working;
   moving it would add risk for no service gain.
3. **Fix the source data before the next reporting cycle.** The ship-date
   corruption is systematic and repairable, but the repair is a workaround. A
   distributor that cannot report its own transit times is making every
   logistics decision on inference.
4. **Record a promised ship date per order.** Lateness in this analysis rests on
   assumed windows; one field turns every percentage in this report into a
   measurement.
5. **Investigate the 2025 deterioration.** Lead time up 0.38 days and the late
   rate up 7.5 points year on year with a stable mode mix points at capacity,
   cut-off discipline or carrier performance.
6. **Watch volatile lanes, not only slow ones.** Wicked Choccy's → Connecticut
   and Washington combine acceptable averages with high variance and high late
   rates; they cost customer trust more than a uniformly slow route.

---

## 12. Limitations

- Lead times are recovered from a corrupted column by a documented rule, not
  read from clean source data. The recovery is validated against the expected
  mode ordering, but individual records could still be off by a day.
- Service windows are assumed, so every late percentage scales with that
  assumption.
- Lead time is measured in calendar days; weekends and holidays are inside the
  number, so a five-day standard shipment may be three working days.
- The file carries manufacturing cost, not freight or handling cost, so no
  total-cost-per-route conclusion is drawn.
- Route averages are unweighted across orders and not adjusted for product mix
  or order size.
- Two factories supply 96% of volume, so factory-level comparisons outside those
  two are descriptive only.

---

## Appendix — method notes

- Lead time = ((ship − order) days mod 365) − 174, where 174 is the smallest
  observed remainder and belongs to a Same Day shipment.
- Rebuilt ship date = order date + recovered lead time.
- Efficiency score = (max − route average) / (max − min) × 100 within the
  current filter.
- Delay flag = lead time greater than the mode's assumed window (1 / 3 / 4 / 7
  days).
- Volume floor for benchmarking = 30 shipments per route; corridors under 100
  shipments are reported but not ranked.
- Confidence label: high at 100+ shipments, medium at 30–99, low below 30.
