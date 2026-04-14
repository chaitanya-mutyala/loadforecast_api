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
    "meter_001": "model1.pkl",
    "meter_002": "model2.pkl"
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
    quarter_hour:int
    lag_24h: float
    lag_5m: float
    curr_watts: float

# 3. FEATURE FORMAT (fix column mismatch too)
def format_features(status: CampusStatus):
    return pd.DataFrame([{
        'hour': status.hour,
        'quarter_hour': status.quarter_hour,
        'day_of_week': status.day_of_week,
        'curr_watts': status.curr_watts,
        'lag_5m': status.lag_5m,
        'lag_24h': status.lag_24h
    }])
def get_manual_forecast(models, input_df):
    target_names = [f'target_+{i*15}m' for i in range(1, 97)]
    
    predictions = []
    
    for col in target_names:
        if col in models:
            pred = models[col].predict(input_df)[0]
            predictions.append(pred)
        else:
            predictions.append(None)  # safer than np.nan for API
    
    return predictions
@app.post("/predict")
async def predict_load(status: CampusStatus):
    
    if status.meter_id not in MODELS:
        raise HTTPException(
            status_code=404,
            detail=f"Model for {status.meter_id} not found"
        )
    
    try:
        X = format_features(status)
        
        model_dict = MODELS[status.meter_id]  # THIS is now dict of 96 models
        
        forecast = get_manual_forecast(model_dict, X)
        
        return {
            "status": "success",
            "meter_id": status.meter_id,
            "timestamp": datetime.datetime.now().isoformat(),
            "prediction_96_points": forecast,
            "unit": "Watts",
            "resolution": "15 minutes"
        }
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Prediction failed")

@app.get("/health")
def health_check():
    return {"status": "healthy", "loaded_models": list(MODELS.keys())}