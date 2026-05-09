# ⚡ NIT Andhra Load Forecast API

A FastAPI-based machine learning API for short-term electrical load forecasting in the Smart Campus Energy Monitoring System at NIT Andhra Pradesh.

The API predicts the next 24 hours of campus electrical load using trained Random Forest regression models and serves forecasting data for real-time visualization dashboards.

---

# 🚀 Live API

| Service | Link |
|---|---|
| 🌐 API Base URL | https://loadforecast-api.onrender.com |
| 📘 Swagger Documentation | https://loadforecast-api.onrender.com/docs |
| ❤️ Health Check | https://loadforecast-api.onrender.com/health |

---

# 📌 Features

- FastAPI-based REST API
- Multi-meter forecasting support
- Random Forest ML models
- Predicts 96 future points (15-minute intervals)
- Real-time JSON API responses
- Health monitoring endpoint
- Render cloud deployment

---

# 🧠 Machine Learning Workflow

The API uses historical energy consumption data and predicts future load demand based on:

- Current power usage
- Previous 5-minute load
- Previous 24-hour load
- Hour of day
- Day of week
- Quarter-hour interval

Each meter has an independent trained model stored as `.pkl` files.

---

# 🏗 Supported Meters

| Meter ID |
|---|
| `meter_001` |
| `meter_002` |

---

# 📡 API Endpoints

## 1️⃣ Health Check

### Endpoint
```http
GET /health
```

### Example
```http
https://loadforecast-api.onrender.com/health
```

### Sample Response
```json
{
  "status": "healthy",
  "loaded_models": [
    "meter_001",
    "meter_002"
  ]
}
```

---

# 2️⃣ Predict Future Load

### Endpoint
```http
POST /predict
```

### Full URL
```http
https://loadforecast-api.onrender.com/predict
```

---

# 📥 Input Data Format

### Request Body
```json
{
  "meter_id": "meter_001",
  "hour": 14,
  "day_of_week": 2,
  "quarter_hour": 3,
  "lag_24h": 4250.5,
  "lag_5m": 4310.2,
  "curr_watts": 4388.7
}
```

---

# 📘 Input Parameter Description

| Field | Type | Description |
|---|---|---|
| `meter_id` | string | Target meter identifier |
| `hour` | integer | Current hour (0-23) |
| `day_of_week` | integer | Day index (0-6) |
| `quarter_hour` | integer | Quarter interval in hour |
| `lag_24h` | float | Load value from previous day |
| `lag_5m` | float | Load value from previous 5 minutes |
| `curr_watts` | float | Current load value in watts |

---

# 📤 Expected Output

### Sample Response
```json
{
  "status": "success",
  "meter_id": "meter_001",
  "timestamp": "2026-05-09T12:30:15.124512",
  "prediction_96_points": [
    4421.4,
    4450.8,
    4488.1
  ],
  "unit": "Watts",
  "resolution": "15 minutes"
}
```

---

# 📊 Prediction Details

- Total Predictions: 96
- Resolution: 15 minutes
- Forecast Window: 24 hours

The API returns an array containing predicted load values for the next 24 hours.

---

# 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI |
| ML Framework | Scikit-learn |
| Model Storage | Joblib |
| Data Processing | Pandas |
| Deployment | Render |
| Language | Python |

---

# ▶️ Run Locally

## Clone Repository
```bash
git clone https://github.com/yourusername/loadforecast_api.git
cd loadforecast_api
```

## Install Dependencies
```bash
pip install -r requirements.txt
```

## Start Server
```bash
uvicorn main:app --reload
```

---

# 📂 Project Structure

```bash
loadforecast_api/
│── main.py
│── model1.pkl
│── model2.pkl
│── requirements.txt
│── README.md
```

---

# 🔮 Future Improvements

- LSTM-based deep learning forecasting
- Automated retraining pipeline
- Multi-building analytics
- Anomaly detection
- Energy optimization recommendations
- Role-based API authentication

---

# 👨‍💻 Developer

**Chaitanya Mutyala**  
B.Tech EEE, NIT Andhra Pradesh

---

# 📜 License

MIT License
