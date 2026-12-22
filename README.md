# Zippto Night Owl — Are late-night orders making or losing money?

A reproducible analytics project for the Zippto Night Owl v1.1 assignment. It contains the analysis scripts, DuckDB SQL, dashboards, question answers, findings and CFO memo.

> **Live dashboard:** [Open Zippto Night Owl on Vercel](https://zippto-night-owl-samarth-fbfc.vercel.app)

> **Dataset note:** The original assignment data is not committed to this repository. Download the provided v1.1 ZIP and extract its nine source files into `data/raw/`. Required files: `orders.csv`, `customers.csv`, `riders.csv`, `stores.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`, `cost_sheet.json`, `questions.md` and `README.md`.

## Quick start
```bash
pip install -r requirements.txt
python scripts/run_analysis.py
streamlit run app/streamlit_app.py
```

Run DuckDB SQL from the repository root in this order:
1. `sql/01_clean_and_model.sql`
2. `sql/02_answers_12_questions.sql`

## Key findings
- Clean delivered orders: **316,981**
- Duplicate order rows removed: **3,702**
- Delivered orders since launch: **173,726**
- Night orders since launch (00:00–03:59 IST): **29,343** (**16.89%**)
- Fully loaded night contribution margin: **-₹21.52/order**
- Day contribution margin: **+₹97.17/order**
- Night repeat rate: **85.72%**
- Free-delivery night-order frequency lift: **14.86%**

## Project structure
- `data/raw/` — original assignment inputs (download separately)
- `data/processed/` — generated clean datasets
- `sql/` — DuckDB data model and M3 question queries
- `outputs/` — answer tables and analysis outputs, including privacy-safe city/hour aggregates
- `app/streamlit_app.py` — Streamlit implementation
- `app/` — Next.js frontend used by Vercel
- `reports/` — full analysis report and CFO memo

## Definitions
Night is 00:00–03:59 IST. Launch starts 2026-09-28 00:00 IST. Legacy POS timestamps marked UTC are converted to Asia/Kolkata; app timestamps are treated as local IST. Revenue and cost formulas follow the supplied cost sheet and rider-hour cost table.

## Dashboard details
The Vercel dashboard includes operating-window and city filters, hourly order volume and fully loaded contribution margin per order, city economics, weekly experiment analysis and a city-level financial drill-down. Night store fixed costs are allocated across delivered orders within each enabled store-night. The deployed app uses aggregate data only; customer identifiers and individual order records are not exposed.

## Reproducibility
Place the source files in `data/raw/` before rebuilding the analysis. The report and answer outputs are calculated from the supplied v1.1 dataset.
