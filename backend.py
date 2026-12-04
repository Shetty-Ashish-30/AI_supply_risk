
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import joblib

# Create API
app = FastAPI(title="RiskWise AI Backend")

# Load trained model
model = joblib.load("riskwise_model.pkl")

# Load feature names
columns = joblib.load("model_columns.pkl")


# Receive order data
class OrderData(BaseModel):
    features: dict


# Prediction API
@app.post("/predict")
def predict_risk(order: OrderData):

    try:
        # Check required features
        if set(order.features.keys()) != set(columns):
            raise HTTPException(
                status_code=400,
                detail="Incorrect input features"
            )

        # Convert input into DataFrame
        input_data = pd.DataFrame(
            [[order.features[col] for col in columns]],
            columns=columns
        )

        # Predict
        prediction = int(model.predict(input_data)[0])

        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        return {
            "prediction": prediction,
            "risk_probability": round(probability * 100, 2),
            "risk_status": (
                "High Risk" if prediction == 1
                else "Low Risk"
            )
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/")
def home():
    return {
        "message": "RiskWise AI Backend is running"
    }
