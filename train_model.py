import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import StandardScaler

# Load dataset
data = pd.read_csv("dataset.csv")

# Feature engineering
data["is_rush_hour"] = data["hour_of_day"].apply(lambda h: 1 if (7 <= h <= 9 or 17 <= h <= 20) else 0)
data["is_weekend"] = data["day_of_week"].apply(lambda d: 1 if d >= 5 else 0)
data["traffic_distance"] = data["traffic_density"] * data["distance_km"]
data["rain_traffic"] = data["rainfall"] * data["traffic_density"]

features = [
    "distance_km", "traffic_density", "hour_of_day", "day_of_week",
    "rainfall", "is_rush_hour", "is_weekend", "traffic_distance", "rain_traffic"
]

X = data[features]
y = data["response_time"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train XGBoost-style Gradient Boosting
model = GradientBoostingRegressor(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=5,
    min_samples_split=4,
    subsample=0.85,
    random_state=42
)
model.fit(X_train, y_train)

predictions = model.predict(X_test)
r2 = r2_score(y_test, predictions)
mae = mean_absolute_error(y_test, predictions)

cv_scores = cross_val_score(model, X, y, cv=5, scoring="r2")

print("=" * 50)
print("  FIRE RESPONSE TIME PREDICTION MODEL")
print("=" * 50)
print(f"  R² Score       : {r2:.4f} ({r2*100:.2f}%)")
print(f"  MAE            : {mae:.4f} minutes")
print(f"  CV R² (5-fold) : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
print("=" * 50)

# Feature importance
importance = pd.Series(model.feature_importances_, index=features).sort_values(ascending=False)
print("\nTop Feature Importances:")
for feat, imp in importance.items():
    print(f"  {feat:<22}: {imp:.4f}")

# Save model and feature list
joblib.dump(model, "fire_model.pkl")
joblib.dump(features, "model_features.pkl")
print("\nModel saved as fire_model.pkl")
