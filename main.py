from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import datetime
import logging

# Setup logging to see what's happening in Render logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="NIT Andhra Load Forecast API")




# 1. LOAD MODELS ON STARTUP
# Using a dictionary makes it easy to add 'meter_003' later if needed
MODELS = {}
MODEL_FILES = {
    "meter_001": "meter_001_model.pkl",
    "meter_002": "meter_002_model.pkl"
}

@app.on_event("startup")
def load_models():
    for meter_id, file_path in MODEL_FILES.items():
        try:
            MODELS[meter_id] = joblib.load(file_path)
            logger.info(f"Successfully loaded model for {meter_id}")
        except Exception as e:
            logger.error(f"Failed to load {file_path}: {e}")



# 2. DEFINE DATA SCHEMA
class CampusStatus(BaseModel):
    meter_id: str  # New field to identify which meter we are talking about
    hour: int          # 0 to 23
    day_of_week: int  # 0 to 6
    vll_avg: float
    freq: float
    lag_24h: float
    lag_5m: float
    curr_watts: float

# 3. HELPER FUNCTION FOR FEATURE ALIGNMENT
def format_features(status: CampusStatus):
    now = datetime.datetime.now()
    # Ensure columns match EXACTLY with your training 'features' list
    return pd.DataFrame([{
        'hour': status.hour,
        'day_of_week': status.day_of_week,
        'VLL_AVG': status.vll_avg,
        'freq': status.freq,
        'lag_24h': status.lag_24h,
        'lag_5m': status.lag_5m,
        'Watts_Total': status.curr_watts 
    }])

# 4. PREDICTION ENDPOINT
@app.post("/predict")
async def predict_load(status: CampusStatus):
    # Check if meter exists
    if status.meter_id not in MODELS:
        raise HTTPException(
            status_code=404, 
            detail=f"Model for {status.meter_id} not found. Available: {list(MODELS.keys())}"
        )
    
    try:
        X = format_features(status)
        
        # Select the correct model from our dictionary
        model = MODELS[status.meter_id]
        prediction = model.predict(X)[0]
        
        return {
            "status": "success",
            "meter_id": status.meter_id,
            "timestamp": datetime.datetime.now().isoformat(),
            "prediction_96_points": prediction.tolist(),
            "unit": "Watts",
            "resolution": "15 minutes"
        }
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error during prediction")

@app.get("/health")
def health_check():
    return {"status": "healthy", "loaded_models": list(MODELS.keys())}