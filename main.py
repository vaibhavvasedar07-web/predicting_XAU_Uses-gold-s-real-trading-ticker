from contextlib import asynccontextmanager
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

MODEL_PATH = "gold-price.joblib"
DATA_PATH = "goldstock v1.csv"

model = None
history_df = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, history_df
    model = joblib.load(MODEL_PATH)
    df = pd.read_csv(DATA_PATH)
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])
    df["Date"] = pd.to_datetime(df["Date"])
    history_df = df.sort_values("Date").reset_index(drop=True)
    yield


app = FastAPI(title="Gold Price Prediction API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GoldFeatures(BaseModel):
    Open: float = Field(..., gt=0)
    High: float = Field(..., gt=0)
    Low: float = Field(..., gt=0)
    Volume: float = Field(..., ge=0)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.get("/history")
def get_history(limit: int = 120):
    if history_df is None:
        raise HTTPException(status_code=503, detail="History data not loaded")
    tail = history_df.tail(max(1, min(limit, len(history_df)))).copy()
    tail["Date"] = tail["Date"].dt.strftime("%Y-%m-%d")
    return tail[["Date", "Open", "High", "Low", "Close", "Volume"]].to_dict(orient="records")


@app.post("/predict")
def predict(payload: GoldFeatures):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    input_df = pd.DataFrame([payload.model_dump()])
    predicted_close = float(model.predict(input_df)[0])
    return {
        "predicted_close": round(predicted_close, 2),
        "inputs": payload.model_dump(),
    }