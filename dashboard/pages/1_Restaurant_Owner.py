import streamlit as st
import queries

st.title("Restaurant performance")

restaurants = queries.run_query("""
    SELECT restaurant_id, name, city
    FROM mart.dim_restaurants
    ORDER BY city, name
""")

labels = {
    row.restaurant_id: f"{row.name} · {row.city} · {row.restaurant_id}"
    for row in restaurants.itertuples()
}
restaurant_id = st.sidebar.selectbox(
    "Restaurant",
    list(labels),
    format_func=lambda rid: labels[rid],
)

kpis = queries.get_restaurant_kpis(restaurant_id).iloc[0]

st.caption("Full dataset · Delivered orders")
a, b, c, d = st.columns(4)
a.metric("GMV", f"₹{kpis['gmv']:,.0f}")
b.metric("Delivered orders", f"{kpis['delivered_orders']:,.0f}")
c.metric("Ad spend", f"₹{kpis['ad_spend']:,.2f}")
roas = kpis["attributed_roas"]
d.metric("Attributed ROAS", "N/A" if roas != roas else f"{roas:.2f}x")

st.write(f"Attributed revenue: ₹{kpis['attributed_revenue']:,.2f}")
st.caption(
    "Attributed orders follow a valid click within 7 days. "
    "This does not measure incremental revenue."
)