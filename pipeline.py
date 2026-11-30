"""
Nassau Candy Distributor — Factory-to-Customer Shipping Route Efficiency
=========================================================================
Data cleaning, feature engineering, route aggregation and KPI computation.

All analysis in the dashboard flows through this module so a single
definition of "lead time", "route", "delay" and "efficiency score" is used
everywhere.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pathlib import Path

DATA_PATH = str(Path(__file__).resolve().parent / "data" / "nassau_candy.csv")

# --------------------------------------------------------------------------
# Reference tables
# --------------------------------------------------------------------------

FACTORIES = {
    "Lot's O' Nuts": (32.881893, -111.768036),
    "Wicked Choccy's": (32.076176, -81.088371),
    "Sugar Shack": (48.119140, -96.181150),
    "Secret Factory": (41.446333, -90.565487),
    "The Other Factory": (35.117500, -89.971107),
}

# product -> factory (exact names as they appear in the file)
PRODUCT_FACTORY = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Kazookles": "The Other Factory",
}

def _norm_product(name: str) -> str:
    """Canonical product label: single spaces around the dash."""
    return " ".join(str(name).replace(" - ", "-").replace("-", " - ").split())


PRODUCT_FACTORY = {_norm_product(k): v for k, v in PRODUCT_FACTORY.items()}

# state / province centroids (lat, lon) for the route map
CENTROIDS = {
    "Alabama": (32.806671, -86.791130), "Arizona": (33.729759, -111.431221),
    "Arkansas": (34.969704, -92.373123), "California": (36.116203, -119.681564),
    "Colorado": (39.059811, -105.311104), "Connecticut": (41.597782, -72.755371),
    "Delaware": (39.318523, -75.507141), "District of Columbia": (38.897438, -77.026817),
    "Florida": (27.766279, -81.686783), "Georgia": (33.040619, -83.643074),
    "Idaho": (44.240459, -114.478828), "Illinois": (40.349457, -88.986137),
    "Indiana": (39.849426, -86.258278), "Iowa": (42.011539, -93.210526),
    "Kansas": (38.526600, -96.726486), "Kentucky": (37.668140, -84.670067),
    "Louisiana": (31.169546, -91.867805), "Maine": (44.693947, -69.381927),
    "Maryland": (39.063946, -76.802101), "Massachusetts": (42.230171, -71.530106),
    "Michigan": (43.326618, -84.536095), "Minnesota": (45.694454, -93.900192),
    "Mississippi": (32.741646, -89.678696), "Missouri": (38.456085, -92.288368),
    "Montana": (46.921925, -110.454353), "Nebraska": (41.125370, -98.268082),
    "Nevada": (38.313515, -117.055374), "New Hampshire": (43.452492, -71.563896),
    "New Jersey": (40.298904, -74.521011), "New Mexico": (34.840515, -106.248482),
    "New York": (42.165726, -74.948051), "North Carolina": (35.630066, -79.806419),
    "North Dakota": (47.528912, -99.784012), "Ohio": (40.388783, -82.764915),
    "Oklahoma": (35.565342, -96.928917), "Oregon": (44.572021, -122.070938),
    "Pennsylvania": (40.590752, -77.209755), "Rhode Island": (41.680893, -71.511780),
    "South Carolina": (33.856892, -80.945007), "South Dakota": (44.299782, -99.438828),
    "Tennessee": (35.747845, -86.692345), "Texas": (31.054487, -97.563461),
    "Utah": (40.150032, -111.862434), "Vermont": (44.045876, -72.710686),
    "Virginia": (37.769337, -78.169968), "Washington": (47.400902, -121.490494),
    "West Virginia": (38.491226, -80.954453), "Wisconsin": (44.268543, -89.616508),
    "Wyoming": (42.755966, -107.302490),
    # Canada
    "Alberta": (53.933271, -116.576504), "British Columbia": (53.726669, -127.647621),
    "Manitoba": (53.760860, -98.813873), "New Brunswick": (46.565313, -66.461914),
    "Newfoundland and Labrador": (53.135509, -57.660435),
    "Nova Scotia": (44.681988, -63.744312), "Ontario": (51.253775, -85.323214),
    "Prince Edward Island": (46.510712, -63.416813), "Quebec": (52.939916, -73.549136),
    "Saskatchewan": (52.939916, -106.450864),
}

US_STATE_ABBR = {
    "Alabama": "AL", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA",
    "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
    "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME",
    "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI",
    "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO",
    "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "North Carolina": "NC", "North Dakota": "ND",
    "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT",
    "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY",
}

# documented service promise per ship mode (days) — used for the delay flag
MODE_SLA = {
    "Same Day": 1,
    "First Class": 3,
    "Second Class": 4,
    "Standard Class": 7,
}

# categorical colours for the five plants — deliberately outside the
# green→amber→red heat scale used for the map, so a marker never reads as a
# state's value and each plant is identifiable on its own.
FACTORY_COLORS = {
    "Lot's O' Nuts": "#8b5cf6",
    "Wicked Choccy's": "#22d3ee",
    "Sugar Shack": "#f472b6",
    "Secret Factory": "#a3e635",
    "The Other Factory": "#fb923c",
}

MODE_COLORS = {
    "Same Day": "#7c3aed",
    "First Class": "#0f766e",
    "Second Class": "#c2410c",
    "Standard Class": "#1d4ed8",
}

# The raw Ship Date column carries a spurious multi-year offset: every ship
# date lands 174-185 days after the order date, modulo whole years. Removing
# whole-year offsets and the constant 174-day shift (calibrated by anchoring
# Same Day shipments, which ship within 0-2 days, at the bottom of the range)
# recovers a lead time whose ordering by ship mode matches the service promise.
LEAD_RESIDUAL_OFFSET = 174   # expected calendar shift; asserted against the data
YEAR_MODULO = 365
MAX_LEAD_DAYS = 21           # anything slower is treated as a recording error


# --------------------------------------------------------------------------
# Loading & cleaning
# --------------------------------------------------------------------------

def load_raw(path: str = DATA_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return the cleaned frame plus a small audit dict for the dashboard."""
    audit: dict[str, object] = {"raw_rows": len(df)}

    df = df.copy()
    df.columns = [c.strip() for c in df.columns]

    # --- text hygiene -----------------------------------------------------
    for col in ["Ship Mode", "Country/Region", "City", "State/Province",
                "Division", "Region", "Product Name", "Product ID", "Order ID"]:
        df[col] = df[col].astype(str).str.strip()

    # product names carry an inconsistent hyphen spacing ("-Scrum...")
    df["Product Name"] = df["Product Name"].map(_norm_product)

    # --- dates ------------------------------------------------------------
    for col in ["Order Date", "Ship Date"]:
        df[col] = pd.to_datetime(df[col], format="%d-%m-%Y", errors="coerce")
    audit["unparsed_dates"] = int(df["Order Date"].isna().sum()
                                 + df["Ship Date"].isna().sum())
    df = df.dropna(subset=["Order Date", "Ship Date"]).copy()

    # --- lead time recovery ----------------------------------------------
    # Every recorded ship date is the true ship date plus a whole number of
    # years and a constant 174-day calendar shift, so the remainder is the
    # only part that carries signal. The shift is read off the data (the
    # smallest remainder belongs to a Same Day shipment, which cannot ship
    # in the past), not typed in by hand.
    raw_gap = (df["Ship Date"] - df["Order Date"]).dt.days
    audit["raw_gap_min"] = int(raw_gap.min())
    audit["raw_gap_max"] = int(raw_gap.max())
    remainder = raw_gap % YEAR_MODULO
    shift = int(remainder.min())
    audit["calendar_shift"] = shift
    audit["remainder_min"] = int(remainder.min())
    audit["remainder_max"] = int(remainder.max())
    assert shift == LEAD_RESIDUAL_OFFSET, "calendar shift drifted from the documented value"

    lead = remainder - shift
    audit["negative_lead_rows"] = int((lead < 0).sum())
    audit["implausible_lead_rows"] = int((lead > MAX_LEAD_DAYS).sum())

    keep = (lead >= 0) & (lead <= MAX_LEAD_DAYS)
    df = df.loc[keep].copy()
    df["Lead Time"] = lead.loc[keep].astype(int)

    # repaired ship date keeps every time series on one real calendar
    df["Ship Date Clean"] = df["Order Date"] + pd.to_timedelta(df["Lead Time"], unit="D")

    # --- geography / factory ---------------------------------------------
    df["State/Province"] = df["State/Province"].str.strip()
    df["Factory"] = df["Product Name"].map(PRODUCT_FACTORY)
    audit["unmapped_products"] = int(df["Factory"].isna().sum())
    df = df.dropna(subset=["Factory"]).copy()
    df["Factory Lat"] = df["Factory"].map(lambda f: FACTORIES[f][0])
    df["Factory Lon"] = df["Factory"].map(lambda f: FACTORIES[f][1])

    df["State Lat"] = df["State/Province"].map(lambda s: CENTROIDS.get(s, (np.nan, np.nan))[0])
    df["State Lon"] = df["State/Province"].map(lambda s: CENTROIDS.get(s, (np.nan, np.nan))[1])

    df["Is US"] = df["Country/Region"].eq("United States")
    df["State Abbr"] = df["State/Province"].map(US_STATE_ABBR)
    audit["states_without_geometry"] = int(
        df.loc[df["Is US"] & df["State Abbr"].isna(), "State/Province"].nunique())
    audit["canadian_rows"] = int((~df["Is US"]).sum())

    # --- route keys -------------------------------------------------------
    df["Route (Factory → State)"] = df["Factory"] + " → " + df["State/Province"]
    df["Route (Factory → Region)"] = df["Factory"] + " → " + df["Region"]

    # --- delay flags ------------------------------------------------------
    df["SLA Days"] = df["Ship Mode"].map(MODE_SLA)
    df["Delayed"] = df["Lead Time"] > df["SLA Days"]

    # --- value metrics ----------------------------------------------------
    df["Margin %"] = np.where(df["Sales"] > 0, df["Gross Profit"] / df["Sales"] * 100, np.nan)
    df["Days Between"] = df["Lead Time"]

    df = df.sort_values("Order Date").reset_index(drop=True)
    audit["clean_rows"] = len(df)
    audit["dropped_rows"] = audit["raw_rows"] - len(df)
    audit["duplicate_rows"] = int(df.duplicated(subset=["Row ID"]).sum())
    audit["missing_cells"] = int(df[["Order Date", "Ship Date", "State/Province",
                                     "Ship Mode", "Sales", "Units"]].isna().sum().sum())
    audit["orders"] = int(df["Order ID"].nunique())

    # the recovery has to reproduce the order of service the modes promise
    means = df.groupby("Ship Mode")["Lead Time"].mean()
    order = ["Same Day", "First Class", "Second Class", "Standard Class"]
    audit["mode_order_ok"] = bool(list(means.reindex(order).dropna().index)
                                  == list(means.reindex(order).dropna().sort_values().index))
    audit["mode_means"] = {k: round(float(v), 2) for k, v in means.items()}
    return df, audit


# --------------------------------------------------------------------------
# Aggregation
# --------------------------------------------------------------------------

def route_metrics(df: pd.DataFrame, key: str = "Route (Factory → State)",
                  min_volume: int = 1) -> pd.DataFrame:
    """One row per route with volume, lead time, variability, delay and score."""
    g = df.groupby(key, observed=True)
    out = pd.DataFrame({
        "Shipments": g.size(),
        "Avg Lead Time": g["Lead Time"].mean(),
        "Median Lead Time": g["Lead Time"].median(),
        "Lead Time SD": g["Lead Time"].std(ddof=0),
        "P90 Lead Time": g["Lead Time"].quantile(0.90),
        "Delay Rate %": g["Delayed"].mean() * 100,
        "Sales": g["Sales"].sum(),
        "Units": g["Units"].sum(),
        "Gross Profit": g["Gross Profit"].sum(),
        "Revenue / Shipment": g["Sales"].mean(),
        "Margin %": g["Gross Profit"].sum() / g["Sales"].sum() * 100,
    })
    out["Lead Time CV"] = out["Lead Time SD"] / out["Avg Lead Time"].replace(0, np.nan)
    out = out[out["Shipments"] >= min_volume].copy()

    # Efficiency score: 100 = fastest observed route, 0 = slowest.
    lo, hi = out["Avg Lead Time"].min(), out["Avg Lead Time"].max()
    if hi > lo:
        out["Efficiency Score"] = (hi - out["Avg Lead Time"]) / (hi - lo) * 100
    else:
        out["Efficiency Score"] = 100.0

    # Confidence flag — thin routes are noisy
    out["Confidence"] = np.select(
        [out["Shipments"] >= 100, out["Shipments"] >= 30],
        ["High", "Medium"], default="Low")

    # split the composite key back into its parts for filtering / grouping
    keys = pd.Series(out.index.astype(str), index=out.index)
    parts = keys.str.split(" → ", n=1, expand=True)
    out["Factory"] = parts[0].to_numpy()
    out["Destination"] = parts[1].to_numpy()
    return out.sort_values("Avg Lead Time")


def kpis(df: pd.DataFrame, slow_threshold: float) -> dict[str, float]:
    delayed = (df["Lead Time"] > slow_threshold).mean() * 100
    return {
        "shipments": float(len(df)),
        "orders": float(df["Order ID"].nunique()),
        "avg_lead": float(df["Lead Time"].mean()),
        "median_lead": float(df["Lead Time"].median()),
        "on_time": float(100 - df["Delayed"].mean() * 100),
        "slow_share": float(delayed),
        "routes": float(df["Route (Factory → State)"].nunique()),
        "sales": float(df["Sales"].sum()),
        "margin": float(df["Gross Profit"].sum() / df["Sales"].sum() * 100),
    }


def state_metrics(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("State/Province", observed=True)
    out = pd.DataFrame({
        "Shipments": g.size(),
        "Avg Lead Time": g["Lead Time"].mean(),
        "Delay Rate %": g["Delayed"].mean() * 100,
        "Sales": g["Sales"].sum(),
        "State Abbr": g["State Abbr"].first(),
        "Region": g["Region"].first(),
        "Is US": g["Is US"].first(),
        "Lat": g["State Lat"].first(),
        "Lon": g["State Lon"].first(),
    })
    lo, hi = out["Avg Lead Time"].min(), out["Avg Lead Time"].max()
    out["Efficiency Score"] = ((hi - out["Avg Lead Time"]) / (hi - lo) * 100) if hi > lo else 100.0
    return out


def mode_metrics(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("Ship Mode", observed=True)
    out = pd.DataFrame({
        "Shipments": g.size(),
        "Avg Lead Time": g["Lead Time"].mean(),
        "P90 Lead Time": g["Lead Time"].quantile(0.90),
        "Lead Time SD": g["Lead Time"].std(ddof=0),
        "Delay Rate %": g["Delayed"].mean() * 100,
        "Units": g["Units"].sum(),
        "Sales": g["Sales"].sum(),
        "Gross Profit": g["Gross Profit"].sum(),
    })
    out["Share %"] = out["Shipments"] / out["Shipments"].sum() * 100
    out["Cost"] = out["Sales"] - out["Gross Profit"]
    out["Cost / Unit"] = out["Cost"] / out["Units"].replace(0, np.nan)
    out["Profit / Unit"] = out["Gross Profit"] / out["Units"].replace(0, np.nan)
    out["Margin %"] = out["Gross Profit"] / out["Sales"] * 100
    return out


def factory_metrics(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("Factory", observed=True)
    out = pd.DataFrame({
        "Shipments": g.size(),
        "Avg Lead Time": g["Lead Time"].mean(),
        "Delay Rate %": g["Delayed"].mean() * 100,
        "States Served": g["State/Province"].nunique(),
        "Routes": g["Route (Factory → State)"].nunique(),
        "Sales": g["Sales"].sum(),
        "Gross Profit": g["Gross Profit"].sum(),
    })
    out["Gross Profit Share %"] = out["Gross Profit"] / out["Gross Profit"].sum() * 100
    out = out.sort_values("Shipments", ascending=False)
    return out


def weekly_trend(df: pd.DataFrame) -> pd.DataFrame:
    t = df.set_index("Order Date").resample("W")["Lead Time"].agg(["mean", "size"]).reset_index()
    t.columns = ["Week", "Avg Lead Time", "Shipments"]
    return t


# --------------------------------------------------------------------------
# Benchmarking helpers
# --------------------------------------------------------------------------

def top_bottom(routes: pd.DataFrame, n: int = 10, min_volume: int = 30):
    """Top / bottom routes by average lead time among routes with enough volume."""
    pool = routes[routes["Shipments"] >= min_volume]
    if pool.empty:
        pool = routes
    return pool.head(n), pool.tail(n).iloc[::-1]


def corridor_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    """Factory → Region corridors with volume-weighted performance."""
    g = df.groupby("Route (Factory → Region)", observed=True)
    out = pd.DataFrame({
        "Shipments": g.size(),
        "Avg Lead Time": g["Lead Time"].mean(),
        "Delay Rate %": g["Delayed"].mean() * 100,
        "Sales": g["Sales"].sum(),
    })
    out = out.sort_values("Shipments", ascending=False)
    lo, hi = out["Avg Lead Time"].min(), out["Avg Lead Time"].max()
    out["Efficiency Score"] = ((hi - out["Avg Lead Time"]) / (hi - lo) * 100) if hi > lo else 100.0
    return out


def self_test(path: str = DATA_PATH) -> None:
    raw = load_raw(path)
    df, audit = clean(raw)
    print("audit:", audit)
    print("\nLead time by ship mode:")
    print(df.groupby("Ship Mode")["Lead Time"].agg(["mean", "median", "max", "count"]).to_string())
    print("\nTop 5 routes (>=30 shipments):")
    r = route_metrics(df)
    top, bot = top_bottom(r, 5, 30)
    print(top[["Shipments", "Avg Lead Time", "Delay Rate %", "Efficiency Score"]].to_string())
    print("\nBottom 5 routes:")
    print(bot[["Shipments", "Avg Lead Time", "Delay Rate %", "Efficiency Score"]].to_string())
    print("\nKPIs:", {k: round(v, 2) for k, v in kpis(df, 7).items()})
    print("\nModes:\n", mode_metrics(df).round(2).to_string())
    print("\nFactories:\n", factory_metrics(df).round(2).to_string())
    print("\nStates:", len(state_metrics(df)), "missing coords:",
          int(state_metrics(df)["Lat"].isna().sum()))


if __name__ == "__main__":
    self_test()
