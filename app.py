"""US Population Dashboard — Streamlit dashboard lab, adapted from Data Professor.

Uses Pandas for wrangling, Plotly for a US choropleth, Altair for a heatmap,
and Streamlit for interactive filters, metrics, and tabular exploration.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import altair as alt
import pandas as pd
import plotly.express as px
import streamlit as st

from analysis_utils import clean_population_data, compact, year_change

st.set_page_config(page_title="US Population Dashboard | Ain Athirah", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

HERE = Path(__file__).resolve().parent
FULL_DATA = HERE / "data" / "us-population-2010-2019-reshaped.csv"
SAMPLE_DATA = HERE / "data" / "sample_5_states.csv"
SOURCE_URL = "https://raw.githubusercontent.com/dataprofessor/population-dashboard/master/data/us-population-2010-2019-reshaped.csv"

st.markdown("""<style>
.block-container {padding-top: 2rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {border:1px solid rgba(130,145,160,.24); padding:1rem; border-radius:13px;}
.small-note {font-size:.82rem;opacity:.8}
</style>""", unsafe_allow_html=True)


@st.cache_data(ttl=3600, show_spinner=False)
def load_population():
    """Prefer a bundled full CSV; otherwise try the source, then a labelled demo subset."""
    if FULL_DATA.exists():
        return clean_population_data(pd.read_csv(FULL_DATA)), "full-local", ""
    try:
        req = Request(SOURCE_URL, headers={"User-Agent": "Streamlit-Dashboard-Lab/1.0"})
        with urlopen(req, timeout=12) as response:
            payload = response.read()
        result = clean_population_data(pd.read_csv(BytesIO(payload)))
        if len(result) < 500:
            raise ValueError("Unexpectedly short source dataset")
        return result, "full-online", ""
    except Exception as err:
        return clean_population_data(pd.read_csv(SAMPLE_DATA)), "sample", str(err)


with st.sidebar:
    st.title("📊 US Population")
    st.caption("Interactive Dashboard Lab")
    st.divider()
    with st.spinner("Loading population data…"):
        data, data_mode, load_error = load_population()
    years = sorted(data.year.unique().tolist())
    selected_year = st.select_slider("Choose year", options=years, value=max(years))
    color_theme = st.selectbox("Chart colour palette", ["blues", "viridis", "greens", "cividis", "plasma", "inferno", "magma", "turbo"], index=0)
    change_threshold = st.slider("Significant annual change (people)", min_value=10000, max_value=200000, step=10000, value=50000)
    available_states = sorted(data.states.unique().tolist())
    default_states = [name for name in ["California", "Texas", "New York"] if name in available_states]
    focus_states = st.multiselect("Compare population trends", available_states, default=default_states)
    st.divider()
    st.caption("**Prepared by**")
    st.write("Nur Ain Athirah Binti Mohd Hanafi")
    st.caption("M152520013 · MAXD 5213")
    if st.button("↻ Refresh source data", use_container_width=True):
        load_population.clear()
        st.rerun()

st.title("US Population Dashboard")
st.caption("Explore changes in US state and territory populations, 2010–2019 · Built with Pandas, Altair, Plotly & Streamlit")
if data_mode == "sample":
    st.warning("**Offline preview:** The full dataset could not be downloaded. Displaying a verified 5-state sample (2010–2019). For final submission, add the full CSV to the `data/` folder; see README.md. Dashboard figures below are for these five states only.")
    with st.expander("Why is the full dataset unavailable?"):
        st.code(load_error or "Network connection unavailable")
elif data_mode == "full-online":
    st.caption("Data: Source tutorial's U.S. Census-based 2010–2019 table, loaded from the Data Professor project.")
else:
    st.caption("Data: Full 2010–2019 U.S. population dataset bundled with this app.")

current = data[data.year == selected_year].copy()
change_df = year_change(data, selected_year)
valid_changes = change_df.dropna(subset=["change"])
previous_exists = not valid_changes.empty

total_population = int(current.population.sum())
leading_row = current.loc[current.population.idxmax()]
net_change = int(valid_changes.change.sum()) if previous_exists else None

m1, m2, m3, m4 = st.columns(4, gap="medium")
m1.metric("Population represented", compact(total_population), help="Sum of the jurisdictions included in the dataset; Puerto Rico and Washington, DC may be included.")
m2.metric("Jurisdictions included", f"{current.states_code.nunique():,}")
m3.metric("Largest population", leading_row.states, compact(int(leading_row.population)))
m4.metric("Year-over-year change", compact(net_change) if previous_exists else "N/A", help="Year-on-year population change, NOT net migration. Births, deaths and migration contribute to population change.")

left, middle, right = st.columns([1.4, 3.5, 1.6], gap="medium")
with left:
    st.subheader("Largest changes")
    if previous_exists:
        gain = valid_changes.iloc[0]
        loss = valid_changes.iloc[-1]
        st.metric("Largest increase", gain.states, f"+{int(gain.change):,}" if gain.change >= 0 else f"{int(gain.change):,}")
        st.metric("Largest decrease", loss.states, f"{int(loss.change):+,}")
        st.subheader("Change categories")
        increases = int((valid_changes.change > change_threshold).sum())
        decreases = int((valid_changes.change < -change_threshold).sum())
        count = len(valid_changes)
        donut_data = pd.DataFrame({"Category": [f"Increase > {change_threshold:,}", f"Decrease < −{change_threshold:,}", "Other"], "States": [increases, decreases, count-increases-decreases]})
        chart = alt.Chart(donut_data).mark_arc(innerRadius=42).encode(theta=alt.Theta("States:Q"), color=alt.Color("Category:N", scale=alt.Scale(range=["#35a889", "#df6b7b", "#9aa8b3"])), tooltip=["Category:N", "States:Q"]).properties(height=225)
        st.altair_chart(chart, use_container_width=True)
        st.caption(f"{increases} above +{change_threshold:,} · {decreases} below −{change_threshold:,}.")
    else:
        st.info("2010 is the first year, so the previous-year comparison is unavailable.")
with middle:
    st.subheader(f"Population distribution · {selected_year}")
    tab_map, tab_rank = st.tabs(["🗺️ US map", "📊 Ranking"])
    with tab_map:
        map_data = current[current.states_code != "PR"]
        fig = px.choropleth(map_data, locations="states_code", locationmode="USA-states", color="population", hover_name="states", scope="usa", color_continuous_scale=color_theme, labels={"population": "Population"}, custom_data=["states_code"])
        fig.update_layout(margin=dict(l=0,r=0,t=0,b=0), height=355, coloraxis_colorbar=dict(title="Residents", len=.8), geo=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Puerto Rico is excluded from the state-map geometry; it remains in the data table where applicable.")
    with tab_rank:
        top = current.nlargest(15, "population").sort_values("population")
        bar = alt.Chart(top).mark_bar(cornerRadiusEnd=5).encode(x=alt.X("population:Q", title="Residents"), y=alt.Y("states:N", sort="-x", title=None), tooltip=["states:N", alt.Tooltip("population:Q", format=",")], color=alt.value("#65a7f7")).properties(height=355)
        st.altair_chart(bar, use_container_width=True)
    st.subheader("Population heatmap · 2010–2019")
    heat = alt.Chart(data).mark_rect().encode(x=alt.X("states:N", title=None, sort=available_states, axis=alt.Axis(labelAngle=-65,labelLimit=85)), y=alt.Y("year:O", title=None), color=alt.Color("population:Q", scale=alt.Scale(scheme=color_theme), legend=alt.Legend(title="Residents")), tooltip=["states:N", "year:O", alt.Tooltip("population:Q", format=",")]).properties(height=245)
    st.altair_chart(heat, use_container_width=True)
with right:
    st.subheader(f"Top jurisdictions · {selected_year}")
    sorted_current = current.sort_values("population", ascending=False)
    st.dataframe(sorted_current[["states", "population"]], column_config={"states": st.column_config.TextColumn("Jurisdiction"), "population": st.column_config.ProgressColumn("Population", min_value=0, max_value=int(current.population.max()), format="%d")}, hide_index=True, height=445, use_container_width=True)
    with st.expander("About & methodology", expanded=True):
        st.markdown("""Data source: [U.S. Census Bureau](https://www.census.gov/data/datasets/time-series/demo/popest/2010s-state-total.html), via the [original dashboard project](https://github.com/dataprofessor/population-dashboard).

**Population change is not a measure of migration alone**: births and deaths also affect the change. This app labels the measure accordingly.

The source includes the 50 states plus DC and Puerto Rico; Plotly's USA state map does not show Puerto Rico.""")

st.divider()
st.subheader("State-by-state population trends")
if focus_states:
    selected_trends = data[data.states.isin(focus_states)]
    line = alt.Chart(selected_trends).mark_line(point=True).encode(x=alt.X("year:O", title="Year"), y=alt.Y("population:Q", title="Population (people)", scale=alt.Scale(zero=False)), color=alt.Color("states:N", title="Jurisdiction"), tooltip=["states:N", "year:O", alt.Tooltip("population:Q", format=",")]).properties(height=310)
    st.altair_chart(line, use_container_width=True)
else:
    st.info("Select at least one jurisdiction in the sidebar to display trends.")

st.subheader("Explore and download the selected year's data")
show = change_df[["states", "states_code", "year", "population", "previous_population", "change", "change_pct"]].sort_values("population",ascending=False)
st.dataframe(show, hide_index=True, use_container_width=True, column_config={"population": st.column_config.NumberColumn("Population", format="%d"), "previous_population": st.column_config.NumberColumn("Previous year", format="%d"), "change": st.column_config.NumberColumn("Change", format="%d"), "change_pct": st.column_config.NumberColumn("Change %", format="%.2f%%")})
st.download_button("⬇ Download selected-year CSV", data=show.to_csv(index=False).encode("utf-8"), file_name=f"us_population_{selected_year}.csv", mime="text/csv")
st.caption("For academic lab use. This dashboard is an adapted implementation of the Data Professor/Streamlit US Population Dashboard tutorial.")
