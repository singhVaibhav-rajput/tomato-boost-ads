import duckdb
import os
from pathlib import Path

DB_PATH = os.environ.get(
    "TOMATO_DB_PATH",
    str(Path(__file__).resolve().parent.parent / "demo.duckdb"),
)


def get_connection():
    return duckdb.connect(DB_PATH, read_only=True)


def run_query(sql, params=None):
    con = get_connection()
    try:
        return con.execute(sql, params or []).df()
    finally:
        con.close()


def get_ads_kpis(city="All cities"):
    query = """
    WITH params AS (
        SELECT ? AS city
    ),
    restaurants AS (
        SELECT r.restaurant_id
        FROM mart.dim_restaurants r, params p
        WHERE p.city = 'All cities' OR r.city = p.city
    ),
    campaigns AS (
        SELECT c.campaign_id
        FROM mart.dim_campaigns c
        JOIN restaurants r ON c.restaurant_id = r.restaurant_id
    ),
    clicks AS (
        SELECT COUNT(*) AS total_clicks,
               COALESCE(SUM(c.cost_inr), 0) AS total_ad_spend
        FROM mart.fact_ad_clicks c
        JOIN restaurants r ON c.restaurant_id = r.restaurant_id
    ),
    impressions AS (
        SELECT COALESCE(SUM(i.impressions), 0) AS total_impressions
        FROM mart.fact_ad_impressions i
        JOIN campaigns c ON i.campaign_id = c.campaign_id
    ),
    orders AS (
        SELECT COALESCE(SUM(o.items_value_inr), 0) AS total_gmv,
               COUNT(*) AS delivered_orders
        FROM mart.fact_orders o
        JOIN restaurants r ON o.restaurant_id = r.restaurant_id
        WHERE o.status = 'delivered'
    ),
    attributed AS (
        SELECT COALESCE(SUM(o.items_value_inr), 0) AS attributed_revenue
        FROM mart.fact_orders o
        JOIN restaurants r ON o.restaurant_id = r.restaurant_id
        WHERE o.status = 'delivered'
          AND EXISTS (
              SELECT 1
              FROM mart.fact_ad_clicks c
              WHERE c.customer_id = o.customer_id
                AND c.restaurant_id = o.restaurant_id
                AND c.customer_id IS NOT NULL
                AND c.click_ts < o.order_ts
                AND c.click_ts >= o.order_ts - INTERVAL '7 days'
          )
    )
    SELECT
        clicks.*,
        impressions.total_impressions,
        orders.*,
        attributed.attributed_revenue,
        ROUND(100.0 * clicks.total_clicks /
              NULLIF(impressions.total_impressions, 0), 2)
              AS ctr_percentage,
        ROUND(attributed.attributed_revenue /
              NULLIF(clicks.total_ad_spend, 0), 2)
              AS attributed_roas
    FROM clicks, impressions, orders, attributed
    """
    return run_query(query, [city])


def get_city_performance():
    query = """
    WITH clicks AS (
        SELECT r.city,
               COUNT(*) AS total_clicks,
               SUM(c.cost_inr) AS ad_spend
        FROM mart.fact_ad_clicks c
        JOIN mart.dim_restaurants r
          ON c.restaurant_id = r.restaurant_id
        GROUP BY r.city
    ),
    impressions AS (
        SELECT r.city, SUM(i.impressions) AS impressions
        FROM mart.fact_ad_impressions i
        JOIN mart.dim_campaigns c ON i.campaign_id = c.campaign_id
        JOIN mart.dim_restaurants r
          ON c.restaurant_id = r.restaurant_id
        GROUP BY r.city
    ),
    attributed AS (
        SELECT r.city, SUM(o.items_value_inr) AS attributed_revenue
        FROM mart.fact_orders o
        JOIN mart.dim_restaurants r
          ON o.restaurant_id = r.restaurant_id
        WHERE o.status = 'delivered'
          AND EXISTS (
              SELECT 1
              FROM mart.fact_ad_clicks c
              WHERE c.customer_id = o.customer_id
                AND c.restaurant_id = o.restaurant_id
                AND c.customer_id IS NOT NULL
                AND c.click_ts < o.order_ts
                AND c.click_ts >= o.order_ts - INTERVAL '7 days'
          )
        GROUP BY r.city
    )
    SELECT c.city, c.total_clicks, c.ad_spend,
           COALESCE(i.impressions, 0) AS impressions,
           COALESCE(a.attributed_revenue, 0) AS attributed_revenue,
           ROUND(100.0 * c.total_clicks /
                 NULLIF(i.impressions, 0), 2) AS ctr_percentage,
           ROUND(COALESCE(a.attributed_revenue, 0) /
                 NULLIF(c.ad_spend, 0), 2) AS attributed_roas
    FROM clicks c
    LEFT JOIN impressions i ON c.city = i.city
    LEFT JOIN attributed a ON c.city = a.city
    ORDER BY c.ad_spend DESC
    """
    return run_query(query)


def get_city_spend(city="All cities"):
    data = get_city_performance()[["city", "ad_spend"]]
    if city != "All cities":
        data = data[data["city"] == city]
    return data

def get_restaurant_kpis(restaurant_id):
    sql = """
    WITH orders AS (
        SELECT COUNT(*) AS delivered_orders,
               COALESCE(SUM(items_value_inr), 0) AS gmv
        FROM mart.fact_orders
        WHERE restaurant_id = ? AND status = 'delivered'
    ),
    spend AS (
        SELECT COALESCE(SUM(cost_inr), 0) AS ad_spend
        FROM mart.fact_ad_clicks
        WHERE restaurant_id = ?
    ),
    attributed AS (
        SELECT COALESCE(SUM(o.items_value_inr), 0) AS revenue
        FROM mart.fact_orders o
        WHERE o.restaurant_id = ?
          AND o.status = 'delivered'
          AND EXISTS (
              SELECT 1
              FROM mart.fact_ad_clicks c
              WHERE c.restaurant_id = o.restaurant_id
                AND c.customer_id = o.customer_id
                AND c.click_ts < o.order_ts
                AND c.click_ts >= o.order_ts - INTERVAL '7 days'
          )
    )
    SELECT orders.*, spend.ad_spend,
           attributed.revenue AS attributed_revenue,
           ROUND(attributed.revenue / NULLIF(spend.ad_spend, 0), 2)
               AS attributed_roas
    FROM orders, spend, attributed
    """
    return run_query(sql, [restaurant_id] * 3)