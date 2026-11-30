"""
Nassau Candy Distributor — Factory-to-Customer Route Efficiency
Streamlit build, styled to match the desktop dashboard.

    streamlit run app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import pipeline as P

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- palette
INK = "#e8ecf6"
INK_2 = "#b6c0d4"
MUTED = "#7f8ca5"
LINE = "#222c40"
LINE_SOFT = "#1a2233"
PAPER = "#0b0f1a"
CARD = "#121a2a"
RAIL = "#080c14"
ACCENT = "#e2564f"
GREEN = "#2fa08a"
HEAT = ["#1d6a63", "#3f8f6c", "#8dab5e", "#e0bb5c", "#d98443", "#c2503f"]
FONT = '-apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
SERIF = 'Georgia, "Iowan Old Style", "Times New Roman", serif'

MODE_COLORS = {
    "Same Day": "#8b5cf6",
    "First Class": "#2fa08a",
    "Second Class": "#d9853f",
    "Standard Class": "#4f79f7",
}

st.set_page_config(
    page_title="Nassau Candy — Shipping Route Efficiency",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------- styling
st.html(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap');

  :root {{
    --ink:{INK}; --ink2:{INK_2}; --muted:{MUTED}; --line:{LINE}; --soft:{LINE_SOFT};
    --paper:{PAPER}; --card:{CARD}; --rail:{RAIL}; --accent:{ACCENT};
    --hover:#182131; --field:#0e1522;
  }}

  /* chrome */
  [data-testid="stHeader"] {{ background:transparent; height:0; }}
  [data-testid="stToolbar"] {{ right:.6rem; top:.4rem; }}
  [data-testid="stDecoration"] {{ display:none; }}
  [data-testid="stAppViewContainer"] {{ background:var(--paper); }}
  [data-testid="stMain"] {{ background:var(--paper); }}
  footer {{ display:none; }}
  #MainMenu {{ visibility:hidden; }}

  .block-container {{ padding:1.5rem 2rem 2.2rem; max-width:1560px; }}

  html, body, [class*="css"], .stMarkdown, p, label, span {{
    font-family:{FONT}; color:var(--ink2);
  }}

  /* sidebar */
  [data-testid="stSidebar"] {{
    background:var(--rail); border-right:1px solid var(--line); width:272px !important;
  }}
  [data-testid="stSidebar"] > div:first-child {{ padding-top:1.1rem; }}
  [data-testid="stSidebarContent"] {{ padding:0 1.15rem 1.2rem; }}
  [data-testid="stSidebarCollapseButton"] button {{ color:var(--muted); }}

  .brand {{ display:flex; align-items:center; gap:9px; margin:.2rem 0 1.5rem; }}
  .brand .mark {{
    width:22px; height:22px; background:var(--accent); border-radius:5px; position:relative;
  }}
  .brand .mark::after {{
    content:""; position:absolute; inset:6px; border:1.6px solid #fff; border-radius:2px; opacity:.9;
  }}
  .brand .name {{ font-size:12px; font-weight:600; letter-spacing:.14em; text-transform:uppercase; color:var(--ink); }}
  .brand .sub {{ font-size:10px; color:var(--muted); letter-spacing:.06em; }}

  .rail-h {{
    font-size:10px; letter-spacing:.16em; text-transform:uppercase; color:var(--muted);
    font-weight:600; margin:.1rem 0 .8rem;
  }}

  /* widgets */
  [data-testid="stSidebar"] label p {{
    font-size:11px !important; color:var(--ink2) !important; font-weight:500;
  }}
  [data-testid="stSidebar"] [data-baseweb="select"] > div,
  [data-testid="stSidebar"] [data-baseweb="select"] div[class*="ValueContainer"],
  [data-testid="stSidebar"] [data-baseweb="select"] div[class*="ControlContainer"] {{
    background:var(--field) !important; border-color:var(--line) !important;
    border-radius:7px; min-height:34px; font-size:12px; color:var(--ink) !important;
  }}
  [data-testid="stSidebar"] [data-baseweb="select"] div {{ color:var(--ink) !important; }}
  [data-testid="stSidebar"] [data-baseweb="select"] input {{ color:var(--ink) !important; }}
  [data-testid="stSidebar"] [data-baseweb="select"] svg {{ fill:var(--muted); }}
  [data-baseweb="popover"] [role="listbox"] {{
    background:#121a2a; border:1px solid var(--line);
  }}
  [data-baseweb="popover"] li {{ color:var(--ink-2); font-size:12px; }}
  [data-baseweb="popover"] li:hover {{ background:#1b2433; }}
  [data-testid="stSidebar"] [data-baseweb="select"] div[aria-selected] {{ font-size:12px; }}
  [data-testid="stSidebar"] .stSlider {{ padding-top:0; }}
  [data-testid="stSidebar"] [data-testid="stSliderThumbValue"] {{ color:var(--accent); font-size:11px; font-weight:600; }}
  [data-testid="stSidebar"] [data-testid="stTickBar"],
  [data-testid="stSlider"] [class*="TickBar"],
  [data-testid="stSlider"] [class*="tickBar"],
  [data-testid="stSlider"] [data-testid="stTickBarMin"],
  [data-testid="stSlider"] [data-testid="stTickBarMax"] {{ display:none !important; }}
  [data-baseweb="slider"] div[role="slider"] {{ background:var(--accent); border-color:#fff; }}
  [data-testid="stSidebar"] .stButton button {{
    width:100%; background:var(--field); border:1px solid var(--line); color:var(--ink2);
    border-radius:7px; font-size:12px; padding:.32rem 0;
  }}
  [data-testid="stSidebar"] .stButton button:hover {{ background:var(--hover); border-color:#2f3b52; color:var(--ink); }}
  .rail-note {{
    margin-top:1.4rem; padding-top:.9rem; border-top:1px solid var(--line);
    font-size:10.5px; line-height:1.5; color:var(--muted);
  }}
  .rail-note b {{ color:var(--ink2); font-weight:600; }}

  /* header block */
  .eyebrow {{
    font-size:10px; letter-spacing:.2em; text-transform:uppercase; color:var(--muted);
  }}
  h1.title {{
    font-family:{SERIF}; font-size:31px; font-weight:400; letter-spacing:-.01em;
    color:var(--ink); margin:.28rem 0 .3rem; line-height:1.2;
  }}
  .meta {{ font-size:11.5px; color:var(--muted); display:flex; gap:.55rem; align-items:center; flex-wrap:wrap; }}
  .meta i {{ width:3px; height:3px; border-radius:50%; background:#c9c4b8; display:inline-block; }}

  /* KPI strip */
  .kpis {{
    display:grid; grid-template-columns:repeat(5,1fr); margin:1.3rem 0 0;
    border-top:1.5px solid #3a465e; border-bottom:1px solid var(--line);
  }}
  .kpis .kpi {{ padding:.72rem .9rem .85rem 0; }}
  .kpis .kpi + .kpi {{ padding-left:1rem; border-left:1px solid var(--line); }}
  .kpis .lab {{ font-size:9.5px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); }}
  .kpis .val {{
    font-size:27px; font-weight:600; letter-spacing:-.02em; color:var(--ink);
    margin:.12rem 0 0; line-height:1.15; font-variant-numeric:tabular-nums;
  }}
  .kpis .sub {{ font-size:10.5px; color:var(--muted); }}

  /* tabs */
  .stTabs [data-baseweb="tab-list"] {{
    gap:1.6rem; border-bottom:1px solid var(--line); background:transparent;
    margin-top:1.1rem;
  }}
  .stTabs [data-baseweb="tab"] {{
    background:transparent; padding:.35rem 0 .6rem; font-size:12.5px; color:var(--muted);
    border:0; height:auto;
  }}
  .stTabs [data-baseweb="tab"] p {{ font-size:12.5px; color:var(--muted); }}
  .stTabs [aria-selected="true"] p {{ color:var(--ink); font-weight:600; }}
  .stTabs [data-baseweb="tab-highlight"] {{ background:var(--accent); height:2px; }}
  .stTabs [data-baseweb="tab-border"] {{ display:none; }}
  .stTabs [data-baseweb="tab-panel"] {{ padding-top:1.1rem; }}

  /* cards */
  [data-testid="stVerticalBlockBorderWrapper"] {{
    background:var(--card); border:1px solid var(--line); border-radius:11px;
    box-shadow:0 1px 2px rgba(0,0,0,.35), 0 10px 30px -18px rgba(0,0,0,.8);
  }}
  [data-testid="stVerticalBlockBorderWrapper"] > div {{ padding:.85rem 1rem .6rem; }}
  .card-h {{ display:flex; align-items:baseline; justify-content:space-between; gap:.8rem; margin-bottom:.1rem; }}
  .card-h h3 {{ font-size:12.5px; font-weight:600; color:var(--ink); margin:0; }}
  .card-h .hint {{ font-size:10.5px; color:var(--muted); text-align:right; }}
  .sub-h {{ font-size:10.5px; color:var(--muted); margin:.1rem 0 .4rem; }}

  /* tables */
  table.nx {{ width:100%; border-collapse:collapse; font-size:11.5px; }}
  table.nx th {{
    text-align:right; font-size:9.5px; letter-spacing:.1em; text-transform:uppercase;
    color:var(--muted); font-weight:600; padding:.45rem .5rem; border-bottom:1px solid var(--line);
    white-space:nowrap;
  }}
  table.nx th:first-child {{ text-align:left; }}
  table.nx td {{
    padding:.4rem .5rem; border-bottom:1px solid var(--soft); text-align:right;
    color:var(--ink2); font-variant-numeric:tabular-nums;
  }}
  table.nx td:first-child {{ text-align:left; color:var(--ink); }}
  table.nx tr:hover td {{ background:var(--hover); }}
  table.nx .pill {{ font-size:9.5px; padding:1.5px 6px; border-radius:20px; background:#1e2839; color:var(--ink2); }}
  table.nx .pill.bad {{ background:#3a1e21; color:#ff8f88; }}
  .scroll {{ max-height:340px; overflow:auto; }}

  /* mode cards + drill kpis */
  .modegrid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.9rem; margin:.5rem 0 .3rem; }}
  .modecard {{ border:1px solid var(--soft); border-radius:8px; padding:.62rem .75rem; background:#16202f; }}
  .modecard .n {{ font-size:10px; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); }}
  .modecard .v {{ font-size:24px; font-weight:600; letter-spacing:-.02em; color:var(--ink); }}
  .modecard .v span {{ font-size:13px; font-weight:400; color:var(--muted); }}
  .modecard .s {{ font-size:10.5px; color:var(--muted); }}
  .modecard .l {{ font-size:10.5px; margin-top:.15rem; }}

  .kgrid {{ display:grid; grid-template-columns:repeat(5,1fr); gap:.9rem; margin:.5rem 0 .2rem; }}
  .kbox {{ background:#16202f; border:1px solid var(--soft); border-radius:8px; padding:.6rem .75rem; }}
  .kbox .n {{ font-size:9.5px; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); }}
  .kbox .v {{ font-size:19px; font-weight:600; color:var(--ink); letter-spacing:-.01em; }}
  .kbox .s {{ font-size:10px; color:var(--muted); }}

  /* corridor matrix */
  .corr {{ display:grid; grid-template-columns:168px repeat(4,1fr); gap:6px; }}
  .corr .ch {{ font-size:9.5px; letter-spacing:.1em; text-transform:uppercase; color:var(--muted);
    padding:0 0 2px 2px; font-weight:600; }}
  .corr .rl {{ display:flex; align-items:center; font-size:11.5px; color:var(--ink); padding-right:6px; }}
  .corr .cell {{ border-radius:7px; padding:8px 10px 9px; border:1px solid transparent; }}
  .corr .cell .v {{ font-size:16px; font-weight:600; letter-spacing:-.01em; color:var(--ink);
    font-variant-numeric:tabular-nums; line-height:1.2; }}
  .corr .cell .v i {{ font-size:10px; font-weight:400; color:var(--muted); font-style:normal; }}
  .corr .cell .n {{ font-size:10px; color:var(--muted); margin-top:1px; }}
  .corr .cell.thin {{ opacity:.45; }}
  .corr .cell.worst {{ border-color:var(--accent); }}

  /* insight */
  .insight {{
    margin-top:1.3rem; border:1px solid var(--line); border-left:3px solid var(--accent);
    background:#0f1624; border-radius:8px; padding:.8rem 1rem; font-size:12.2px;
    line-height:1.6; color:var(--ink2);
  }}
  .insight .tag {{
    font-size:9.5px; letter-spacing:.14em; text-transform:uppercase; color:var(--accent);
    display:block; margin-bottom:.15rem; font-weight:600;
  }}
  .insight b {{ color:var(--ink); }}

  .stPlotlyChart {{ margin-top:-.2rem; }}

  [data-testid="stSegmentedControl"] {{ display:flex; justify-content:flex-end; }}
  [data-testid="stSegmentedControl"] [role="radiogroup"],
  [data-testid="stSegmentedControl"] > div {{ gap:0; border:1px solid var(--line); border-radius:6px; overflow:hidden; background:transparent; }}
  [data-testid="stSegmentedControl"] button {{
    border:0 !important; border-radius:0 !important; background:transparent !important;
    color:var(--muted) !important; font-size:10.5px !important; padding:.22rem .6rem !important;
    min-height:0 !important; box-shadow:none !important;
  }}
  [data-testid="stSegmentedControl"] button + button {{ border-left:1px solid var(--line) !important; }}
  [data-testid="stSegmentedControl"] button[aria-checked="true"],
  [data-testid="stSegmentedControl"] button[data-selected="true"] {{
    background:#33415c !important; color:#fff !important;
  }}
  [data-testid="stSegmentedControl"] button:hover {{ color:var(--ink) !important; }}
  [data-testid="stSegmentedControl"] button p {{ font-size:10.5px !important; }}
  [data-testid="stSegmentedControl"] button:focus,
  [data-testid="stSegmentedControl"] button:focus-visible {{ outline:none !important; box-shadow:none !important; }}
  [data-testid="stSegmentedControl"] > div:focus-within {{
    border-color:var(--line) !important; box-shadow:none !important; outline:none !important;
  }}
  [data-testid="stSegmentedControl"] [data-baseweb="button-group"] {{ border:0 !important; }}
  [data-testid="stSegmentedControl"] button:focus-visible {{ outline:0 !important; }}
  [data-testid="stExpander"] {{ border:1px solid var(--line); border-radius:9px; background:var(--card); }}
  [data-testid="stExpander"] summary p {{ font-size:11.5px; color:var(--ink2); }}
</style>
""")

# ---------------------------------------------------------------- data
@st.cache_data(show_spinner=False)
def load():
    raw = P.load_raw()
    clean, audit = P.clean(raw)
    return clean, audit


df_all, audit = load()

FACTORY_LL = P.FACTORIES
CENTROIDS = {k: v for k, v in P.CENTROIDS.items() if k in set(df_all["State/Province"])}


# ---------------------------------------------------------------- helpers
def fig_style(fig, height=330, title=None, legend=False):
    fig.update_layout(
        template="none",
        height=height,
        margin=dict(l=10, r=8, t=36 if title else 12, b=8),
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(family=FONT, size=11, color=MUTED),
        showlegend=legend,
        title=dict(text=title, x=0, xanchor="left", y=0.97,
                   font=dict(size=12.5, color=INK)) if title else None,
        legend=dict(orientation="h", y=1.12, x=0, font=dict(size=10)),
        hoverlabel=dict(bgcolor="#1d2637", bordercolor="#2e3a52",
                        font=dict(color="#eef2fa", size=11)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=LINE,
                     tickfont=dict(size=10, color=MUTED), title_font=dict(size=10))
    fig.update_yaxes(showgrid=True, gridcolor=LINE_SOFT, zeroline=False, linecolor=LINE,
                     tickfont=dict(size=10, color=MUTED), title_font=dict(size=10))
    return fig


def _rgb(hex_colour: str) -> tuple[int, int, int]:
    return tuple(int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))


def heat_rgb(t: float) -> str:
    t = max(0.0, min(1.0, t))
    stops = [_rgb(c) for c in HEAT]
    seg = 1 / (len(stops) - 1)
    i = min(len(stops) - 2, int(t / seg))
    f = (t - i * seg) / seg
    a, b = stops[i], stops[i + 1]
    return ",".join(str(round(a[k] + (b[k] - a[k]) * f)) for k in range(3))


def card_head(title, hint=""):
    st.html(
        f'<div class="card-h"><h3>{title}</h3>'
        f'<span class="hint">{hint}</span></div>'
    )


def html_table(df: pd.DataFrame, headers: list[str], aligns: list[str] | None = None,
               pills: dict[str, str] | None = None) -> str:
    aligns = aligns or ["l"] + ["r"] * (len(headers) - 1)
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = []
    for _, row in df.iterrows():
        cells = []
        for i, v in enumerate(row.tolist()):
            style = "" if aligns[i] == "r" else " style='text-align:left'"
            cells.append(f"<td{style}>{v}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f'<table class="nx"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.html(
        '<div class="brand"><div class="mark"></div>'
        '<div><div class="name">Nassau Candy</div>'
        '<div class="sub">Route intelligence</div></div></div>'
        '<div class="rail-h">Filters</div>'
    )

    months = (pd.period_range(df_all["Order Date"].min().to_period("M"),
                              df_all["Order Date"].max().to_period("M"),
                              freq="M").astype(str).tolist())
    m_label = lambda m: pd.Period(m, "M").strftime("%b %Y").replace(" 0", " ")

    f_from = st.selectbox("Orders from", months, index=0, format_func=m_label, key="from")
    f_to = st.selectbox("Orders to", months, index=len(months) - 1,
                        format_func=m_label, key="to")

    region = st.selectbox("Region", ["All regions"] + sorted(df_all["Region"].unique()), key="region")
    state = st.selectbox("State / province", ["All states"] + sorted(df_all["State/Province"].unique()),
                         key="state")
    mode = st.selectbox("Ship mode", ["All modes"] + sorted(df_all["Ship Mode"].unique()), key="mode")
    factory = st.selectbox("Factory", ["All factories"] + sorted(df_all["Factory"].unique()),
                           key="factory")

    threshold = st.slider("Lead-time threshold", 1, 14, 7, format="%d d", key="thr")
    min_vol = st.slider("Min route volume", 5, 200, 30, step=5, key="vol")

    def _reset_filters() -> None:
        # a callback runs before the widgets are rebuilt, which is the only
        # point where widget keys may be written without raising
        # StreamlitWidgetAlreadyInstantiatedError
        for key, value in {"from": months[0], "to": months[-1],
                           "region": "All regions", "state": "All states",
                           "mode": "All modes", "factory": "All factories",
                           "thr": 7, "vol": 30}.items():
            st.session_state[key] = value

    st.button("Reset filters", on_click=_reset_filters)

    st.html(
        '<div class="rail-note"><b>On the data:</b> ship dates in the source file carry '
        'multi-year offsets, so lead times are recovered from the day-of-year gap and '
        'rebuilt on the order calendar. The method is documented in the README.</div>'
    )


# ---------------------------------------------------------------- filter
def filtered() -> pd.DataFrame:
    df = df_all
    s = pd.Period(f_from, "M").start_time
    e = pd.Period(f_to, "M").end_time.normalize()
    df = df[(df["Order Date"] >= s) & (df["Order Date"] <= e)]
    for chosen, col, neutral in ((region, "Region", "All regions"),
                                 (state, "State/Province", "All states"),
                                 (mode, "Ship Mode", "All modes"),
                                 (factory, "Factory", "All factories")):
        if chosen != neutral:
            df = df[df[col] == chosen]
    return df


df = filtered()

if df.empty:
    st.html('<h1 class="title">Shipping route efficiency</h1>')
    st.warning("No shipments match these filters. Widen the date range or clear a filter.")
    st.stop()

k = P.kpis(df, threshold)
routes = P.route_metrics(df, min_volume=1)
states = P.state_metrics(df)
modes = P.mode_metrics(df)
factories = P.factory_metrics(df)

# ---------------------------------------------------------------- header
st.html(
    f'<div class="eyebrow">Factory → customer · logistics performance</div>'
    f'<h1 class="title">Shipping route efficiency</h1>'
    f'<div class="meta"><span>{len(df):,} shipments</span><i></i>'
    f'<span>{df["Order ID"].nunique():,} orders</span><i></i>'
    f'<span>{int(k["routes"])} factory → state routes</span><i></i>'
    f'<span>{df["Order Date"].min():%d %b %Y} – {df["Order Date"].max():%d %b %Y}</span></div>'
)

st.html(
    '<div class="kpis">'
    f'<div class="kpi"><div class="lab">Avg lead time</div><div class="val">{k["avg_lead"]:.2f} d</div>'
    f'<div class="sub">{k["median_lead"]:.0f}-day median</div></div>'
    f'<div class="kpi"><div class="lab">On promise</div><div class="val">{k["on_time"]:.1f}%</div>'
    f'<div class="sub">{100 - k["on_time"]:.1f}% slipped past promise</div></div>'
    f'<div class="kpi"><div class="lab">Over {threshold} days</div><div class="val">{k["slow_share"]:.1f}%</div>'
    f'<div class="sub">of shipments in view</div></div>'
    f'<div class="kpi"><div class="lab">Active routes</div><div class="val">{int(k["routes"])}</div>'
    f'<div class="sub">{len(factories)} factories shipping</div></div>'
    f'<div class="kpi"><div class="lab">Gross margin</div><div class="val">{k["margin"]:.1f}%</div>'
    f'<div class="sub">${k["sales"]:,.0f} net sales</div></div>'
    '</div>'
)

tab_route, tab_geo, tab_mode, tab_drill = st.tabs(
    ["Route efficiency", "Geography", "Ship modes", "Drill-down"]
)

# ---------------------------------------------------------------- route tab
with tab_route:
    pool = routes[routes["Shipments"] >= min_vol]
    if pool.empty:
        pool = routes
    fast_keys = set(pool.head(8).index)
    slow_keys = set(pool.tail(8).index)
    items = routes.loc[[i for i in pool.index if i in fast_keys or i in slow_keys]] \
        if len(pool) else routes.iloc[0:0]
    items = items.sort_values("Avg Lead Time", ascending=False)

    left, right = st.columns([1.15, 1], gap="medium")
    with left:
        with st.container(border=True):
            card_head("Fastest and slowest routes", f"{len(pool)} routes · ≥ {min_vol} shipments")
            labels = [f"{i.split(' → ')[0]} → {i.split(' → ')[1]}" for i in items.index]
            colours = [GREEN if i in fast_keys and i not in slow_keys else ACCENT for i in items.index]
            fig = go.Figure(go.Bar(
                x=items["Avg Lead Time"], y=labels, orientation="h",
                marker=dict(color=colours, line=dict(width=0)),
                text=[f"{v:.2f} d" for v in items["Avg Lead Time"]],
                textposition="outside", textfont=dict(size=10, color=INK_2),
                cliponaxis=False,
                hovertemplate="%{y}<br>%{x:.2f} days<extra></extra>",
            ))
            fig.update_xaxes(range=[0, float(items["Avg Lead Time"].max()) * 1.16])
            fig.update_yaxes(showgrid=False, autorange="reversed")
            fig_style(fig, height=32 + 26 * max(len(items), 1))
            fig.update_layout(margin=dict(l=10, r=62, t=8, b=26))
            fig.update_xaxes(title_text="average lead time (days)", title_font=dict(size=10))
            st.plotly_chart(fig, config={"displayModeBar": False}, use_container_width=True)

    with right:
        with st.container(border=True):
            card_head("Volume against lead time", "size = volume · colour = % late")
            fig = go.Figure(go.Scatter(
                x=routes["Shipments"], y=routes["Avg Lead Time"], mode="markers",
                marker=dict(
                    size=5 + 13 * np.sqrt(routes["Shipments"] / routes["Shipments"].max()),
                    color=routes["Delay Rate %"], colorscale=HEAT, cmin=0, cmax=45,
                    line=dict(width=.7, color=PAPER), opacity=.85,
                    colorbar=dict(thickness=8, len=.6, outlinewidth=0,
                                  tickfont=dict(size=9, color=MUTED), title=None),
                ),
                customdata=routes.index.to_numpy().reshape(-1, 1),
                hovertemplate="%{customdata[0]}<br>%{x:.0f} shipments · %{y:.2f} d<extra></extra>",
            ))
            fig.add_hline(y=threshold, line_dash="dot", line_color=MUTED, line_width=1,
                          annotation_text=f"{threshold} d threshold",
                          annotation_position="top left",
                          annotation_font=dict(size=9.5, color=MUTED))
            fig.update_xaxes(type="log", dtick=1, title_text="shipments per route (log scale)",
                             title_font=dict(size=10))
            fig.update_yaxes(title_text="avg days", title_font=dict(size=10))
            fig_style(fig, height=32 + 26 * max(len(items), 1))
            fig.update_layout(margin=dict(l=10, r=8, t=8, b=26))
            st.plotly_chart(fig, config={"displayModeBar": False}, use_container_width=True)

    with st.container(border=True):
        head, seg = st.columns([2.2, 1.4], vertical_alignment="center")
        with head:
            card_head("Route leaderboard", "efficiency is normalised inside this filter")
        with seg:
            band = st.segmented_control("Band", ["Fastest 10", "Slowest 10", "All routes"],
                                        default="Fastest 10", label_visibility="collapsed")
        band = band or "Fastest 10"
        view = pool if band == "All routes" else (
            pool.head(10) if band == "Fastest 10" else pool.tail(10).iloc[::-1])
        rows = []
        for name, r in view.iterrows():
            conf = "High" if r["Shipments"] >= 100 else "Medium" if r["Shipments"] >= 30 else "Low"
            pill = ('<span class="pill bad">slow</span>' if r["Avg Lead Time"] > threshold
                    else f'<span class="pill">{conf}</span>')
            rows.append({
                "Route": name, "Shipments": f"{int(r['Shipments']):,}",
                "Avg d": f"{r['Avg Lead Time']:.2f}",
                "Median": f"{r['Median Lead Time']:.1f}",
                "SD": f"{r['Lead Time SD']:.2f}",
                "% late": f"{r['Delay Rate %']:.1f}%",
                "Efficiency": f"{r['Efficiency Score']:.0f}",
                "Confidence": pill,
            })
        st.html(f'<div class="scroll">' + html_table(
            pd.DataFrame(rows),
            ["Route", "Shipments", "Avg d", "Median", "SD", "% late", "Efficiency", "Confidence"],
        ) + "</div>")

# ---------------------------------------------------------------- geo tab
with tab_geo:
    left, right = st.columns([1.7, 1], gap="medium")
    with left:
        with st.container(border=True):
            head, seg = st.columns([1.05, 1.5], vertical_alignment="center")
            with head:
                card_head("Average lead time by state")
            with seg:
                metric = st.segmented_control("Metric", ["Lead time", "% late", "Volume"],
                                              default="Lead time",
                                              label_visibility="collapsed")
            metric = metric or "Lead time"
            col, scale, unit = {
                "Lead time": ("Avg Lead Time", HEAT, "days"),
                "% late": ("Delay Rate %", HEAT, "% late"),
                "Volume": ("Shipments", [[0, "#e9eef4"], [1, "#1b2430"]], "shipments"),
            }[metric]
            us = states[states["Is US"]]
            solid = us[us["Shipments"] >= 20]
            cmin, cmax = (solid if len(solid) else us)[col].min(), (solid if len(solid) else us)[col].max()
            fig = go.Figure(go.Choropleth(
                locations=us["State Abbr"], z=us[col], locationmode="USA-states",
                colorscale=scale, zmin=cmin, zmax=cmax,
                marker_line_color=PAPER, marker_line_width=.7,
                customdata=np.stack([us.index, us["Shipments"], us["Avg Lead Time"],
                                     us["Delay Rate %"]], axis=-1),
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]:,.0f} shipments"
                              "<br>%{customdata[2]:.2f} d avg · %{customdata[3]:.1f}% late<extra></extra>",
                colorbar=dict(orientation="h", thickness=9, len=.55, y=-.06, x=.5,
                              xanchor="center", outlinewidth=0,
                              tickfont=dict(size=9, color=MUTED)),
            ))
            fig.add_trace(go.Scattergeo(
                lon=[v[1] for v in FACTORY_LL.values()],
                lat=[v[0] for v in FACTORY_LL.values()],
                mode="markers",
                marker=dict(symbol="square", size=10,
                            color=[P.FACTORY_COLORS[n] for n in FACTORY_LL],
                            line=dict(color=PAPER, width=1.4)),
                hovertext=list(FACTORY_LL), hoverinfo="text", showlegend=False,
            ))
            fig.update_geos(scope="usa", bgcolor="rgba(0,0,0,0)", lakecolor="rgba(0,0,0,0)",
                            landcolor="#16202f", subunitcolor="#222c40",
                            fitbounds="locations", showland=False,
                            showsubunits=False, showcountries=False, showcoastlines=False)
            fig_style(fig, height=380)
            fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig, config={"displayModeBar": False}, use_container_width=True)
            chips = "".join(
                f'<span style="display:inline-flex;align-items:center;gap:5px">'
                f'<i style="width:8px;height:8px;border-radius:2px;'
                f'background:{P.FACTORY_COLORS[n]};display:inline-block"></i>{n}</span>'
                for n in FACTORY_LL
            )
            st.html(f'<div style="display:flex;flex-wrap:wrap;gap:14px;font-size:10.5px;'
                    f'color:{MUTED};margin-top:6px">{chips}</div>'
                    f'<div class="sub-h" style="margin-top:4px">Colour spans {cmin:,.1f}–{cmax:,.1f} '
                    f'{unit} across states with 20+ shipments. Squares are the five factories.</div>')

    with right:
        with st.container(border=True):
            card_head("Bottleneck watchlist", "volume × lateness")
            watch = states.copy()
            watch["idx"] = watch["Shipments"] * watch["Delay Rate %"] / 100
            watch = watch.sort_values("idx", ascending=False).head(14)
            rows = [{"State": s, "Shipments": f"{int(r['Shipments']):,}",
                     "Avg d": f"{r['Avg Lead Time']:.2f}",
                     "% late": f"{r['Delay Rate %']:.1f}%"}
                    for s, r in watch.iterrows()]
            st.html(html_table(pd.DataFrame(rows),
                               ["State", "Shipments", "Avg d", "% late"]))

    with st.container(border=True):
        card_head("Factory → region corridors",
                  "average lead time · shipments below · outlined cell is the worst corridor")
        corr = P.corridor_efficiency(df)
        parts = pd.DataFrame(corr.index.str.split(" → ", n=1).tolist(),
                             columns=["Factory", "Region"], index=corr.index)
        corr = pd.concat([corr, parts], axis=1)
        fac_vol = corr.groupby("Factory")["Shipments"].sum().sort_values(ascending=False)
        regions = sorted(corr["Region"].unique())
        solid = corr[corr["Shipments"] >= 100]
        pool_c = solid if len(solid) else corr
        lo, hi = pool_c["Avg Lead Time"].min(), pool_c["Avg Lead Time"].max()
        worst_key = (corr["Shipments"] * corr["Delay Rate %"]).idxmax()

        cells = ['<div class="ch"></div>'] + [f'<div class="ch">{r}</div>' for r in regions]
        for fac in fac_vol.index:
            cells.append(f'<div class="rl">{fac}</div>')
            for rgn in regions:
                key = f"{fac} → {rgn}"
                if key not in corr.index:
                    cells.append('<div class="cell thin"><div class="v">—</div>'
                                 '<div class="n">no shipments</div></div>')
                    continue
                row = corr.loc[key]
                t = (row["Avg Lead Time"] - lo) / (hi - lo) if hi > lo else 0.5
                rgb = heat_rgb(t)
                classes = "cell" + (" thin" if row["Shipments"] < 100 else "") \
                    + (" worst" if key == worst_key else "")
                cells.append(
                    f'<div class="{classes}" style="background:rgba({rgb},.32)">'
                    f'<div class="v">{row["Avg Lead Time"]:.2f}<i> d</i></div>'
                    f'<div class="n">{int(row["Shipments"]):,} shipments · '
                    f'{row["Delay Rate %"]:.1f}% late</div></div>'
                )
        st.html(f'<div class="corr">{"".join(cells)}</div>')
        w = corr.loc[worst_key]
        st.html(f'<div class="sub-h" style="margin-top:9px">Worst corridor: '
                f'<b style="color:{INK}">{worst_key}</b> — {w["Avg Lead Time"]:.2f} days across '
                f'{int(w["Shipments"]):,} shipments, {w["Delay Rate %"]:.1f}% of them late. '
                f'Faded cells carry fewer than 100 shipments and are too thin to rank.</div>')

# ---------------------------------------------------------------- modes tab
with tab_mode:
    order = [m for m in ["Same Day", "First Class", "Second Class", "Standard Class"]
             if m in modes.index]
    mm = modes.reindex(order)
    cards = "".join(
        f'<div class="modecard" style="border-left:3px solid {MODE_COLORS[m]}">'
        f'<div class="n">{m}</div>'
        f'<div class="v">{r["Avg Lead Time"]:.2f}<span> d</span></div>'
        f'<div class="s">{int(r["Shipments"]):,} shipments · {r["Share %"]:.1f}% of volume</div>'
        f'<div class="l" style="color:{ACCENT if r["Delay Rate %"] > 15 else MUTED}">'
        f'{r["Delay Rate %"]:.1f}% late</div></div>'
        for m, r in mm.iterrows()
    )
    with st.container(border=True):
        card_head("Ship mode performance",
                  "promise: Same Day 1 d · First 3 d · Second 4 d · Standard 7 d")
        st.html(f'<div class="modegrid">{cards}</div>')

    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(border=True):
            card_head("Average lead time", "days, with volume")
            fig = go.Figure(go.Bar(
                x=mm.index, y=mm["Avg Lead Time"],
                marker=dict(color=[MODE_COLORS[m] for m in mm.index], line=dict(width=0)),
                text=[f"{v:.2f}" for v in mm["Avg Lead Time"]],
                textposition="outside", textfont=dict(size=11, color=INK),
                customdata=mm["Shipments"],
                hovertemplate="%{x}<br>%{y:.2f} days · %{customdata:,.0f} shipments<extra></extra>",
                width=.5,
            ))
            fig_style(fig, height=290)
            fig.update_yaxes(range=[0, mm["Avg Lead Time"].max() * 1.35],
                             title_text="days", title_font=dict(size=10))
            st.plotly_chart(fig, config={"displayModeBar": False}, use_container_width=True)

    with b:
        with st.container(border=True):
            card_head("Slippage against each promise", "% of shipments late")
            fig = go.Figure(go.Bar(
                x=mm.index, y=mm["Delay Rate %"],
                marker=dict(color=[MODE_COLORS[m] for m in mm.index], line=dict(width=0)),
                text=[f"{v:.1f}%" for v in mm["Delay Rate %"]],
                textposition="outside", textfont=dict(size=11, color=INK),
                hovertemplate="%{x}<br>%{y:.1f}% late<extra></extra>", width=.5,
            ))
            fig.add_hline(y=100 - k["on_time"], line_dash="dot", line_color=MUTED, line_width=1,
                          annotation_text=f"network {100 - k['on_time']:.1f}%",
                          annotation_position="top right",
                          annotation_font=dict(size=9, color=MUTED))
            fig_style(fig, height=290)
            fig.update_yaxes(range=[0, max(mm["Delay Rate %"].max() * 1.3, 1)],
                             title_text="% late", title_font=dict(size=10))
            st.plotly_chart(fig, config={"displayModeBar": False}, use_container_width=True)

    with st.container(border=True):
        card_head("Cost–time trade-off",
                  "manufacturing cost and gross profit per unit, against lead time")
        rows = [{
            "Ship mode": m, "Shipments": f"{int(r['Shipments']):,}",
            "Share": f"{r['Share %']:.1f}%", "Avg d": f"{r['Avg Lead Time']:.2f}",
            "P90 d": f"{r['P90 Lead Time']:.1f}", "% late": f"{r['Delay Rate %']:.1f}%",
            "Cost / unit": f"${r['Cost / Unit']:.2f}",
            "Profit / unit": f"${r['Profit / Unit']:.2f}",
            "Margin": f"{r['Margin %']:.1f}%",
        } for m, r in mm.iterrows()]
        st.html(html_table(pd.DataFrame(rows),
                           ["Ship mode", "Shipments", "Share", "Avg d", "P90 d", "% late",
                            "Cost / unit", "Profit / unit", "Margin"]))

# ---------------------------------------------------------------- drill tab
with tab_drill:
    route_keys = routes.sort_values("Shipments", ascending=False).index.tolist()
    with st.container(border=True):
        head, pick = st.columns([1, 1.6])
        with head:
            card_head("Route drill-down")
        with pick:
            picked = st.selectbox("Route", route_keys, label_visibility="collapsed")
        r = routes.loc[picked]
        st.html(
            '<div class="kgrid">'
            f'<div class="kbox"><div class="n">Shipments</div><div class="v">{int(r["Shipments"]):,}</div><div class="s">&nbsp;</div></div>'
            f'<div class="kbox"><div class="n">Avg lead</div><div class="v">{r["Avg Lead Time"]:.2f} d</div>'
            f'<div class="s">median {r["Median Lead Time"]:.1f} d</div></div>'
            f'<div class="kbox"><div class="n">Variability</div><div class="v">{r["Lead Time SD"]:.2f} d</div>'
            f'<div class="s">std deviation</div></div>'
            f'<div class="kbox"><div class="n">Late vs promise</div><div class="v">{r["Delay Rate %"]:.1f}%</div>'
            f'<div class="s">{"above threshold" if r["Avg Lead Time"] > threshold else "within threshold"}</div></div>'
            f'<div class="kbox"><div class="n">Efficiency</div><div class="v">{r["Efficiency Score"]:.0f}/100</div>'
            f'<div class="s">vs routes in view</div></div>'
            '</div>'
        )
        st_name = picked.split(" → ")[1]
        st_row = states.loc[st_name] if st_name in states.index else None
        if st_row is not None:
            gap = r["Avg Lead Time"] - st_row["Avg Lead Time"]
            st.html(
                f'<div style="font-size:11px;color:{MUTED};margin:6px 0 0 2px">'
                f'{st_name} across all factories: {int(st_row["Shipments"]):,} shipments, '
                f'{st_row["Avg Lead Time"]:.2f} days, {st_row["Delay Rate %"]:.1f}% late. '
                f'This route runs {abs(gap):.2f} days '
                f'{"above" if gap > 0 else "below"} that state average.</div>'
            )

    rd = df[df["Route (Factory → State)"] == picked].sort_values("Order Date")
    last = rd.tail(30).copy()
    last["label"] = [f"{o.split('-')[2]}-{o.split('-')[4]}" if len(o.split("-")) >= 6
                     else o[-10:] for o in last["Order ID"]]

    with st.container(border=True):
        card_head("Order-level shipment timeline", f"last {len(last)} orders on {picked}")
        fig = go.Figure(go.Bar(
            x=last["Lead Time"], y=last["label"], orientation="h",
            base=(last["Order Date"] - pd.Timestamp("2024-01-01")).dt.days,
            marker=dict(color=[MODE_COLORS[m] for m in last["Ship Mode"]], line=dict(width=0)),
            customdata=np.stack([last["Order ID"], last["Product Name"], last["Ship Mode"]], axis=-1),
            hovertemplate="%{customdata[0]}<br>%{customdata[1]}<br>%{customdata[2]} · "
                          "%{x:.0f} d<extra></extra>",
            width=.55,
        ))
        span0 = (last["Order Date"].min() - pd.Timestamp("2024-01-01 12:00")).days
        span1 = (last["Ship Date Clean"].max() - pd.Timestamp("2024-01-01 12:00")).days + 1
        ticks = list(range(span0, span1 + 1, max(1, (span1 - span0) // 6)))
        fig.update_xaxes(
            tickvals=ticks,
            ticktext=[(pd.Timestamp("2024-01-01") + pd.Timedelta(days=d)).strftime("%d %b") for d in ticks],
            range=[span0, span1],
        )
        fig.update_yaxes(showgrid=False, autorange="reversed", tickfont=dict(size=9))
        fig_style(fig, height=140 + 20 * max(len(last), 1), legend=False)
        fig.update_layout(margin=dict(l=10, r=8, t=14, b=24))
        st.plotly_chart(fig, config={"displayModeBar": False}, use_container_width=True)
        used = [m for m in ["Same Day", "First Class", "Second Class", "Standard Class"]
                if m in set(last["Ship Mode"])]
        chips = "".join(
            f'<span style="display:inline-flex;align-items:center;gap:5px;margin-left:14px">'
            f'<i style="width:9px;height:9px;border-radius:2px;background:{MODE_COLORS[m]};'
            f'display:inline-block"></i>{m}</span>' for m in used
        )
        st.html(f'<div style="display:flex;justify-content:flex-end;font-size:10px;'
                f'color:{MUTED};margin:-6px 0 2px">{chips}</div>')

    with st.container(border=True):
        card_head("Order records", f"{len(rd):,} orders on this route")
        rec = rd.tail(40).iloc[::-1]
        rows = [{
            "Order": o, "Ordered": d.strftime("%d %b %Y"), "Shipped": s.strftime("%d %b %Y"),
            "Mode": m, "Product": p, "City": c, "Days": str(t),
        } for o, d, s, m, p, c, t in zip(rec["Order ID"], rec["Order Date"],
                                         rec["Ship Date Clean"], rec["Ship Mode"],
                                         rec["Product Name"], rec["City"], rec["Lead Time"])]
        st.html(f'<div class="scroll">' + html_table(
            pd.DataFrame(rows),
            ["Order", "Ordered", "Shipped", "Mode", "Product", "City", "Days"]) + "</div>")
