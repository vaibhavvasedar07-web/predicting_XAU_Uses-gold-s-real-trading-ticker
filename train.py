import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# 1. Load and sort chronologically (newest rows are at the top in goldstock v1.csv)
df = pd.read_csv("goldstock v1.csv")
if "Unnamed: 0" in df.columns:
    df = df.drop(columns=["Unnamed: 0"])

df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)

features = ["Open", "High", "Low", "Volume"]
target = "Close"

X = df[features]
y = df[target]

# 2. Time-based split (first 80% train, latest 20% test — no future leakage)
split_idx = int(len(df) * 0.8)
X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

# 3. Build and train pipeline
pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LinearRegression()),
])
pipeline.fit(X_train, y_train)

# 4. Evaluate
preds = pipeline.predict(X_test)
print(f"MAE: ${mean_absolute_error(y_test, preds):.2f}")
print(f"R2 Score: {r2_score(y_test, preds):.4f}")

# 5. Save model
joblib.dump(pipeline, "gold-price.joblib")
print("Saved model to gold-price.joblib")