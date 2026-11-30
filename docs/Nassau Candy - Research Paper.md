# When Geography Does Not Explain Delivery Performance
## A route-level analysis of factory-to-customer shipping for a national confectionery distributor

**Chhaya Murjibhai Gorasiya**\
Nassau Candy Distributor — Factory-to-Customer Shipping Route Efficiency Analysis\
November 2026

---

## Abstract

Distributors routinely report delivery performance at the level of regions,
routes and service tiers, and the three are usually assumed to matter in that
order. This paper tests that assumption on 10,194 outbound shipment records from
a national confectionery distributor covering 8,549 orders between January 2024
and December 2025, dispatched from five production plants to customers in 49 US
states and 10 Canadian provinces. The records contain a systematic defect: ship
dates are stored with a whole-year offset plus a constant calendar shift, which
makes raw transit times meaningless. The paper documents a reproducible repair,
validated by its ability to reproduce the known ordering of the service tiers,
and then decomposes transit-time variation across three levels — geographic
region, factory-to-state route, and ship mode. Region explains 0.14 days of
variation and route explains 1.47 days; ship mode explains 4.94 days. The
strongest single finding is that one service tier, Second Class, is dominated by
First Class: one day slower, late almost twice as often (27.8% against 14.6%),
at the same manufacturing cost per unit and the same margin, and slower on 53 of
the 55 routes that carry both. The tier accounts for more than half of the
network's late shipments on a fifth of its volume. Performance also deteriorated
year on year — 4.07 to 4.45 days and 5.5% to 13.0% late — with the mix of tiers
almost unchanged, which points at execution rather than policy. The implication
for distributors is that route optimisation is a weak instrument compared with
the assignment of orders to service tiers, and that a promised ship date per
order is the field that would turn this kind of analysis from inference into
measurement.

**Keywords:** logistics analytics; delivery performance; route benchmarking;
service-level analysis; data quality; distribution operations

---

## 1. Introduction

A distributor's delivery promise is made at the point of sale and kept, or
broken, several hundred miles later. Operations teams usually investigate
breakage geographically — a slow state, a difficult lane, a congested
region — because geography is the dimension that is visible on a map. The
question this paper asks is whether that is the dimension where the variation
actually lives.

The setting is a national confectionery distributor shipping from five
production plants to customers across the United States and Canada. The company
holds complete order and shipment records but has no route-level view of its own
performance, so logistics decisions are made reactively. Three questions follow:

1. Which factory-to-customer routes are consistently fast, and which are
   consistently slow?
2. How much of the variation in transit time is geographic, and how much is
   attributable to the service tier chosen at order time?
3. Where should an operator intervene first to reduce late deliveries?

The analysis contributes three things. It documents a data defect that would
otherwise produce a 100% apparent failure rate, and a repair that is validated
against an independent signal rather than assumed. It decomposes transit-time
variation across geography, route and service tier on the same records, which
allows a direct comparison of the levers. And it identifies a specific,
actionable anomaly — a service tier that is strictly worse than a faster
alternative at identical cost — that a route-level analysis would not surface.

---

## 2. Background

Three analytical conventions frame the work.

**Route benchmarking** treats a lane between an origin and a destination as the
unit of analysis and compares it on average transit time, variability and
volume. It is the standard way to identify underperforming lanes, and it assumes
that lanes differ materially from one another — an assumption this paper tests
rather than adopts.

**Service-level analysis** measures performance against a promised window rather
than against the mean, usually as the share of shipments outside the promise.
The distinction matters because a fast average can conceal an unreliable
operation: a lane that is usually quick and occasionally very slow fails
customers more visibly than one that is uniformly moderate.

**Data quality in operational records** is treated here as a first-class
analytical problem rather than a preliminary chore. The dataset examined
contains a systematic date defect; a naive analysis would have reported that no
shipment in two years was delivered on time. The repair and its validation are
therefore part of the method, not an appendix to it.

---

## 3. Data and methodology

### 3.1 Dataset

The file contains 10,194 order lines across 8,549 orders, 38,654 units and
$141,784 of sales, spanning 2 January 2024 to 31 December 2025. Fields include
order and ship date, ship mode, customer location at city, state, postal code
and region level, product and division, sales, units, cost and gross profit.
Fifteen products map to five factories through a supplied correlation, which
gives every line an origin and therefore a route. Two plants supply 96% of
volume (Lot's O' Nuts 5,692 shipments, Wicked Choccy's 4,152); the remaining
three account for 350 between them.

### 3.2 The ship-date defect and its repair

Recorded ship dates run from June 2026 to June 2030 against order dates in
2024–2025, so raw durations fall between 904 and 1,642 days. For every record,
the remainder of (ship − order) modulo 365 lies between 174 and 185 days: the
variation inside a narrow band around a constant. This is the signature of a
whole-year offset plus a fixed calendar shift, not of random corruption.

The shift is recovered from the data rather than assumed. The smallest
remainder — 174 days — belongs to a Same Day shipment, which cannot ship before
it was ordered; subtracting it yields transit times of 0 to 11 days. Ship dates
are then rebuilt as order date plus recovered transit time, placing the whole
analysis on one calendar.

Validation does not rest on the plausibility of the result alone. Removing the
defect must reproduce the ordering of the service tiers, and it does:

**Table 1.** Recovered transit time by service tier.

| Tier | Recovered transit (mean) | Range | Share of volume |
| --- | --- | --- | --- |
| Same Day | 0.38 days | 0–2 | 5.4% |
| First Class | 2.55 days | 1–5 | 15.2% |
| Second Class | 3.57 days | 2–6 | 19.4% |
| Standard Class | 5.32 days | 3–11 | 60.0% |

The raw column cannot produce that ordering. The recovered one does, which is
the evidence that the repair restores signal.

### 3.3 Derived variables

**Transit time** is ship date minus order date after the repair.

**Route** is the product's factory plus the customer's state, giving 196 routes;
58 carry at least 30 shipments and are used for benchmarking. **Corridor** is
the same construction at region level, giving 20 lanes.

**Late** is a flag for transit time exceeding the tier's service window. The
dataset records no promised date, so windows of 1, 3, 4 and 7 days are assumed
from the tiers' own descriptions. This assumption sets the level of every late
percentage reported here and is revisited in section 7.

**Efficiency score** normalises average transit time within the current filter
to a 0–100 scale, where 100 is the fastest route in view.

### 3.4 Validation performed

Ten checks were run before analysis: rows read and retained (10,194 / 10,194),
dates parsed (10,194 of 10,194), negative or implausible transit times after
repair (0), missing values in the fields used (0), duplicate identifiers (0),
products mapped to factories (15 of 15), US states matched to map geometry (49 of
49), and the tier-ordering test above (passed). Two conditions are reported
rather than corrected: the file mixes two countries (200 Canadian shipments,
2.0% of volume) and product names carry inconsistent hyphen spacing, normalised
before the factory lookup so no line is silently dropped.

---

## 4. Results

### 4.1 Exploratory findings

Volume is concentrated in two plants and in two months of the year: monthly
order lines run near 300 in early 2024 and reach 830–848 in September, November
and December 2025. Transit time does not rise with those peaks, so the seasonal
effect is on volume rather than service.

The distribution of transit time is unimodal and concentrated between three and
six days: median 4, 90th percentile 7, range 0–11. It is not bimodal by
geography or by plant, which is the first indication that neither explains the
spread.

Performance deteriorated across the two years. Average transit time rose from
4.07 days in 2024 to 4.45 days in 2025, an increase of 9%, and the share of late
shipments rose from 5.5% to 13.0%. The mix of service tiers moved by less than
three points over the same period (Standard Class 61.8% to 58.8%), so the
decline is not a composition effect.

### 4.2 Route benchmarking

Across the 58 benchmarked routes, average transit time spans 1.47 days: 3.57
days for Lot's O' Nuts → Rhode Island at the fast end, 5.04 for Wicked Choccy's
→ Indiana at the slow end. Tables 2 and 3 give the extremes.

**Table 2.** Five fastest benchmarked routes (30+ shipments).

| Fastest routes | Shipments | Days | % late |
| --- | --- | --- | --- |
| Lot's O' Nuts → Rhode Island | 30 | 3.57 | 16.7 |
| Wicked Choccy's → Ohio | 189 | 3.80 | 9.5 |
| Lot's O' Nuts → Ohio | 262 | 3.82 | 9.2 |
| Wicked Choccy's → Connecticut | 31 | 3.87 | 6.5 |
| Wicked Choccy's → Ontario | 30 | 3.90 | 0.0 |

**Table 3.** Five slowest benchmarked routes (30+ shipments).

| Slowest routes | Shipments | Days | % late |
| --- | --- | --- | --- |
| Wicked Choccy's → Indiana | 54 | 5.04 | 9.3 |
| Lot's O' Nuts → Minnesota | 43 | 5.00 | 14.0 |
| Wicked Choccy's → Minnesota | 45 | 4.91 | 31.1 |
| Wicked Choccy's → Tennessee | 67 | 4.91 | 4.5 |
| Lot's O' Nuts → New Jersey | 65 | 4.89 | 6.2 |

Two properties are worth recording. The spread between the best and worst route
is about a day and a half, which is small in absolute terms. And variability is
not aligned with the mean: Wicked Choccy's → Connecticut averages 3.87 days with
a standard deviation of 2.34 days, and Washington repeats the pattern at volume
with 221 shipments, 4.33 days and 20.4% late. A route can be quick on average
and still unplannable.

### 4.3 Geographic analysis

Region explains almost nothing. Average transit time is 4.24 days in the
Atlantic region, 4.27 in Pacific, 4.30 in Gulf and 4.38 in Interior — a spread
of 0.14 days across populations of two to three thousand shipments. Lateness
varies a little more, from 8.8% to 11.0%.

**Table 4.** Largest destination states by shipment volume.

| State | Shipments | Days | % late |
| --- | --- | --- | --- |
| California | 2,001 | 4.19 | 10.0 |
| New York | 1,128 | 4.37 | 8.5 |
| Texas | 985 | 4.25 | 8.6 |
| Washington | 506 | 4.38 | 17.2 |
| Illinois | 492 | 4.45 | 13.0 |

The state picture matches: a narrow middle band and a few outliers. Washington
combines real volume with a 17.2% late rate and is the clearest case of a
volume-weighted problem. California contributes the largest absolute number of
late shipments, about 200, but that follows from being the largest market rather
than from unusual performance. Missouri's 37.9% late rate on 66 shipments is an
isolated lane rather than a regional pattern.

The corridor view (factory → region) confirms the same conclusion: among lanes
with more than 100 shipments, every one sits between 4.21 and 4.45 days. The
worst by volume and lateness combined is Lot's O' Nuts → Pacific, with 1,813
shipments at 4.24 days and 10.0% late.

### 4.4 Ship-mode analysis

Mode is where variation lives.

**Table 5.** Service tier performance, cost per unit and margin.

| Tier | Shipments | Share | Days | P90 | % late | Cost/unit | Margin |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Same Day | 547 | 5.4% | 0.38 | 1.0 | 2.4 | $1.22 | 66.1% |
| First Class | 1,548 | 15.2% | 2.55 | 4.0 | 14.6 | $1.28 | 65.7% |
| Second Class | 1,979 | 19.4% | 3.57 | 5.0 | 27.8 | $1.27 | 65.7% |
| Standard Class | 6,120 | 60.0% | 5.32 | 7.0 | 3.6 | $1.24 | 66.0% |

Three findings follow.

**Second Class is dominated by First Class.** It is 1.02 days slower and late
27.8% of the time against 14.6%, while carrying the same manufacturing cost per
unit and the same margin. Tested lane by lane, the dominance is systematic: of
the 55 routes carrying at least five shipments in both tiers, Second Class is
slower on 53. It also accounts for 551 of the network's 1,011 late shipments —
more than half, on a fifth of the volume.

**Standard Class is reliable where the volume is.** It is the slowest tier and
carries 60% of shipments, yet only 3.6% miss the seven-day window.

**The cost–time trade-off is flat.** Cost per unit varies by six cents across a
14-fold difference in transit time, and margin by less than half a point. Within
these records, buying speed does not cost more per unit and shipping slowly does
not save anything.

### 4.5 Key performance indicators

**Table 6.** The five project indicators and their definitions.

| Indicator | Definition | Value |
| --- | --- | --- |
| Transit time | Ship date − order date | Median 4 days, p90 7, range 0–11 |
| Average transit time | Mean per route | 3.57–5.04 days |
| Route volume | Shipments per route | 196 routes, 58 with 30+ |
| Delay frequency | Share beyond the tier window | 9.9% network, 2.4–27.8% by tier |
| Route efficiency score | Normalised transit performance | 0–100 within the filter |

---

## 5. Discussion

The decomposition gives a clear ordering of levers. On the same records, region
moves transit time by 0.14 days, route by 1.47 days, and service tier by 4.94
days. A programme aimed at geographic optimisation would be working on roughly
three percent of the total variation; a programme aimed at tier assignment would
be working on the rest.

This is not an argument that routes do not matter. It is an argument that they
matter less than the tier in which an order travels, and that the two are
confounded when analysis stops at the route. A slow lane and a slow tier look
alike in a map of average transit time; only the tier decomposition separates
them.

The Second Class finding is the practical consequence. A tier that is slower,
less reliable, and no cheaper than a faster alternative is not a service
offering — it is a source of failure that customers can neither predict nor
avoid. That it survives in the catalogue at 19.4% of volume suggests the tier
assignment is governed by something other than measured performance, which is
exactly the kind of question a route-level dashboard cannot answer.

The 2025 deterioration has a different shape. Because the mix barely moved, the
decline cannot be explained by more orders travelling in slower tiers. Something
inside the operation — capacity, cut-off discipline, carrier performance — got
worse, and the year-on-year movement is large enough (late shipments more than
doubling) that it deserves investigation before further policy change.

Finally, the flat cost curve deserves a careful reading. Manufacturing cost per
unit is nearly identical across tiers because the product is the same; what
differs is transport, and the file does not contain freight cost. The flat line
is therefore evidence about product economics, not proof that faster transport
is free.

---

## 6. Recommendations

1. **Re-tier Second Class volume into First Class where lanes support it.**
   Identical cost per unit, one day faster, and roughly half the lateness on 53
   of 55 lanes tested. This addresses more than half the network's late
   shipments.
2. **Leave Standard Class in place.** At 60% of volume and 3.6% late, it is
   working; moving it adds risk without a service gain.
3. **Record a promised ship date per order** so lateness becomes a measurement
   rather than an assumption.
4. **Repair the ship-date field at source.** The reconstruction used here is
   validated but remains a workaround.
5. **Investigate the 2025 decline** as an execution problem: capacity, cut-off
   times and carrier performance rather than tier policy.
6. **Monitor volatility alongside the mean.** Lanes such as Wicked Choccy's →
   Connecticut and Washington combine acceptable averages with high variance and
   high late rates.

---

## 7. Limitations and future work

The transit times analysed here are reconstructed from a corrupted field. The
reconstruction is validated against tier ordering, but individual records could
still be off by a day, and the analysis cannot detect that.

Service windows are assumed rather than recorded; every late percentage scales
with that assumption. The direction of the findings is robust to it — the tier
ordering is visible in the raw transit times — but the levels are not.

Transit time is measured in calendar days, so weekends and holidays sit inside
the measure; a five-day Standard shipment may be three working days. The file
carries manufacturing cost, not freight cost, so no total-cost comparison across
lanes is possible. Route averages are unweighted by order value or size, and two
plants supply 96% of volume, which limits factory-level comparison.

Future work follows directly from those gaps: a promised-date field would allow
a true service-level analysis; freight cost per shipment would allow a genuine
cost–time frontier; and order-level weighting would test whether the cheap,
reliable tier is also the profitable one.

---

## 8. Conclusion

On two years of a national distributor's shipment records, delivery performance
is not primarily a geographic phenomenon. Region accounts for a fraction of a
day of variation and factory-to-state routes for about a day and a half, while
the service tier accounts for nearly five. The most valuable single action
available to the operator is not to optimise lanes but to stop selling a tier
that is slower and less reliable than a faster alternative at the same cost. The
analysis also shows why such a conclusion needs the underlying data to be
repaired and validated first: taken at face value, the same records would have
reported that nothing ever shipped on time.

---

## References and data

**Dataset.** Nassau Candy Distributor order and shipment file, 10,194 records,
2024–2025, supplied for the Factory-to-Customer Shipping Route Efficiency
Analysis project.

**Product–factory correlation and plant coordinates.** Supplied with the project
brief.

**Service windows.** Assumed by the analyst from the tier descriptions (1, 3, 4
and 7 days); not present in the source data.

**Methods.** Min-max normalisation for the efficiency score; modulo arithmetic
for the calendar-shift recovery; standard deviation and 90th percentile for
variability and tail measurement. No external models or third-party libraries
beyond the data-processing stack were used for the analysis itself.
