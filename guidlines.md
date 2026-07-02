# Project Initialization: Phishing Detection System

## 1. Directive (Layer 1: What to do)
[cite_start]**Objective:** Deploy a real-time URL analysis system using a Random Forest Classifier with 97.4% accuracy[cite: 10, 16].
[cite_start]**Scope:** Detect zero-hour phishing domains that evade traditional blacklists[cite: 4, 9, 29].
[cite_start]**Inputs:** URL strings captured via Chrome Extension (Manifest V3)[cite: 10, 24].
[cite_start]**Tools:** FastAPI backend for scalable inference[cite: 10, 26, 67].

---

## 2. Orchestration (Layer 2: Decisions)
### Operating Principles:
- **Check Existing Tools:** Before writing new scripts, check `execution/` for existing feature extraction logic.
- [cite_start]**Intelligent Routing:** - Receive URL from Extension frontend[cite: 35].
    - [cite_start]Trigger 30-feature extraction (Lexical, Host-based, Page Behavior)[cite: 10, 36].
    - [cite_start]Call the FastAPI `/predict` endpoint for a risk score[cite: 36, 37].
- **Error Handling:** If backend inference fails, read the error message and stack trace to self-correct the script.

---

## 3. Execution (Layer 3: Doing the work)
### Deterministic Python Scripts:
- [cite_start]**`execution/extract_features.py`**: Must extract 30 key features, including domain age (WHOIS), URL length, and JS anomalies[cite: 5, 10, 59].
- **`execution/model_inference.py`**: 
    - [cite_start]Load `RandomForestClassifier(n_estimators=100)`[cite: 60].
    - [cite_start]Execute prediction based on the 70/30 split training logic[cite: 60].
- [cite_start]**`execution/dom_action.py`**: Inject `<div class="phish-warning">` into the DOM when probability exceeds the 95% threshold[cite: 37, 61].

---

## Why This Works
By pushing complexity into **deterministic code** in the `execution/` folder, we ensure that 90% accuracy per step translates to a reliable system, allowing the agent to focus solely on high-level decision-making.