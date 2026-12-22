"""Rebuild cleaned delivered orders from the supplied raw CSVs.
Run from any directory: python scripts/run_analysis.py
"""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)
required = ["orders.csv", "experiment_assignment.csv", "cost_rider_by_hour.csv", "cost_sheet.json"]
missing = [name for name in required if not (RAW / name).exists()]
if missing:
    raise SystemExit("Missing source files in data/raw/: " + ", ".join(missing) +
                     ". Extract the Zippto Night Owl v1.1 assignment ZIP into data/raw/.")

orders = pd.read_csv(RAW / "orders.csv", low_memory=False)
assignments = pd.read_csv(RAW / "experiment_assignment.csv")
rider = pd.read_csv(RAW / "cost_rider_by_hour.csv")
costs = json.loads((RAW / "cost_sheet.json").read_text(encoding="utf-8"))
raw_count = len(orders)

city_map = {
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}
orders["city"] = orders["city"].astype(str).str.strip().str.lower().map(city_map).fillna(
    orders["city"].astype(str).str.strip().str.title())
orders["created_raw"] = orders["created_at"].astype(str)
orders["is_utc"] = orders["created_raw"].str.endswith(("Z", "z"))
orders["created_at_ist"] = pd.NaT
utc_mask = orders["is_utc"]
orders.loc[utc_mask, "created_at_ist"] = (
    pd.to_datetime(orders.loc[utc_mask, "created_raw"], utc=True, errors="coerce")
      .dt.tz_convert("Asia/Kolkata").dt.tz_localize(None))
orders.loc[~utc_mask, "created_at_ist"] = pd.to_datetime(
    orders.loc[~utc_mask, "created_raw"], errors="coerce")

orders["source_rank"] = orders["source_system"].map({"app": 1, "legacy_pos": 0}).fillna(0)
orders = orders.sort_values(["order_id", "source_rank"]).drop_duplicates("order_id", keep="last")
duplicates_removed = raw_count - len(orders)
orders["is_test_clean"] = orders["is_test"].astype(str).str.lower().isin(["true", "1", "yes"])
clean = orders[(~orders["is_test_clean"]) & orders["status"].eq("DELIVERED")].copy()
clean["hour"] = clean["created_at_ist"].dt.hour
clean["date"] = clean["created_at_ist"].dt.date.astype(str)
clean["week"] = clean["created_at_ist"].dt.to_period("W-SUN").astype(str)
clean["hour_band"] = np.where(clean["hour"].between(0, 3), "Night", "Day")
clean["since_launch"] = clean["created_at_ist"].ge(pd.Timestamp("2026-09-28"))
clean = clean.merge(assignments[["customer_id", "experiment_group"]], on="customer_id", how="left")
rider["hour"] = pd.to_numeric(rider["hour"], errors="coerce")
cost_col = next(c for c in rider.columns if c != "hour")
clean = clean.merge(rider[["hour", cost_col]].rename(columns={cost_col: "rider_cost"}), on="hour", how="left")
clean["rider_cost"] = clean["rider_cost"].fillna(0)
clean["net_revenue"] = (clean["gmv"] - clean["discount"]) * float(costs["gross_margin_on_goods"]) + clean["delivery_fee"]
clean["variable_cm"] = clean["net_revenue"] - clean["rider_cost"] - float(costs["packaging_cost_per_order"])
clean.to_csv(PROCESSED / "clean_delivered_orders.csv", index=False)
clean.loc[clean["since_launch"]].to_csv(PROCESSED / "since_launch_delivered_orders.csv", index=False)
print(f"Raw rows: {raw_count:,}")
print(f"Duplicate rows removed: {duplicates_removed:,}")
print(f"Clean delivered orders: {len(clean):,}")
print(f"Wrote files to {PROCESSED}")
