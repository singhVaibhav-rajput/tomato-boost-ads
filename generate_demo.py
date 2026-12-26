import duckdb
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

DB_PATH = Path(__file__).resolve().parent / "demo.duckdb"

# Only replaces the synthetic demo database
if DB_PATH.exists():
    DB_PATH.unlink()

con = duckdb.connect(str(DB_PATH))
con.execute("CREATE SCHEMA mart")

con.execute("""
CREATE TABLE mart.dim_restaurants (
    restaurant_id VARCHAR,
    name VARCHAR,
    city VARCHAR,
    cuisine VARCHAR,
    rating DOUBLE,
    avg_item_price BIGINT,
    onboarded_at DATE
);

CREATE TABLE mart.dim_campaigns (
    campaign_id VARCHAR,
    restaurant_id VARCHAR,
    start_date DATE,
    end_date DATE,
    cpc_bid_inr DOUBLE,
    daily_budget_inr BIGINT,
    objective VARCHAR
);

CREATE TABLE mart.fact_ad_clicks (
    click_id VARCHAR,
    restaurant_id VARCHAR,
    customer_id VARCHAR,
    campaign_id VARCHAR,
    date_key DATE,
    click_ts TIMESTAMP,
    platform VARCHAR,
    cost_inr DOUBLE
);

CREATE TABLE mart.fact_ad_impressions (
    campaign_id VARCHAR,
    date_key DATE,
    impressions BIGINT,
    viewable_impressions BIGINT
);

CREATE TABLE mart.fact_orders (
    order_id VARCHAR,
    restaurant_id VARCHAR,
    customer_id VARCHAR,
    city VARCHAR,
    date_key DATE,
    order_ts TIMESTAMP,
    platform VARCHAR,
    app_version VARCHAR,
    payment_method VARCHAR,
    items_value_inr DOUBLE,
    delivery_fee_inr BIGINT,
    discount_inr DOUBLE,
    status VARCHAR
);
""")

cities = ["Delhi", "Mumbai", "Bengaluru", "Pune", "Hyderabad"]
cuisines = ["Pizza", "Chinese", "North Indian", "Biryani", "South Indian"]
platforms = ["Android", "iOS", "Web"]

start = datetime(2026, 5, 1)
end = start + timedelta(days=29)

restaurants = []
campaigns = []
clicks = []
impressions = []
orders = []

for i in range(50):
    rid = f"R{i+1:03d}"
    cid = f"C{i+1:03d}"
    city = cities[i % len(cities)]
    cuisine = cuisines[i % len(cuisines)]
    price = random.randint(180, 550)
    bid = round(random.uniform(4, 12), 2)

    restaurants.append((
        rid, f"Demo Restaurant {i+1}", city, cuisine,
        round(random.uniform(3.5, 4.9), 1),
        price, start.date()
    ))

    campaigns.append((
        cid, rid, start.date(), end.date(),
        bid, random.randint(500, 2500), "Conversions"
    ))

    for day in range(30):
        date = start + timedelta(days=day)
        n_clicks = random.randint(8, 35)
        imp = n_clicks * random.randint(30, 65)

        impressions.append((
            cid, date.date(), imp, int(imp * 0.85)
        ))

        for j in range(n_clicks):
            customer = f"U{random.randint(1, 5000):05d}"
            ts = date + timedelta(
                hours=random.randint(8, 20),
                minutes=random.randint(0, 59)
            )
            platform = random.choice(platforms)

            clicks.append((
                f"CL{len(clicks)+1}", rid, customer, cid,
                ts.date(), ts, platform,
                round(bid * random.uniform(0.8, 1.2), 2)
            ))

            if random.random() < 0.12:
                order_ts = ts + timedelta(
                    minutes=random.randint(5, 180)
                )
                orders.append((
                    f"O{len(orders)+1}", rid, customer, city,
                    order_ts.date(), order_ts, platform, "1.0",
                    random.choice(["UPI", "Card", "COD"]),
                    round(price * random.uniform(0.8, 2.0), 2),
                    30, 0.0, "delivered"
                ))

        # Additional orders without an associated ad click
        for j in range(random.randint(15, 40)):
            ts = date + timedelta(
                hours=random.randint(9, 22),
                minutes=random.randint(0, 59)
            )
            orders.append((
                f"O{len(orders)+1}", rid,
                f"ORGANIC_{random.randint(1, 5000)}",
                city, ts.date(), ts, random.choice(platforms),
                "1.0", "UPI",
                round(price * random.uniform(0.8, 2.0), 2),
                30, 0.0, "delivered"
            ))

for table, rows in [
    ("dim_restaurants", restaurants),
    ("dim_campaigns", campaigns),
    ("fact_ad_clicks", clicks),
    ("fact_ad_impressions", impressions),
    ("fact_orders", orders)
]:
    placeholders = ",".join(["?"] * len(rows[0]))
    con.executemany(
        f"INSERT INTO mart.{table} VALUES ({placeholders})",
        rows
    )
    print(f"{table}: {len(rows)} rows")

con.close()
print(f"Demo database created: {DB_PATH}")