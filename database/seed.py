"""Seed the database with realistic SEA business data."""
import sqlite3
import random
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "business.db")
random.seed(42)

# ----- REGIONS (SEA markets) -----
REGIONS = [
    (1, "Klang Valley", "Malaysia", "MYR"),
    (2, "Penang", "Malaysia", "MYR"),
    (3, "Johor", "Malaysia", "MYR"),
    (4, "Singapore Central", "Singapore", "SGD"),
    (5, "Jakarta", "Indonesia", "IDR"),
    (6, "Bangkok", "Thailand", "THB"),
    (7, "Ho Chi Minh City", "Vietnam", "VND"),
    (8, "Cyberjaya", "Malaysia", "MYR"),
]

# ----- PRODUCTS -----
PRODUCT_CATEGORIES = {
    "Cloud Services": ["Cloud Storage 1TB", "Cloud Compute Basic", "Cloud Compute Pro", "CDN Edge Package", "Cloud Backup 500GB"],
    "Software": ["ERP Lite", "CRM Standard", "HRMS Platform", "Accounting Suite", "Project Mgmt Tool"],
    "Hardware": ["Network Switch 24P", "Firewall Appliance", "Server Rack 42U", "UPS 3000VA", "Access Point WiFi6"],
    "Consulting": ["Cloud Migration Assessment", "Security Audit", "Data Strategy Workshop", "Compliance Review", "Tech Roadmap Session"],
    "Support": ["Premium Support 24/7", "Standard Support 9-5", "On-Site Technician", "Remote Monitoring", "SLA Plus Package"],
}

PRODUCTS = []
pid = 1
for cat, items in PRODUCT_CATEGORIES.items():
    for name in items:
        if cat in ("Cloud Services", "Software"):
            price = random.randint(500, 8000)
            cost = int(price * random.uniform(0.2, 0.4))
        elif cat == "Hardware":
            price = random.randint(1500, 25000)
            cost = int(price * random.uniform(0.5, 0.7))
        elif cat == "Consulting":
            price = random.randint(3000, 50000)
            cost = int(price * random.uniform(0.3, 0.5))
        else:
            price = random.randint(800, 12000)
            cost = int(price * random.uniform(0.25, 0.45))
        supplier = random.choice(["TechSolutions MY", "SG Digital Hub", "IndoIT Supply", "Bangkok Tech", "VN Software House", "GlobalTech APAC"])
        PRODUCTS.append((pid, name, cat, price, cost, supplier))
        pid += 1

# ----- CUSTOMERS -----
CITIES = {
    "Malaysia": ["Kuala Lumpur", "Penang", "Johor Bahru", "Cyberjaya", "Shah Alam", "Petaling Jaya"],
    "Singapore": ["Singapore", "Jurong", "Tampines"],
    "Indonesia": ["Jakarta", "Bandung", "Surabaya"],
    "Thailand": ["Bangkok", "Nonthaburi", "Chonburi"],
    "Vietnam": ["Ho Chi Minh City", "Hanoi", "Da Nang"],
}
SEGMENTS = ["Enterprise", "SME", "Startup", "Government"]
COMPANY_PREFIX = [
    "Tech", "Digital", "Asia", "Pacific", "SEA", "Smart", "NextGen", "Quantum",
    "Nexus", "Vertex", "Horizon", "Pinnacle", "Atlas", "Orion", "Nova",
]

CUSTOMERS = []
for cid in range(1, 61):
    country = random.choices(
        ["Malaysia", "Singapore", "Indonesia", "Thailand", "Vietnam"],
        weights=[30, 20, 20, 15, 15],
    )[0]
    city = random.choice(CITIES[country])
    prefix1 = random.choice(COMPANY_PREFIX)
    prefix2 = random.choice(COMPANY_PREFIX)
    suffix = random.choice(["Solutions", "Systems", "Group", "Ventures", "Technologies", "Corp", "Holdings", "Innovations", "Hub", "Labs", "Networks", "Dynamics"])
    name = f"{prefix1}{prefix2} {suffix}"
    segment = random.choices(SEGMENTS, weights=[25, 40, 25, 10])[0]
    days_ago = random.randint(30, 900)
    signup = (datetime(2025, 1, 1) + timedelta(days=days_ago)).strftime("%Y-%m-%d")
    status = random.choices(["Active", "Active", "Active", "Inactive", "Churned"], weights=[70, 10, 5, 10, 5])[0]
    CUSTOMERS.append((cid, name, segment, country, city, signup, status))

# ----- SALES -----
SALES = []
base_date = datetime(2024, 7, 1)
sid = 1
for _ in range(300):
    days_offset = random.randint(0, 720)
    sale_dt = base_date + timedelta(days=days_offset)
    cid = random.randint(1, len(CUSTOMERS))
    pid = random.randint(1, len(PRODUCTS))
    # Find matching region
    cust_country = CUSTOMERS[cid - 1][3]
    possible_regions = [r for r in REGIONS if r[1] == cust_country or "Singapore" in r[1] and cust_country == "Singapore"]
    if possible_regions:
        region = random.choice(possible_regions)
    else:
        region = REGIONS[0]
    qty = random.choices([1, 1, 1, 2, 3, 5, 10], weights=[30, 20, 20, 15, 10, 4, 1])[0]
    unit_price = PRODUCTS[pid - 1][3]
    total = round(unit_price * qty * random.uniform(0.85, 1.0), 2)
    payment = random.choices(["Bank Transfer", "Credit Card", "E-Wallet", "Cash"], weights=[40, 30, 25, 5])[0]
    status = random.choices(["Completed", "Completed", "Completed", "Completed", "Pending", "Cancelled"], weights=[60, 15, 10, 5, 7, 3])[0]
    SALES.append((sid, sale_dt.strftime("%Y-%m-%d"), cid, pid, region[0], qty, unit_price, total, payment, status))
    sid += 1


def seed():
    """Create and populate the database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    # Load schema
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path) as f:
        conn.executescript(f.read())

    conn.executemany("INSERT INTO regions VALUES (?,?,?,?)", REGIONS)
    conn.executemany("INSERT INTO products VALUES (?,?,?,?,?,?)", PRODUCTS)
    conn.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?)", CUSTOMERS)
    conn.executemany("INSERT INTO sales(sale_id,sale_date,customer_id,product_id,region_id,quantity,unit_price,total_amount,payment_method,status) VALUES (?,?,?,?,?,?,?,?,?,?)", SALES)
    conn.commit()

    # Print summary
    print(f"[OK] Database seeded successfully!")
    print(f"   Regions:    {conn.execute('SELECT COUNT(*) FROM regions').fetchone()[0]}")
    print(f"   Products:   {conn.execute('SELECT COUNT(*) FROM products').fetchone()[0]}")
    print(f"   Customers:  {conn.execute('SELECT COUNT(*) FROM customers').fetchone()[0]}")
    print(f"   Sales:      {conn.execute('SELECT COUNT(*) FROM sales').fetchone()[0]}")
    print(f"   DB Path:    {DB_PATH}")
    conn.close()


if __name__ == "__main__":
    seed()
