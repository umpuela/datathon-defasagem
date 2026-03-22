from typing import Any

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException

from datathon_defasagem.config import settings

from .schemas import StudentData

app = FastAPI(title="Passos Mágicos - Risco de Defasagem")

if not settings.model_path.exists():
    raise FileNotFoundError(
        f"Model not found at {settings.model_path}. Please train the model first."
    )

bundle = joblib.load(settings.model_path)
model_pipeline = bundle["pipeline"]
threshold = bundle["threshold"]


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "online", "model_version": "1.0.0"}


@app.post("/predict")
def predict_risk(student: StudentData) -> dict[str, Any]:
    try:
        data_dict = student.model_dump()
        df_input = pd.DataFrame([data_dict])

        y_prob = model_pipeline.predict_proba(df_input)[:, 1][0]

        prediction = 1 if y_prob >= threshold else 0

        return {
            "probability": round(float(y_prob), 4),
            "risk_label": "High Risk" if prediction == 1 else "Low/No Risk",
            "threshold_used": threshold,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
