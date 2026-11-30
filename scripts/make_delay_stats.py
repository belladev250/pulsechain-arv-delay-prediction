"""Compute how many days late shipments arrive, overall and by country, from the SCMS data.

The stock forecast uses these figures to adjust a delivery date for its delay risk.
Run from the project root:  python scripts/make_delay_stats.py
Writes app/data/delay_stats.json.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COUNTRIES = ["Rwanda", "Uganda", "Tanzania", "Kenya", "Burundi", "South Sudan", "Ethiopia"]
MIN_LATE = 20  # countries with fewer late shipments use the overall figures

df = pd.read_csv(ROOT / "data" / "SCMS_Delivery_History_Dataset_20150929.csv", encoding="latin-1")
df = df[df["Country"].isin(COUNTRIES)].copy()
for col in ("Scheduled Delivery Date", "Delivered to Client Date"):
    df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
df["delay_days"] = (df["Delivered to Client Date"] - df["Scheduled Delivery Date"]).dt.days
late = df[df["delay_days"] > 0]


def summary(delays):
    return {"late_shipments": int(len(delays)), "mean_delay_days": round(float(delays.mean()), 1),
            "median_delay_days": round(float(delays.median()), 1), "p75_delay_days": round(float(delays.quantile(0.75)), 1)}


out = {"source": "SCMS Delivery History, 7 East African countries, 2006-2015; late = delivered after the scheduled date",
       "min_late_shipments_for_country_figures": MIN_LATE,
       "overall": summary(late["delay_days"]), "countries": {}}
for country, group in late.groupby("Country"):
    if len(group) >= MIN_LATE:
        out["countries"][country] = summary(group["delay_days"])
(ROOT / "app" / "data" / "delay_stats.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
