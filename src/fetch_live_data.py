import pandas as pd
from datetime import datetime
import random
import os

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

def fetch_from_api():
    import requests
    url = "https://fakestoreapi.com/carts"
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    data = response.json()

    records = []
    for cart in data:
        for item in cart["products"]:
            records.append({
                "CustomerID": cart["userId"],
                "InvoiceDate": datetime.now(),
                "Quantity": item["quantity"],
                "UnitPrice": random.randint(10, 100)
            })
    return pd.DataFrame(records)


def generate_live_data():
    # Simulate near real-time transactions
    records = []
    now = datetime.now()

    for _ in range(random.randint(20, 50)):
        records.append({
            "CustomerID": random.randint(1000, 1100),
            "InvoiceDate": now,
            "Quantity": random.randint(1, 5),
            "UnitPrice": random.randint(10, 100)
        })

    return pd.DataFrame(records)


# MAIN EXECUTION
try:
    df_live = fetch_from_api()
    source = "API"
except Exception:
    df_live = generate_live_data()
    source = "SIMULATED LIVE DATA"

# Save data
file_path = "data/live_transactions.csv"

if os.path.exists(file_path):
    df_existing = pd.read_csv(file_path)
    df_live = pd.concat([df_existing, df_live], ignore_index=True)

df_live.to_csv(file_path, index=False)

print(f"✅ Live transaction data updated using {source}")
print(f"📁 Saved to {file_path}")
