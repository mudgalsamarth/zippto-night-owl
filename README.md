# Zippto Night Owl — Are late-night orders making or losing money?

A reproducible analytics project for the Zippto Night Owl v1.1 assignment. It contains the analysis scripts, DuckDB SQL, dashboards, question answers, findings and CFO memo.

> **Primary dashboard (Streamlit):** Deploy from [Streamlit Community Cloud](https://share.streamlit.io/) using this repository and the app file `app/streamlit_app.py`.
>
> **Vercel backup:** [Open the Next.js dashboard](https://zippto-night-owl-samarth-fbfc.vercel.app)

> **Dataset note:** The original assignment data is not committed to this repository. The public dashboard uses privacy-safe precomputed aggregates in `outputs/`; customer identifiers and individual order records are not exposed.

## Deploy the Streamlit dashboard

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub.
2. Select **Create app** and choose repository `mudgalsamarth/zippto-night-owl`, branch `main`.
3. Set **Main file path** to `app/streamlit_app.py`.
4. Keep the app on the default Python runtime and select **Deploy**.

The app reads only the checked-in aggregate files in `outputs/`, so it does not need the original order-level dataset to start.

## Quick start locally

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

To rebuild the analysis from source data, download the provided v1.1 ZIP and extract its nine source files into `data/raw/`: `orders.csv`, `customers.csv`, `riders.csv`, `stores.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`, `cost_sheet.json`, `questions.md` and `README.md`. Then run:

```bash
python scripts/run_analysis.py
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

- `data/raw/` — original assignment inputs (download separately; not published)
- `data/processed/` — generated clean datasets
- `sql/` — DuckDB data model and M3 question queries
- `outputs/` — verified analysis outputs and privacy-safe aggregates
- `app/streamlit_app.py` — primary Streamlit dashboard
- `app/` — Next.js backup dashboard
- `reports/` — full analysis report and CFO memo

## Definitions

Night is 00:00–03:59 IST. Launch starts 2026-09-28 00:00 IST. Legacy POS timestamps marked UTC are converted to Asia/Kolkata; app timestamps are treated as local IST. Revenue and cost formulas follow the supplied cost sheet and rider-hour cost table.

## Dashboard details

The Streamlit dashboard includes operating-window, city, experiment-week and experiment-group filters; operating KPIs; city contribution-margin and GMV comparisons; and weekly free-delivery experiment trends. Night store fixed costs are allocated across delivered orders within each enabled store-night. The public dashboard uses aggregate data only.

## Reproducibility

Place the source files in `data/raw/` before rebuilding the analysis. The report and answer outputs are calculated from the supplied v1.1 dataset.
