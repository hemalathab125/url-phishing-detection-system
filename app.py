"""
app.py — FastAPI Backend for URL Phishing Detection System

Endpoints:
  POST /predict   — Analyze a URL and return phishing risk score
  GET  /health    — Health check
  GET  /          — API info
"""

import traceback
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from execution.extract_features import extract_features
from execution.model_inference import predict, load_model
from execution.dom_action import get_warning_payload

# ──────────────────────────────────────────────
# App Setup
# ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pre-load the model on startup for fast inference."""
    try:
        load_model()
        print("✅ Model loaded successfully on startup")
    except FileNotFoundError as e:
        print(f"⚠️  Model not found: {e}")
        print("   Run 'python train_model.py' to train the model first.")
    yield

app = FastAPI(
    title="URL Phishing Detection API",
    description="Real-time URL analysis using Random Forest Classifier with 30-feature extraction",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow Chrome Extension and local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ──────────────────────────────────────────────
# Models
# ──────────────────────────────────────────────
class URLRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048, description="URL to analyze")


class PredictionResponse(BaseModel):
    url: str
    prediction: int
    probability: float
    confidence: float
    is_phishing: bool
    risk_level: str
    warning_payload: dict
    features: dict
    timestamp: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    timestamp: str




# ──────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────
@app.get("/")
async def root():
    """API information."""
    return {
        "name": "URL Phishing Detection API",
        "version": "1.0.0",
        "endpoints": {
            "POST /predict": "Analyze a URL for phishing risk",
            "GET /health": "Health check",
        },
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        load_model()
        model_loaded = True
    except Exception:
        model_loaded = False

    return HealthResponse(
        status="healthy" if model_loaded else "degraded",
        model_loaded=model_loaded,
        timestamp=datetime.utcnow().isoformat(),
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict_url(request: URLRequest):
    """
    Analyze a URL and return phishing prediction.

    Pipeline:
      1. Extract 30 features from the URL
      2. Run Random Forest inference
      3. Generate DOM warning payload if probability > 95%
    """
    try:
        # Step 1: Feature extraction
        features = extract_features(request.url)

        # Step 2: Model prediction
        result = predict(features)

        # Step 3: Generate warning payload
        warning = get_warning_payload(result["probability"], request.url)

        return PredictionResponse(
            url=request.url,
            prediction=result["prediction"],
            probability=result["probability"],
            confidence=result["confidence"],
            is_phishing=result["is_phishing"],
            risk_level=result["risk_level"],
            warning_payload=warning,
            features=features,
            timestamp=datetime.utcnow().isoformat(),
        )

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=503,
            detail={
                "error": "Model not loaded",
                "message": str(e),
                "fix": "Run 'python train_model.py' to train and save the model.",
            },
        )
    except Exception as e:
        # Detailed error for self-correction per guidlines.md
        raise HTTPException(
            status_code=500,
            detail={
                "error": type(e).__name__,
                "message": str(e),
                "stack_trace": traceback.format_exc(),
            },
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)



