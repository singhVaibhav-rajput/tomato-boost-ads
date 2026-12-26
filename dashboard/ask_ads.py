import re
from pathlib import Path

import pandas as pd
import yaml
import queries

SEMANTIC_PATH = Path(__file__).with_name("semantic.yaml")


def load_semantics():
    with SEMANTIC_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def ask(question):
    q = question.strip().lower()
    if not q:
        return {"answer": "Enter a question.", "value": None}

    df = queries.get_city_performance().copy()
    if df.empty:
        return {"answer": "No city data is available.", "value": None}

    city = next(
        (c for c in df["city"].dropna().unique()
         if re.search(r"\b" + re.escape(str(c).lower()) + r"\b", q)),
        None
    )

    if any(s in q for s in ["restaurant", "cuisine", "week", "month", "incremental"]):
        return {
            "answer": "This version supports city-level spend, clicks, CTR and attributed ROAS.",
            "value": None
        }

    metric = None
    if "roas" in q:
        metric = "attributed_roas"
    elif "ctr" in q or "click through" in q or "click-through" in q:
        metric = "ctr_percentage"
    elif "spend" in q or "spent" in q:
        metric = "ad_spend"
    elif "clicks" in q:
        metric = "total_clicks"
    elif "attributed revenue" in q:
        metric = "attributed_revenue"

    if metric is None:
        return {"answer": "Ask about city spend, clicks, CTR, attributed revenue or ROAS.", "value": None}

    df[metric] = pd.to_numeric(df[metric], errors="coerce")
    valid = df.dropna(subset=[metric])
    if valid.empty:
        return {"answer": "No data for this metric.", "value": None}

    def fmt(v):
        if metric == "ctr_percentage":
            return f"{v:.2f}%"
        if metric == "attributed_roas":
            return f"{v:.2f}x"
        if metric == "total_clicks":
            return f"{v:,.0f}"
        return f"₹{v:,.2f}"

    if city is not None:
        row = valid[valid["city"] == city]
        if row.empty:
            return {"answer": "No data for that city.", "value": None}
        value = float(row.iloc[0][metric])
        answer = f"{city}: {fmt(value)}"
    elif any(s in q for s in ["highest", "best", "top", "lowest", "worst"]):
        low = any(s in q for s in ["lowest", "worst"])
        row = valid.loc[valid[metric].idxmin() if low else valid[metric].idxmax()]
        value = float(row[metric])
        answer = f"{row['city']}: {fmt(value)}"
    else:
        return {
            "answer": "Specify a city, or ask for the highest or lowest city.",
            "value": None
        }

    return {"answer": answer, "value": value, "data": valid[["city", metric]]}