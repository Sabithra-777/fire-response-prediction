import pandas as pd
from sklearn.ensemble import RandomForestRegressor

# Load dataset
data = pd.read_csv("dataset.csv")

X = data.drop("response_time", axis=1)
y = data["response_time"]

# Train model
model = RandomForestRegressor(n_estimators=100)
model.fit(X, y)

# Example stations
stations = {
    "Station A": [3.0, 3, 18, 0],
    "Station B": [5.0, 1, 18, 0],
    "Station C": [4.0, 2, 18, 0],
}

predicted_times = {}

for station, features in stations.items():
    predicted_time = model.predict([features])[0]
    predicted_times[station] = predicted_time

print("Predicted Response Times:")
for station, time in predicted_times.items():
    print(station, ":", round(time, 2), "minutes")

best_station = min(predicted_times, key=predicted_times.get)

print("\nDispatch:", best_station)