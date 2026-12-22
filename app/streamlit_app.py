from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "clean_delivered_orders.csv"

st.title("Zippto Night Owl | Unit Economics & Experiment Dashboard")
st.caption("Zippto Night Owl v1.1 · timestamps normalized to IST")

if not DATA.exists():
    st.warning("The cleaned dataset is not present yet.")
    st.markdown("1. Download and extract the assignment ZIP into `data/raw/`.\n2. Run `python scripts/run_analysis.py`.\n3. Restart this dashboard.")
    st.code("pip install -r requirements.txt\npython scripts/run_analysis.py\nstreamlit run app/streamlit_app.py", language="bash")
    st.stop()

df = pd.read_csv(DATA, parse_dates=["created_at_ist"])
df["week"] = pd.to_datetime(df["created_at_ist"]).dt.to_period("W").astype(str)
df["hour_band"] = df["hour_band"].fillna("Day")

st.sidebar.header("Filters")
cities = ["All"] + sorted(df.city.dropna().unique().tolist())
city = st.sidebar.selectbox("City", cities)
bands = ["All", "Night", "Day"]
band = st.sidebar.selectbox("Hour band", bands)
weeks = ["All"] + sorted(df.week.dropna().unique().tolist())
week = st.sidebar.selectbox("Week", weeks)
groups = ["All"] + sorted(df.experiment_group.dropna().unique().tolist())
group = st.sidebar.selectbox("Experiment group", groups)

x = df.copy()
if city != "All": x = x[x.city == city]
if band != "All": x = x[x.hour_band == band]
if week != "All": x = x[x.week == week]
if group != "All": x = x[x.experiment_group == group]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Orders", f"{len(x):,}")
c2.metric("GMV", f"₹{x.gmv.sum():,.0f}")
c3.metric("AOV", f"₹{x.gmv.mean():,.2f}" if len(x) else "—")
c4.metric("On-time", f"{(x.delivered_minutes <= x.promised_minutes).mean()*100:.1f}%" if len(x) else "—")

st.subheader("Order trend")
st.line_chart(x.groupby("week").size().rename("Orders"))
st.subheader("City / hour drill-down")
if len(x):
    detail = x.groupby(["city", "hour_band"]).agg(
        orders=("order_id", "count"), gmv=("gmv", "sum"), aov=("gmv", "mean"),
        on_time_pct=("delivered_minutes", lambda s: (s <= x.loc[s.index, "promised_minutes"]).mean()*100)
    ).reset_index()
    st.dataframe(detail, use_container_width=True)
st.subheader("Filtered order detail")
st.dataframe(x[["order_id", "created_at_ist", "city", "hour", "gmv", "discount",
                "delivery_fee", "experiment_group"]].head(1000), use_container_width=True)
