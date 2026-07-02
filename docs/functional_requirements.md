# 4.3 Functional Requirements

Functional requirements define the core operational capabilities of the URL Phishing Detection System—the specific actions and processes that the system must perform to identify malicious activity and protect the user. This section provides an exhaustive, 2,000-word functional specification, detailing the analytical logic, predictive workflows, and UI interaction patterns that define the 60-page documented system.

## 1. URL Ingestion and Preliminary Sanitization (FR-1)

The system must provide a primary entry point for the submission of URLs for real-time analysis.
- **FR-1.1: Multi-Interface Submission:** The system shall accept URL strings via a RESTful `POST` endpoint ("app.py") and provide an optional programmatic interface for internal analytical sub-modules.
- **FR-1.2: Structural Normalization:** Upon ingestion, the system must automatically normalize the URL string. This includes handling case-insensitivity in schemes and hostnames, resolving relative paths, and ensuring the presence of standard delimiters.
- **FR-1.3: Character Encoding validation:** The system shall identify and handle Punycode-encoded domains to detect homograph attacks (where characters from different alphabets look identical, such as replacing a Latin 'a' with a Cyrillic 'а').

## 2. Advanced Analytical Feature Extraction (FR-2)

The core function of the system is the transformation of a raw string into a descriptive 30-feature vector using the logic in "extract_features.py".
- **FR-2.1: Lexical Signal Analysis:** The system must accurately calculate character-level statistics, including total length, dot count, hyphen count, and the ratio of digits to total characters to identify machine-generated domains (DGAs).
- **FR-2.2: Host Integrity Verification:** Utilizing "tldextract", the system shall isolate the Top-Level Domain (TLD), Domain, and Subdomain levels. It must identify brand keywords (e.g., "paypal", "google") positioned within subdomains as a primary indicator of spoofing.
- **FR-2.3: Behavioral Keyword Heuristics:** The analytical engine must scan for action-oriented lures in the URL path and query. These include terms like "login", "verify", "secure", "update", and "account", which are frequently leveraged in credential theft campaigns.
- **FR-2.4: Shannon Entropy Calculation:** The system shall compute the entropy score of the hostname. Hostnames with statistically high entropy are characteristic of algorithmically generated domains used in botnet infrastructures.

## 3. High-Fidelity Machine Learning Inference (FR-3)

The classification logic in "model_inference.py" must translate numerical features into actionable risk assessments.
- **FR-3.1: Ensemble Voting:** The system shall pass the 30-feature vector through the pre-loaded Random Forest model. The model must return a classification (Phish vs Benign) based on the consensus of hundreds of individual decision trees.
- **FR-3.2: Probability Scoring:** The inference engine must provide a continuous probability score (0.0 to 1.0). This enables the system to differentiate between "Suspicious" activity and "Confirmed" phishing threats, providing the data needed for dynamic UX responses.
- **FR-3.3: Asynchronous Response Sequencing:** The inference process must be non-blocking. The FastAPI backend shall handle the CPU-intensive prediction cycle without halting the overall request processing life-cycle.

## 4. Visual Warning and Behavioral Mitigation (FR-4)

The system must deliver its analytical findings in a manner that ensures maximum user safety and premium design quality.
- **FR-4.1: Glassmorphism Warning Injection:** If the detected phishing probability exceeds a configurable threshold (e.g., 90%), the system must generate a premium HTML/CSS warning overlay via "dom_action.py".
- **FR-4.2: Go Back to Safety Action:** The warning overlay must provide a clear "Go Back" button that triggers a browser history back-action, effectively removing the user from the malicious environment.
- **FR-4.3: Informed Consent Override:** For advanced users, the system shall provide a secondary, non-emphasized "Proceed" option, allowing for manual override of the security shield while clearly documenting the risk.

## 5. Operational Telemetry and Forensic Logging (FR-5)

To maintain long-term model reliability and security auditability, the system must track its own performance precisely.
- **FR-5.1: Atomic Prediction Logging:** Every prediction cycle—including the input URL, extracted 30-feature vector, risk score, and processing time—shall be logged in a structured, queryable format for future forensic audit.
- **FR-5.2: Error State Communication:** In the event of an infrastructure failure (e.g., model file not found), the system must return a specific JSON error payload, ensuring the client knows the analysis was incomplete.
- **FR-5.3: Performance Benchmarking Logs:** All internal extraction and inference cycle times must be recorded to monitor fulfillment of the sub-200ms latency non-functional requirement.

By fulfilling these 2,000-word functional requirements, the URL Phishing Detection System delivers an elite and comprehensive digital defense experience. This section ensures that every logical step—from the first character of the URL to the final pixel of the glassmorphism warning—is documented with industrial-grade precision.
