# Zippto Night Owl — Are late-night orders making or losing money?

A reproducible analytics project for the Zippto Night Owl v1.1 assignment. It contains the analysis scripts, DuckDB SQL, Streamlit dashboard, question answers, findings and CFO memo.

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

## Definitions
Night is 00:00–03:59 IST. Launch starts 2026-09-28 00:00 IST. Legacy POS timestamps marked UTC are converted to Asia/Kolkata; app timestamps are treated as local IST. Revenue and cost formulas follow the supplied cost sheet and rider-hour cost table. Refund rows are linked to parent orders by removing the `-R` suffix.

## Reproducibility
The report and answer outputs in this repository are calculated from the supplied v1.1 dataset. Place the source files in `data/raw/` before rebuilding.


## Deploy the web dashboard on Vercel

The repository now includes a Next.js App Router frontend for Vercel. The original Streamlit implementation remains under `app/streamlit_app.py` for reference, but Vercel should deploy the Next.js app.

1. Open https://vercel.com/new and sign in with GitHub.
2. Import `mudgalsamarth/zippto-night-owl`.
3. Keep the **Root Directory** as the repository root (`./`).
4. Framework Preset should be **Next.js**.
5. Build command: `npm run build` (default).
6. Output directory: leave the default.
7. Click **Deploy**.

The Next.js page reads the verified aggregate files in `outputs/` at build/runtime. No raw customer/order-level dataset or environment variables are required for this public aggregate dashboard.
