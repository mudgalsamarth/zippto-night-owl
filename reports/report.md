# Zippto Night Owl — Analysis Report

## Executive summary
Night delivery has repeat demand but is currently loss-making after store fixed costs. Since launch, 29,343 night orders were delivered out of 173,726 delivered orders (16.89%). Fully loaded night contribution margin is **-₹21.52/order**, compared with **+₹97.17/order** for day orders.

## M1 — Data quality
- Raw order rows: 340,249; duplicate order rows removed: 3,702, leaving **336,547** deduplicated rows.
- Test orders excluded after deduplication: 900; the final clean delivered, non-test analysis set contains **316,981** orders.
- UTC-stamped raw rows: 102,224. Legacy POS timestamps were converted from UTC to Asia/Kolkata; app timestamps were treated as local IST.
- City aliases normalized to Bengaluru, Mumbai, Gurugram and Hyderabad.
- Delivered, refunded and cancelled statuses were retained separately in staging. Analysis uses delivered non-test orders and separately linked refund rows.

## M2 — Unit economics
Net revenue = 22% × (GMV − discount) + delivery fee. Variable contribution = net revenue − hour-specific rider cost − ₹7 packaging. Night store fixed costs = ₹2,300 per night-enabled store-night, applied across enabled stores and calendar nights since launch.
- Night variable CM: ₹1,429,287; fixed night-store cost: ₹2,060,800; fully loaded night CM: -₹631,513.
- Night CM/order: -₹21.52; day CM/order: +₹97.17.
- Store-nights modeled: 896; zero-order store-nights: 0.
- Hourly unit economics are calculated at order level before aggregation. For night hours, each store-night's ₹2,300 fixed cost is allocated across that store-night's delivered orders.

## M3 — Twelve business questions
See [the answer table](../outputs/answers_12_questions.csv) for the 12 answers and definitions. Headline results: Q1 316,981 delivered orders; Q3 night share 16.89%; Q4 night AOV ₹475.08 vs day ₹575.30; Q5 on-time night 80.31% vs day 66.58%; Q6 night CM/order -₹21.52 vs day +₹97.17; Q7 weakest city Hyderabad; Q8 repeat rate 85.72%; Q9 refund rate night 2.72% vs day 1.81%; Q10 duplicates 3,702; Q11 UTC rows 102,224; Q12 free-delivery lift 14.86%.

## M4 — Free-delivery experiment

### Design and randomization checks
The analysis compares customers assigned to free delivery with customers assigned to the control group. The assignment split was 21,098 free-delivery users and 20,902 control users. The sample-ratio-mismatch check was not significant (p=0.3389), and the city-balance check was not significant (p=0.4925); neither check indicates a detectable assignment imbalance.

### Outcomes
- **Night orders per assigned user:** 0.7467 for free delivery versus 0.6501 for control, a **14.86% lift**. Welch test p=1.66e-10; 95% CI for the absolute difference: [0.0670, 0.1262].
- **Conversion:** 21.53% versus 21.18%, a difference of **+0.35 percentage points**. The 95% CI is [-0.43, +1.14] pp, so the conversion difference is not statistically significant.
- **AOV:** the free-delivery minus control difference was **+₹0.99**. The 95% CI is [-₹4.19, +₹6.18] (p=0.707), so there is no statistically significant AOV difference.
- **Variable contribution margin per assigned user:** the free-delivery minus control difference was **-₹12.48**. The 95% CI is [-₹14.16, -₹10.80] (p=5.50e-48), indicating a statistically significant reduction in variable contribution per assigned user.

### Novelty over time and interpretation
Weekly lift weakened from +36.57% in week 9 to approximately zero in week 16 (-0.03%). The frequency lift is statistically detectable, but conversion and AOV do not show significant gains, while variable contribution per assigned user is materially lower in the free-delivery group. A frequency increase is therefore not proof of incremental profit; incentive cost and fully loaded contribution must be evaluated before rollout.

## M5 — Dashboard
The live dashboard is deployed at [Zippto Night Owl — Vercel](https://zippto-night-owl-samarth-fbfc.vercel.app). It presents operating-window KPIs, hourly orders and fully loaded contribution margin per order, city-level night contribution margin, net GMV by city, and weekly free-delivery experiment results. Filters include night/day operating window, city, experiment week and experiment group. Selecting a city changes the hourly profile and city financial drill-down. Hourly and city-hourly metrics are stored in [city_hourly_metrics_since_launch.csv](../outputs/city_hourly_metrics_since_launch.csv). The dashboard uses privacy-safe aggregates and does not expose customer identifiers or individual order records. The Streamlit implementation is retained for local execution with `streamlit run app/streamlit_app.py`.

## M6 — CFO memo
See [the CFO decision memo](./cfo_memo.md). Recommendation: do not scale uniformly; continue only a controlled city-level pilot with fully loaded contribution-margin guardrails.

## M7 — AI judgment
AI accelerated data profiling, SQL/Python drafting, metric synthesis and report writing. Headline figures were calculated from the uploaded CSV/JSON files and cross-checked against the assignment definitions. UTC timestamps were converted to IST before assigning night/day to avoid misclassifying midnight orders. **One implementation error caught during validation:** an early night fixed-cost allocation did not correctly distribute the ₹2,300 store-night cost across the delivered orders belonging to each enabled store-night. The allocation was corrected at the store-night/order level, and the resulting night total was reconciled to -₹631,513 (-₹21.52 per order). Limitations: rider cost is modeled from the supplied hourly schedule; experiment frequency lift does not alone prove long-run profitability.
