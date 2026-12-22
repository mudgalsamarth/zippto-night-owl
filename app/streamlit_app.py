from pathlib import Path
import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", page_icon="🦉", layout="wide")
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

st.title("Zippto Night Owl | Night Operations Dashboard")
st.caption("Zippto Night Owl v1.1 · verified analysis outputs · financial values in INR")

with open(OUT / "analysis_summary.json", encoding="utf-8") as f:
    summary = json.load(f)
city_cm = pd.read_csv(OUT / "night_cm_by_city.csv")
city_gmv = pd.read_csv(OUT / "net_gmv_by_city.csv")
weekly = pd.read_csv(OUT / "weekly_experiment_lift.csv")

st.sidebar.header("Dashboard filters")
hour_band = st.sidebar.selectbox("Operating window", ["Night (00:00–03:59 IST)", "Day"])
city_options = ["All cities"] + sorted(city_cm["city"].tolist())
selected_city = st.sidebar.selectbox("City", city_options)
week_options = ["All weeks"] + weekly["created_at_ist"].tolist()
selected_week = st.sidebar.selectbox("Experiment week", week_options)
experiment_group = st.sidebar.selectbox("Experiment group", ["Both groups", "Free delivery", "Control"])

night = hour_band.startswith("Night")
orders = summary["night_orders_since_launch"] if night else summary["delivered_since_launch"] - summary["night_orders_since_launch"]
aov = summary["night_aov_inr"] if night else summary["day_aov_inr"]
cm_order = summary["night_cm_per_order_inr"] if night else summary["day_cm_per_order_inr"]
on_time = summary["night_on_time_pct"] if night else summary["day_on_time_pct"]
repeat = summary["night_repeat_rate_pct"] if night else None

st.subheader("Operating performance")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered orders", f"{orders:,.0f}")
c2.metric("Average order value", f"₹{aov:,.2f}")
c3.metric("Contribution margin / order", f"₹{cm_order:,.2f}")
c4.metric("On-time delivery", f"{on_time:.2f}%")
if repeat is not None:
    st.caption(f"Night repeat-customer rate: {repeat:.2f}% · Night share of since-launch orders: {summary['night_share_pct']:.2f}%")
else:
    st.caption("Day repeat-customer rate was not included in the verified summary output.")

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Night contribution margin by city")
    city_view = city_cm if selected_city == "All cities" else city_cm[city_cm.city == selected_city]
    st.dataframe(city_view[["city", "night_orders", "variable_cm_inr", "fixed_cost_inr", "total_cm_inr", "cm_per_order_inr"]].rename(columns={
        "city":"City", "night_orders":"Night orders", "variable_cm_inr":"Variable CM (₹)",
        "fixed_cost_inr":"Fixed cost (₹)", "total_cm_inr":"Fully loaded CM (₹)", "cm_per_order_inr":"CM / order (₹)"
    }), use_container_width=True, hide_index=True)
    st.bar_chart(city_view.set_index("city")["cm_per_order_inr"])
with right:
    st.subheader("Net GMV by city")
    gmv_view = city_gmv if selected_city == "All cities" else city_gmv[city_gmv.city == selected_city]
    st.bar_chart(gmv_view.set_index("city")["net_gmv"])
    st.dataframe(gmv_view.rename(columns={"city":"City", "delivered_gmv":"Delivered GMV (₹)", "refund_gmv":"Refund GMV (₹)", "net_gmv":"Net GMV (₹)"}), use_container_width=True, hide_index=True)

st.divider()
st.subheader("Free-delivery experiment · weekly trend")
exp = weekly if selected_week == "All weeks" else weekly[weekly.created_at_ist == selected_week]
if experiment_group == "Free delivery":
    st.bar_chart(exp.set_index("created_at_ist")["free_delivery"])
elif experiment_group == "Control":
    st.bar_chart(exp.set_index("created_at_ist")["control"])
else:
    st.line_chart(exp.set_index("created_at_ist")[["control", "free_delivery"]])
st.dataframe(exp.rename(columns={"created_at_ist":"Week", "control":"Control night orders", "free_delivery":"Free-delivery night orders", "lift_pct":"Frequency lift (%)"}), use_container_width=True, hide_index=True)

st.info(
    f"Experiment result: {summary['free_delivery_lift_pct']:.2f}% higher night-order frequency for free delivery "
    f"(p={summary['experiment_frequency_p_value']:.2e}); weekly lift fades toward the end of the test. "
    "Frequency lift is not proof of incremental profit."
)
st.caption(
    "Method note: the public dashboard uses compact, precomputed verified aggregates so the original customer/order-level "
    "dataset does not need to be published. Night fully loaded CM includes night-store fixed costs; day CM/order is variable CM/order."
)

# Optional local deep-dive when the source dataset is available (not required for the hosted dashboard).
detail_path = ROOT / "data" / "processed" / "clean_delivered_orders.csv"
if detail_path.exists():
    with st.expander("Open local order-level drill-down (available when source data is present)"):
        detail = pd.read_csv(detail_path, usecols=["order_id", "created_at_ist", "city", "hour", "gmv", "discount", "delivery_fee", "experiment_group"])
        st.dataframe(detail.head(1000), use_container_width=True)
