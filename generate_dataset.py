import pandas as pd
import numpy as np

np.random.seed(42)
n = 2000

hours = np.random.randint(0, 24, n)
days = np.random.randint(0, 7, n)
rainfall = np.random.choice([0, 0, 0, 1, 2, 3], n)
distance = np.round(np.random.uniform(1.5, 12.0, n), 2)

# Traffic density based on hour (rush hours = high)
def traffic_density(hour):
    if 7 <= hour <= 9 or 17 <= hour <= 20:
        return np.random.randint(3, 5)
    elif 10 <= hour <= 16:
        return np.random.randint(2, 4)
    else:
        return np.random.randint(1, 3)

traffic = np.array([traffic_density(h) for h in hours])

# Realistic response time formula
response_time = (
    distance * 1.8
    + traffic * 1.5
    + rainfall * 0.8
    + (hours >= 22).astype(int) * (-1.5)  # faster at night
    + (days >= 5).astype(int) * (-0.5)    # faster on weekends
    + np.random.normal(0, 0.8, n)
)
response_time = np.clip(np.round(response_time, 2), 3, 35)

df = pd.DataFrame({
    "distance_km": distance,
    "traffic_density": traffic,
    "hour_of_day": hours,
    "day_of_week": days,
    "rainfall": rainfall,
    "response_time": response_time
})

df.to_csv("dataset.csv", index=False)
print(f"Dataset generated: {len(df)} rows")
print(df.head())
