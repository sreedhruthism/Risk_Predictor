from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Health Risk Predictor API")

# Allow requests from Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class HealthData(BaseModel):
    age: int
    bmi: float
    systolic_bp: float
    diastolic_bp: float
    cholesterol: float

@app.post("/predict")
def predict_health_risk(data: HealthData):
    """
    Simple example health risk formula:
    - Higher BMI increases risk
    - Higher blood pressure increases risk
    - Higher cholesterol increases risk
    - Older age increases risk
    Risk score is clamped between 0 and 100
    """
    risk_score = (
        (data.bmi - 18.5) * 1.5 +
        (data.systolic_bp - 120) * 0.5 +
        (data.diastolic_bp - 80) * 0.3 +
        (data.cholesterol - 200) * 0.2 +
        (data.age - 30) * 0.3
    )
    risk_score = min(max(risk_score, 0), 100)
    return {"prediction": round(risk_score, 2)}
