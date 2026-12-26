# Tomato Boost Ads Analytics

An end-to-end advertising analytics project using DuckDB, Python,
Streamlit and Plotly.

## Live dashboard

[Open the Tomato Boost Ads dashboard]([PASTE_YOUR_STREAMLIT_URL_HERE](https://tomato-boost-ads-mwfzxehxcevud4wnagbmir.streamlit.app/))

The dashboard uses synthetic demo data.

## What it does
- Tracks ad spend, CTR, delivered GMV and attributed ROAS.
- Compares city performance and provides a restaurant-owner view.
- Answers supported city-level questions through a rule-based interface.
- Investigates a weekly GMV decline and estimates ad incrementality.

## Key findings
- Ad spend: INR 77.71 lakh
- CTR: 2.29%
- Attributed ROAS: 3.76x
- Preliminary incremental ROAS: 0.48x (95% CI: -0.09 to 1.07).
  The causal result is inconclusive.

## Run locally
1. Install the project dependencies.
2. Configure the DuckDB path in `dashboard/queries.py`.
3. From `dashboard`, run:
   `python -m streamlit run app.py`

## Deliverables
- Streamlit dashboard
- SQL and analysis notebooks
- `executive_report.pdf`
