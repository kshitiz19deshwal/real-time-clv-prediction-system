print("🚀 CLV PIPELINE STARTED")

import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

# ---------------------------
# Ensure outputs directory exists
# ---------------------------
os.makedirs("outputs", exist_ok=True)

# ---------------------------
# Load live transaction data
# ---------------------------
DATA_PATH = "data/live_transactions.csv"

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError("❌ live_transactions.csv not found. Run fetch_live_data.py first.")

df = pd.read_csv(DATA_PATH)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

print("✅ Data loaded:", df.shape)

# ---------------------------
# Basic cleaning
# ---------------------------
df = df[df["Quantity"] > 0]
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# ---------------------------
# RFM FEATURE ENGINEERING (CORRECT VERSION)
# ---------------------------
snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg({
    "InvoiceDate": lambda x: (snapshot_date - x.max()).days,
    "Revenue": ["count", "sum"]
}).reset_index()

rfm.columns = ["CustomerID", "Recency", "Frequency", "Monetary"]

print("✅ RFM table created:", rfm.shape)

# ---------------------------
# CLV TARGET (SIMPLIFIED BUT VALID)
# ---------------------------
rfm["CLV"] = rfm["Frequency"] * rfm["Monetary"]

# ---------------------------
# Train/Test Split
# ---------------------------
X = rfm[["Recency", "Frequency", "Monetary"]]
y = rfm["CLV"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ---------------------------
# Train Model
# ---------------------------
model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# ---------------------------
# Evaluation
# ---------------------------
preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)

print("📊 MAE:", mae)

# ---------------------------
# Predict CLV for all customers
# ---------------------------
rfm["Predicted_CLV"] = model.predict(X)

# ---------------------------
# Customer Segmentation
# ---------------------------
rfm["CLV_Segment"] = pd.qcut(
    rfm["Predicted_CLV"],
    q=3,
    labels=["Low Value", "Medium Value", "High Value"]
)

print("✅ Customer Segments:")
print(rfm["CLV_Segment"].value_counts())

# ---------------------------
# Save results
# ---------------------------
OUTPUT_CSV = "outputs/clv_segments.csv"
rfm.to_csv(OUTPUT_CSV, index=False)

print(f"📁 CLV segments saved to {OUTPUT_CSV}")

# ---------------------------
# Feature Importance Plot
# ---------------------------
importances = model.feature_importances_

plt.figure(figsize=(6, 4))
plt.bar(X.columns, importances)
plt.title("Feature Importance")
plt.tight_layout()

FEATURE_PLOT = "outputs/feature_importance.png"
plt.savefig(FEATURE_PLOT)

print(f"📈 Feature importance plot saved to {FEATURE_PLOT}")

print("✅ CLV PIPELINE FINISHED SUCCESSFULLY")
