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

# Normalize column names and create readable week labels from the actual output schema.
weekly["week_label"] = weekly["week"].apply(lambda value: f"Week {int(value)}")
city_options = ["All cities"] + sorted(city_cm["city"].dropna().unique().tolist())
week_options = ["All weeks"] + weekly["week_label"].tolist()

st.sidebar.header("Dashboard filters")
hour_band = st.sidebar.selectbox("Operating window", ["Night (00:00–03:59 IST)", "Day"])
selected_city = st.sidebar.selectbox("City", city_options)
selected_week = st.sidebar.selectbox("Experiment week", week_options)
experiment_group = st.sidebar.selectbox("Experiment group", ["Both groups", "Free delivery", "Control"])

is_night = hour_band.startswith("Night")
orders = summary["since_launch_night_orders"] if is_night else (
    summary["since_launch_delivered_orders"] - summary["since_launch_night_orders"]
)
aov = summary["night_aov_inr"] if is_night else summary["day_aov_inr"]
cm_order = (
    summary["night_contribution_margin_per_order_inr"]
    if is_night else summary["day_contribution_margin_per_order_inr"]
)
on_time = summary["night_on_time_pct"] if is_night else summary["day_on_time_pct"]
repeat = summary["night_repeat_rate_pct"] if is_night else None

st.subheader("Operating performance")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered orders", f"{orders:,.0f}")
c2.metric("Average order value", f"₹{aov:,.2f}")
c3.metric("Contribution margin / order", f"₹{cm_order:,.2f}")
c4.metric("On-time delivery", f"{on_time:.2f}%")
if repeat is not None:
    st.caption(
        f"Night repeat-customer rate: {repeat:.2f}% · "
        f"Night share of since-launch orders: {summary['night_share_pct']:.2f}%"
    )
else:
    st.caption("Day repeat-customer rate is not available in the verified summary output.")

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Night contribution margin by city")
    city_view = city_cm if selected_city == "All cities" else city_cm[city_cm["city"] == selected_city]
    cm_display = city_view[[
        "city", "night_orders", "variable_cm_inr", "fixed_store_cost_inr",
        "fully_loaded_cm_inr", "cm_per_order_inr"
    ]].rename(columns={
        "city": "City",
        "night_orders": "Night orders",
        "variable_cm_inr": "Variable CM (₹)",
        "fixed_store_cost_inr": "Fixed store cost (₹)",
        "fully_loaded_cm_inr": "Fully loaded CM (₹)",
        "cm_per_order_inr": "CM / order (₹)",
    })
    st.dataframe(cm_display, use_container_width=True, hide_index=True)
    st.bar_chart(city_view.set_index("city")["cm_per_order_inr"])
with right:
    st.subheader("Net GMV by city")
    gmv_view = city_gmv if selected_city == "All cities" else city_gmv[city_gmv["city"] == selected_city]
    st.bar_chart(gmv_view.set_index("city")["net_gmv_inr"])
    st.dataframe(
        gmv_view.rename(columns={"city": "City", "net_gmv_inr": "Net GMV (₹)"}),
        use_container_width=True,
        hide_index=True,
    )

st.divider()
st.subheader("Free-delivery experiment · weekly trend")
exp = weekly if selected_week == "All weeks" else weekly[weekly["week_label"] == selected_week]
exp = exp.copy()
exp = exp.rename(columns={
    "week_label": "Week",
    "free_delivery_orders": "Free-delivery night orders",
    "control_orders": "Control night orders",
    "lift_pct": "Frequency lift (%)",
})
if experiment_group == "Free delivery":
    st.bar_chart(exp.set_index("Week")["Free-delivery night orders"])
elif experiment_group == "Control":
    st.bar_chart(exp.set_index("Week")["Control night orders"])
else:
    st.line_chart(exp.set_index("Week")[["Control night orders", "Free-delivery night orders"]])
st.dataframe(
    exp[["Week", "Control night orders", "Free-delivery night orders", "Frequency lift (%)"]],
    use_container_width=True,
    hide_index=True,
)

st.info(
    f"Across the experiment, free delivery was associated with "
    f"{summary['free_delivery_lift_pct']:.2f}% higher night-order frequency. "
    "The weekly trend fades toward the end of the test. Frequency lift alone "
    "does not establish incremental profit."
)
st.caption(
    "Method note: this public dashboard uses compact, precomputed verified aggregates; "
    "the original customer/order-level dataset is not published. Night fully loaded "
    "contribution margin includes night-store fixed costs. Day CM/order is variable "
    "contribution margin per order."
)

# Optional local order-level drill-down when the source dataset is available.
detail_path = ROOT / "data" / "processed" / "clean_delivered_orders.csv"
if detail_path.exists():
    with st.expander("Open local order-level drill-down (requires the source dataset)"):
        detail = pd.read_csv(detail_path)
        available = [
            column for column in [
                "order_id", "created_at_ist", "city", "hour", "gmv",
                "discount", "delivery_fee", "experiment_group"
            ] if column in detail.columns
        ]
        st.dataframe(detail[available].head(1000), use_container_width=True, hide_index=True)
