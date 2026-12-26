import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import plotly.express as px
import ask_ads

st.title("Ask Tomato Ads Data")
st.caption("City-level questions using the existing analytics database.")

question = st.text_input(
    "Your question",
    placeholder="Which city has the highest CTR?"
)

if st.button("Get answer", type="primary"):
    result = ask_ads.ask(question)
    if result["value"] is None:
        st.info(result["answer"])
    else:
        st.success(result["answer"])
        df = result["data"]
        metric = df.columns[1]
        fig = px.bar(
            df.sort_values(metric, ascending=False),
            x="city",
            y=metric,
            title=f"{metric.replace('_', ' ').title()} by city"
        )
        st.plotly_chart(fig, use_container_width=True)

with st.expander("Metric definitions"):
    st.json(ask_ads.load_semantics())