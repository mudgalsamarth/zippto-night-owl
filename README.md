# Zippto Night Owl — Are late-night orders making or losing money?

A reproducible analytics project for the Zippto Night Owl v1.1 assignment. It contains the analysis scripts, DuckDB SQL, Streamlit dashboard, question answers, findings and CFO memo.

> **Live dashboard:** [Open Zippto Night Owl on Vercel](https://zippto-night-owl-alpha.vercel.app)

> **Dataset note:** The original assignment data is not committed in this repository because the source and derived CSVs are large. Download the provided v1.1 ZIP and extract its nine source files into `data/raw/`. The expected files are `orders.csv`, `customers.csv`, `riders.csv`, `stores.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`, `cost_sheet.json`, `questions.md` and `README.md`.

## Quick start
```bash
pip install -r requirements.txt
python scripts/run_analysis.py
streamlit run app/streamlit_app.py
```

Run DuckDB SQL from the repository root in this order:
1. `sql/01_clean_and_model.sql`
2. `sql/02_answers_12_questions.sql`

## Key findings from the supplied v1.1 dataset
- Clean delivered orders: **316,981**
- Duplicate order rows removed: **3,702**
- Delivered orders since launch: **173,726**
- Night orders since launch (00:00–03:59 IST): **29,343** (**16.89%**)
- Fully loaded night contribution margin: **-₹21.52/order**
- Day contribution margin: **+₹97.17/order**
- Night repeat rate: **85.72%**
- Free-delivery night-order frequency lift: **14.86%**; weekly lift weakened over the observed period.

## Project structure
- `data/raw/` — original assignment inputs (download separately)
- `data/processed/` — generated clean datasets (created by the analysis script)
- `sql/` — DuckDB data model and M3 question queries
- `outputs/` — answer tables and analysis outputs
- `app/` — Streamlit dashboard
- `reports/` — full report and CFO memo
- `app/` at the repository root also contains the Next.js frontend used by Vercel.

## Definitions
Night is 00:00–03:59 IST. Launch starts 2026-09-28 00:00 IST. Legacy POS timestamps marked UTC are converted to Asia/Kolkata; app timestamps are treated as local IST. Revenue and cost formulas follow the supplied cost sheet and rider-hour cost table. Refund rows are linked to parent orders by removing the `-R` suffix.

## Reproducibility
The report and answer outputs in this repository are calculated from the supplied v1.1 dataset. Place the source files in `data/raw/` before rebuilding.

## Vercel deployment
The live Next.js dashboard is deployed at [https://zippto-night-owl-alpha.vercel.app](https://zippto-night-owl-alpha.vercel.app). The original Streamlit implementation remains available in `app/streamlit_app.py` for local use. The deployed dashboard reads verified aggregate files from `outputs/`; raw customer/order-level data is not exposed.
