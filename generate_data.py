"""
generate_data.py
Generates a synthetic business dataset (transactions) used by the
Business KPI Dashboard. Run this once to create data/business_data.csv
"""

import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = ["Product A", "Product B", "Product C", "Product D", "Product E"]
SEGMENTS = ["Enterprise", "SMB", "Consumer"]

START_DATE = "2023-01-01"
END_DATE = "2024-12-31"

def generate_business_data(n_rows: int = 6000) -> pd.DataFrame:
    date_range = pd.date_range(START_DATE, END_DATE, freq="D")
    dates = np.random.choice(date_range, size=n_rows)

    regions = np.random.choice(REGIONS, size=n_rows, p=[0.25, 0.2, 0.2, 0.2, 0.15])
    products = np.random.choice(PRODUCTS, size=n_rows)
    segments = np.random.choice(SEGMENTS, size=n_rows, p=[0.3, 0.4, 0.3])

    # Simulate mild upward trend + seasonality in revenue
    day_index = pd.Series(dates).map(lambda d: (pd.Timestamp(d) - pd.Timestamp(START_DATE)).days)
    trend = day_index * 0.03
    seasonality = 200 * np.sin(2 * np.pi * day_index / 365)
    base_revenue = 500 + trend + seasonality
    noise = np.random.normal(0, 150, size=n_rows)
    revenue = np.clip(base_revenue + noise, 20, None)

    cost_ratio = np.random.uniform(0.45, 0.75, size=n_rows)
    cost = revenue * cost_ratio
    profit = revenue - cost

    customer_id = np.random.randint(1000, 1000 + int(n_rows * 0.4), size=n_rows)
    new_customer_flag = np.random.choice([0, 1], size=n_rows, p=[0.7, 0.3])

    units_sold = np.random.randint(1, 25, size=n_rows)

    df = pd.DataFrame({
        "date": pd.to_datetime(dates),
        "region": regions,
        "product": products,
        "segment": segments,
        "customer_id": customer_id,
        "new_customer": new_customer_flag,
        "units_sold": units_sold,
        "revenue": revenue.round(2),
        "cost": cost.round(2),
        "profit": profit.round(2),
    })

    df = df.sort_values("date").reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = generate_business_data()
    out_dir = Path(__file__).parent / "data"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "business_data.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} rows -> {out_path}")
