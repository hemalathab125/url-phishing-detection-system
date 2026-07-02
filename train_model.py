"""
train_model.py — Train the Random Forest Classifier for Phishing Detection

Generates a synthetic dataset with realistic feature distributions,
trains a RandomForestClassifier(n_estimators=100) with 70/30 split,
and saves the model to models/phishing_model.pkl.
"""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────
NUM_SAMPLES = 5000
TEST_SIZE = 0.30
RANDOM_STATE = 42
N_ESTIMATORS = 100

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "phishing_model.pkl")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DATASET_PATH = os.path.join(DATA_DIR, "dataset.csv")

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


def generate_synthetic_dataset(n_samples: int = NUM_SAMPLES) -> pd.DataFrame:
    """
    Generate a synthetic phishing dataset with realistic feature distributions.
    
    Legitimate URLs tend to have:
      - Shorter length, fewer special chars, HTTPS, known TLDs, fewer suspicious keywords
    Phishing URLs tend to have:
      - Longer length, more special chars, no HTTPS, suspicious TLDs, more keywords, IP use
    """
    rng = np.random.RandomState(RANDOM_STATE)
    n_legit = n_samples // 2
    n_phish = n_samples - n_legit

    # ---- Legitimate URLs ----
    legit = pd.DataFrame({
        "url_length":            rng.normal(45, 12, n_legit).clip(15, 100).astype(int),
        "dot_count":             rng.poisson(2, n_legit).clip(1, 5),
        "hyphen_count":          rng.poisson(0.3, n_legit).clip(0, 3),
        "at_symbol":             rng.binomial(1, 0.01, n_legit),
        "double_slash_redirect": rng.binomial(1, 0.02, n_legit),
        "prefix_suffix":         rng.binomial(1, 0.05, n_legit),
        "digit_count":           rng.poisson(2, n_legit).clip(0, 10),
        "digit_ratio":           rng.uniform(0.0, 0.1, n_legit).round(4),
        "letter_count":          rng.normal(35, 8, n_legit).clip(10, 80).astype(int),
        "special_char_count":    rng.poisson(1, n_legit).clip(0, 5),
        "has_ip":                rng.binomial(1, 0.01, n_legit),
        "domain_age":            np.where(rng.random(n_legit) < 0.3, 1500, rng.normal(3000, 1000, n_legit).clip(365, 8000)).astype(int),
        "https":                 rng.binomial(1, 0.92, n_legit),
        "subdomain_count":       rng.poisson(0.5, n_legit).clip(0, 2),
        "tld_length":            rng.choice([2, 3, 3, 3, 4], n_legit),
        "domain_length":         rng.normal(8, 3, n_legit).clip(3, 20).astype(int),
        "path_length":           rng.normal(15, 8, n_legit).clip(0, 50).astype(int),
        "query_length":          rng.exponential(5, n_legit).clip(0, 40).astype(int),
        "fragment_length":       rng.exponential(1, n_legit).clip(0, 15).astype(int),
        "is_shortened":          rng.binomial(1, 0.02, n_legit),
        "suspicious_port":       rng.binomial(1, 0.01, n_legit),
        "suspicious_keywords":   rng.poisson(0.2, n_legit).clip(0, 2),
        "url_entropy":           rng.normal(3.5, 0.4, n_legit).clip(2.0, 5.0).round(4),
        "suspicious_tld":        rng.binomial(1, 0.02, n_legit),
        "url_depth":             rng.poisson(1.2, n_legit).clip(0, 5),
        "has_encoded_chars":     rng.binomial(1, 0.05, n_legit),
        "vowel_consonant_ratio": rng.normal(0.55, 0.1, n_legit).clip(0.2, 1.0).round(4),
        "brand_in_subdomain":    rng.binomial(1, 0.01, n_legit),
        "multiple_subdomains":   rng.binomial(1, 0.05, n_legit),
        "abnormal_url":          rng.binomial(1, 0.02, n_legit),
    })
    legit["label"] = 0

    # ---- Phishing URLs ----
    phish = pd.DataFrame({
        "url_length":            rng.normal(78, 20, n_phish).clip(30, 200).astype(int),
        "dot_count":             rng.poisson(4, n_phish).clip(2, 10),
        "hyphen_count":          rng.poisson(2, n_phish).clip(0, 8),
        "at_symbol":             rng.binomial(1, 0.15, n_phish),
        "double_slash_redirect": rng.binomial(1, 0.25, n_phish),
        "prefix_suffix":         rng.binomial(1, 0.45, n_phish),
        "digit_count":           rng.poisson(6, n_phish).clip(1, 20),
        "digit_ratio":           rng.uniform(0.05, 0.3, n_phish).round(4),
        "letter_count":          rng.normal(50, 15, n_phish).clip(15, 120).astype(int),
        "special_char_count":    rng.poisson(4, n_phish).clip(1, 15),
        "has_ip":                rng.binomial(1, 0.18, n_phish),
        "domain_age":            np.where(rng.random(n_phish) < 0.3, 1500, rng.normal(90, 60, n_phish).clip(0, 365)).astype(int),
        "https":                 rng.binomial(1, 0.35, n_phish),
        "subdomain_count":       rng.poisson(2, n_phish).clip(0, 6),
        "tld_length":            rng.choice([2, 2, 3, 3, 5, 6], n_phish),
        "domain_length":         rng.normal(15, 5, n_phish).clip(5, 35).astype(int),
        "path_length":           rng.normal(35, 15, n_phish).clip(5, 100).astype(int),
        "query_length":          rng.exponential(20, n_phish).clip(0, 100).astype(int),
        "fragment_length":       rng.exponential(3, n_phish).clip(0, 30).astype(int),
        "is_shortened":          rng.binomial(1, 0.12, n_phish),
        "suspicious_port":       rng.binomial(1, 0.15, n_phish),
        "suspicious_keywords":   rng.poisson(2.5, n_phish).clip(0, 8),
        "url_entropy":           rng.normal(4.3, 0.5, n_phish).clip(3.0, 6.0).round(4),
        "suspicious_tld":        rng.binomial(1, 0.35, n_phish),
        "url_depth":             rng.poisson(3, n_phish).clip(1, 8),
        "has_encoded_chars":     rng.binomial(1, 0.35, n_phish),
        "vowel_consonant_ratio": rng.normal(0.4, 0.12, n_phish).clip(0.1, 0.9).round(4),
        "brand_in_subdomain":    rng.binomial(1, 0.25, n_phish),
        "multiple_subdomains":   rng.binomial(1, 0.45, n_phish),
        "abnormal_url":          rng.binomial(1, 0.3, n_phish),
    })
    phish["label"] = 1

    df = pd.concat([legit, phish], ignore_index=True).sample(frac=1, random_state=RANDOM_STATE).reset_index(drop=True)
    return df


def train_and_save():
    """Train the model and save to disk."""
    print("=" * 60)
    print("  URL Phishing Detection — Model Training")
    print("=" * 60)

    # 1. Generate dataset
    print(f"\n[1/4] Generating synthetic dataset ({NUM_SAMPLES} samples)...")
    df = generate_synthetic_dataset(NUM_SAMPLES)
    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(DATASET_PATH, index=False)
    print(f"      Dataset saved to {DATASET_PATH}")
    print(f"      Class distribution: {dict(df['label'].value_counts())}")

    # 2. Split
    print(f"\n[2/4] Splitting data (70/30)...")
    X = df[FEATURE_NAMES].values
    y = df["label"].values
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    print(f"      Train: {len(X_train)} | Test: {len(X_test)}")

    # 3. Train
    print(f"\n[3/4] Training RandomForestClassifier (n_estimators={N_ESTIMATORS})...")
    model = RandomForestClassifier(
        n_estimators=N_ESTIMATORS,
        random_state=RANDOM_STATE,
        n_jobs=-1,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
    )
    model.fit(X_train, y_train)

    # 4. Evaluate
    print("\n[4/4] Evaluating model...")
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"\n{'─' * 40}")
    print(f"  Accuracy: {accuracy * 100:.2f}%")
    print(f"{'─' * 40}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]))

    cm = confusion_matrix(y_test, y_pred)
    print("Confusion Matrix:")
    print(f"  [[TN={cm[0][0]}  FP={cm[0][1]}]")
    print(f"   [FN={cm[1][0]}  TP={cm[1][1]}]]")

    # 5. Feature importance (top 10)
    importances = model.feature_importances_
    top_indices = np.argsort(importances)[::-1][:10]
    print("\nTop 10 Feature Importances:")
    for i, idx in enumerate(top_indices, 1):
        print(f"  {i:2d}. {FEATURE_NAMES[idx]:25s} — {importances[idx]:.4f}")

    # 6. Save model
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\n✅ Model saved to {MODEL_PATH}")
    print(f"   Model size: {os.path.getsize(MODEL_PATH) / 1024:.1f} KB")

    return model, accuracy


if __name__ == "__main__":
    train_and_save()
