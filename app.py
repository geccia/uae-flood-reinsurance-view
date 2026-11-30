"""Gulf Non-Life Markets and the April 2024 UAE Flood: a Reinsurance View.

Run locally with:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from scenario import MARKET_LOSS_USD_M, apply_programme

DATA = Path(__file__).parent / "data" / "processed" / "market.csv"
RED, GREY, DARK, LIGHT = "#c0392b", "#7f8c8d", "#2c3e50", "#d5dbdb"
SHORT = {
    "Fire": "Fire",
    "Motor & Transportation": "Motor",
    "Engineering, Construction & Energy": "Engineering",
    "Marine & Aviation": "Marine",
    "Total Property & Liability": "Total P&L",
}

st.set_page_config(page_title="UAE Flood: a Reinsurance View", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv(DATA)


df = load_data()
uae = df[df.country == "UAE"]


def value(line, metric, year=2024):
    row = uae[(uae.line == line) & (uae.metric == metric) & (uae.year == year)]
    return float(row["value"].iloc[0])


def usd(line, year):
    row = uae[(uae.line == line) & (uae.metric == "GWP") & (uae.year == year)]
    return float(row["usd_mln"].iloc[0])


st.title("The April 2024 UAE flood: a reinsurance view")
st.caption(
    "Public data only: Central Bank of the UAE (CBUAE) insurance statistics 2024, "
    "Gallagher Re event estimate. Student project, not investment or underwriting advice."
)

tab_market, tab_scenario, tab_sources = st.tabs(["1. Market", "2. Flood scenario", "Sources & limits"])

# ---------------------------------------------------------------- 1. Market
with tab_market:
    gwp24, gwp23 = usd("Total All Lines", 2024), usd("Total All Lines", 2023)
    c1, c2, c3 = st.columns(3)
    c1.metric("UAE gross written premium 2024", f"USD {gwp24 / 1000:.1f}bn",
              f"{(gwp24 / gwp23 - 1) * 100:+.0f}% vs 2023")
    c2.metric("Fire gross loss ratio 2024 (incurred)", f"{value('Fire', 'Gross LR incurred'):.0f}%")
    c3.metric("Fire net loss ratio 2024 (incurred)", f"{value('Fire', 'Net LR incurred'):.0f}%",
              f"{value('Fire', 'Net LR incurred') - value('Fire', 'Gross LR incurred'):.0f} pts after reinsurance",
              delta_color="off")

    st.subheader("Reinsurance absorbed most of the flood losses")
    lr = uae[(uae.year == 2024) & uae.line.isin(SHORT)
             & uae.metric.isin(["Gross LR incurred", "Net LR incurred"])].copy()
    lr["line"] = lr.line.map(SHORT)
    lr["metric"] = lr.metric.map({"Gross LR incurred": "Gross (before reinsurance)",
                                  "Net LR incurred": "Net (after reinsurance)"})
    fig = px.bar(lr, y="line", x="value", color="metric", barmode="group", orientation="h",
                 text="value", category_orders={"line": list(SHORT.values())},
                 color_discrete_sequence=[RED, GREY],
                 labels={"value": "Incurred loss ratio 2024 (%)", "line": "", "metric": ""})
    fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
    fig.add_vline(x=100, line_dash="dot", line_color="black", line_width=1.5, layer="below")
    fig.update_xaxes(range=[0, 230])
    fig.update_layout(template="simple_white", height=420, legend=dict(orientation="h", y=-0.2),
                      margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Dotted line: 100% = claims equal to premiums. Net loss ratios are on net premiums, "
               "so the gap is not exactly the share ceded. Source: CBUAE 2024, tables 14A and 15A.")

    st.subheader("Property premiums grew fast in 2024")
    gwp = uae[(uae.metric == "GWP") & uae.line.isin(SHORT) & (uae.line != "Total Property & Liability")].copy()
    gwp["line"] = gwp.line.map(SHORT)
    gwp["year"] = gwp.year.astype(str)
    fig2 = px.bar(gwp, y="line", x="usd_mln", color="year", barmode="group", orientation="h",
                  text="usd_mln", category_orders={"line": ["Fire", "Motor", "Engineering", "Marine"],
                                                   "year": ["2023", "2024"]},
                  color_discrete_sequence=[LIGHT, DARK],
                  labels={"usd_mln": "Gross written premium (USD m)", "line": "", "year": ""})
    fig2.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig2.update_layout(template="simple_white", height=380, legend=dict(orientation="h", y=-0.2),
                       margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig2, width="stretch")
    st.caption("Converted at the fixed peg of AED 3.6725 per USD. Source: CBUAE 2024, table 2A.")

# ------------------------------------------------------- 2. Flood scenario
with tab_scenario:
    st.subheader("Who pays for the flood? An illustrative insurer and cat XL programme")
    st.warning("The market loss is a public broker estimate. The insurer's market share and the "
               "reinsurance programme are assumptions: change them with the controls on the left.")

    left, right = st.columns([1, 2])
    with left:
        scenario = st.radio("UAE property market loss (Gallagher Re range)",
                            list(MARKET_LOSS_USD_M), index=1, horizontal=True)
        share = st.slider("Insurer's market share (%)", 1.0, 10.0, 5.0, 0.5) / 100
        retention = st.slider("Retention (USD m)", 5, 50, 15, 5)
        l1 = st.slider("Layer 1 limit (USD m)", 5, 100, 15, 5)
        l2 = st.slider("Layer 2 limit (USD m)", 5, 150, 30, 5)
        l3 = st.slider("Layer 3 limit (USD m)", 5, 200, 60, 5)

    programme = [("Layer 1", retention, l1),
                 ("Layer 2", retention + l1, l2),
                 ("Layer 3", retention + l1 + l2, l3)]
    market_loss = MARKET_LOSS_USD_M[scenario]
    r = apply_programme(market_loss * share, programme)
    top = retention + l1 + l2 + l3

    with right:
        k1, k2, k3 = st.columns(3)
        k1.metric("Insurer's gross loss", f"USD {r['Gross loss']:.0f}m")
        k2.metric("Kept by the insurer", f"USD {r['Net retained']:.0f}m")
        k3.metric("Paid by reinsurers", f"{r['Ceded %']:.0f}%")

        parts = pd.DataFrame({"Bearer": ["Kept by insurer", "Layer 1", "Layer 2", "Layer 3"],
                              "USD m": [r["Net retained"], r["Layer 1"], r["Layer 2"], r["Layer 3"]]})
        fig3 = px.bar(parts, x="USD m", y=["Loss"] * 4, color="Bearer", orientation="h", text="USD m",
                      color_discrete_sequence=[RED, LIGHT, GREY, DARK])
        fig3.update_traces(texttemplate="%{text:.0f}", textposition="inside")
        fig3.update_layout(template="simple_white", height=200, yaxis_title="", legend_title_text="",
                           legend=dict(orientation="h", y=-0.5), margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig3, width="stretch")

        table = pd.DataFrame([{"Layer": name, "Cover (USD m)": f"{lim} xs {att}",
                               "Recovery (USD m)": round(r[name], 1),
                               "Used (%)": round(r[name] / lim * 100)} for name, att, lim in programme])
        st.dataframe(table, hide_index=True, width="stretch")
        if r["Gross loss"] > top:
            st.error(f"The loss exceeds the top of the programme (USD {top}m): "
                     f"USD {r['Gross loss'] - top:.0f}m falls back on the insurer.")
        st.caption("This splits one event loss between the insurer and its reinsurers. "
                   "It is not a price: pricing a layer needs the full loss distribution from a cat model.")

# --------------------------------------------------------- Sources & limits
with tab_sources:
    st.markdown("""
**Sources**
- Central Bank of the UAE, *Annual Statistical Report for the Insurance Sector 2024*: tables 2A (premiums), 14A (gross loss ratios), 15A (net loss ratios).
- Saudi Insurance Authority, *Saudi Insurance Market Report 2025*.
- Gallagher Re, *Arabian Gulf floods* event response, June 2024: UAE property insured loss USD 1.8-2.3bn.
- World Bank, GDP (current USD), for insurance penetration.

**Assumptions and limits**
- Market share and reinsurance programme are illustrative, not data about any real company.
- Loss ratios by line are available for 2024 only in the CBUAE 2024 report.
- The scenario applies one event; it ignores reinstatements, other events in the year and per-risk covers.
""")
    st.download_button("Download the data (CSV)", df.to_csv(index=False), "market.csv", "text/csv")
