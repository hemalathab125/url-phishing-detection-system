"""
model_inference.py — Random Forest Model Loading & Prediction

Loads the trained RandomForestClassifier from disk and provides
a simple prediction interface.
"""

import os
import numpy as np  # type: ignore
import joblib  # type: ignore

# Path to the saved model
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "phishing_model.pkl")

# Feature names must match training order
FEATURE_NAMES = [
    "url_length", "dot_count", "hyphen_count", "at_symbol",
    "double_slash_redirect", "prefix_suffix", "digit_count", "digit_ratio",
    "letter_count", "special_char_count", "has_ip", "domain_age",
    "https", "subdomain_count", "tld_length", "domain_length",
    "path_length", "query_length", "fragment_length", "is_shortened",
    "suspicious_port", "suspicious_keywords", "url_entropy", "suspicious_tld",
    "url_depth", "has_encoded_chars", "vowel_consonant_ratio",
    "brand_in_subdomain", "multiple_subdomains", "abnormal_url",
]

# Global model cache
_model = None


def load_model():
    """Load the Random Forest model from disk (cached)."""
    global _model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Model file not found at {MODEL_PATH}. "
                "Run 'python train_model.py' first to train and save the model."
            )
        _model = joblib.load(MODEL_PATH)
        print(f"[model_inference] Model loaded from {MODEL_PATH}")
    return _model


def predict(features_dict: dict) -> dict:
    """
    Predict whether a URL is phishing or legitimate.

    Args:
        features_dict: Dictionary with 30 feature values (from extract_features)

    Returns:
        {
            "prediction": 0 or 1 (0 = legitimate, 1 = phishing),
            "probability": float (probability of phishing class),
            "confidence": float (max class probability),
            "is_phishing": bool,
            "risk_level": "low" | "medium" | "high" | "critical"
        }
    """
    model = load_model()

    # Build feature vector in correct order
    feature_vector = []
    for name in FEATURE_NAMES:
        val = features_dict.get(name, 0)
        # Replace sentinel values (e.g., domain_age = -1 when unavailable)
        # Use 1500 (neutral median) to avoid biasing prediction
        if name == "domain_age" and val == -1:
            val = 1500
        elif val == -1:
            val = 0
        feature_vector.append(float(val))

    X = np.array([feature_vector])

    prediction = int(model.predict(X)[0])
    probabilities = model.predict_proba(X)[0]

    phishing_prob = float(probabilities[1]) if len(probabilities) > 1 else float(probabilities[0])
    confidence = float(max(probabilities))

    # Classify risk level
    if phishing_prob < 0.3:
        risk_level = "low"
    elif phishing_prob < 0.6:
        risk_level = "medium"
    elif phishing_prob < 0.95:
        risk_level = "high"
    else:
        risk_level = "critical"

    return {
        "prediction": prediction,
        "probability": round(float(phishing_prob), 4),  # type: ignore
        "confidence": round(float(confidence), 4),  # type: ignore
        "is_phishing": prediction == 1,
        "risk_level": risk_level,
    }


if __name__ == "__main__":
    # Quick test
    sample_features = {name: 0 for name in FEATURE_NAMES}
    sample_features["url_length"] = 85
    sample_features["dot_count"] = 5
    sample_features["suspicious_keywords"] = 3
    sample_features["https"] = 0
    sample_features["has_ip"] = 1

    result = predict(sample_features)
    print(f"Prediction: {result}")
