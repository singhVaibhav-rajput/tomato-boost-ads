import streamlit as st
import plotly.express as px
import queries

st.set_page_config(page_title="Tomato Ads", layout="wide")

st.title("Tomato Boost — Ads Dashboard")


@st.cache_data(ttl=3600)
def load_city_data():
    return queries.get_city_performance()


@st.cache_data(ttl=3600)
def load_kpis(city):
    return queries.get_ads_kpis(city).iloc[0]


city_data = load_city_data()
city_options = ["All cities"] + sorted(city_data["city"].tolist())
selected_city = st.sidebar.selectbox("City", city_options)

st.caption(f"{selected_city} · Full dataset")
kpis = load_kpis(selected_city)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ad spend", f"₹{kpis['total_ad_spend'] / 100000:,.2f} lakh")

ctr = kpis["ctr_percentage"]
roas = kpis["attributed_roas"]
c2.metric("CTR", f"{ctr:.2f}%" if ctr is not None else "N/A")
c3.metric("Attributed ROAS", f"{roas:.2f}x" if roas is not None else "N/A")
c4.metric("Total clicks", f"{kpis['total_clicks']:,.0f}")

st.caption(
    "Attribution: delivered orders from the same customer and restaurant "
    "within 7 days after a valid click. Attributed ROAS is not incremental ROAS."
)

if selected_city == "All cities":
    chart_data = city_data.copy()
else:
    chart_data = city_data[city_data["city"] == selected_city].copy()

chart_data["spend_lakh"] = chart_data["ad_spend"] / 100000

st.subheader("Ad spend by city")
fig = px.bar(
    chart_data, x="city", y="spend_lakh",
    labels={"city": "City", "spend_lakh": "Ad spend (₹ lakh)"},
    text_auto=".2f"
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("CTR by city")
ctr_data = chart_data.sort_values("ctr_percentage", ascending=False)
fig_ctr = px.bar(
    ctr_data, x="city", y="ctr_percentage",
    labels={"city": "City", "ctr_percentage": "CTR (%)"},
    text_auto=".2f"
)
st.plotly_chart(fig_ctr, use_container_width=True)

st.subheader("Attributed ROAS by city")
roas_data = chart_data.sort_values("attributed_roas", ascending=True)
fig_roas = px.bar(
    roas_data, x="attributed_roas", y="city",
    orientation="h",
    labels={"city": "City", "attributed_roas": "Attributed ROAS (x)"},
    text_auto=".2f"
)
st.plotly_chart(fig_roas, use_container_width=True)

st.subheader("City performance summary")
summary = chart_data[
    ["city", "ad_spend", "total_clicks", "impressions",
     "ctr_percentage", "attributed_revenue", "attributed_roas"]
].rename(columns={
    "city": "City",
    "ad_spend": "Ad spend (₹)",
    "total_clicks": "Clicks",
    "impressions": "Impressions",
    "ctr_percentage": "CTR (%)",
    "attributed_revenue": "Attributed revenue (₹)",
    "attributed_roas": "Attributed ROAS (x)"
})
st.dataframe(summary, use_container_width=True, hide_index=True)

st.download_button(
    "Download city summary CSV",
    data=summary.to_csv(index=False).encode("utf-8"),
    file_name="city_performance.csv",
    mime="text/csv"
)