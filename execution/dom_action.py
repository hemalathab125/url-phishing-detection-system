"""
dom_action.py — DOM Warning Injection for Phishing Detection

Generates the HTML/CSS warning overlay to inject into a webpage
when phishing probability exceeds the 95% threshold.
"""

PHISHING_WARNING_THRESHOLD = 0.95


def generate_warning_html(probability: float, url: str) -> str:
    """
    Generate a phishing warning HTML overlay.

    Args:
        probability: Phishing probability (0.0 – 1.0)
        url: The suspicious URL

    Returns:
        HTML string for DOM injection, or empty string if below threshold
    """
    if probability < PHISHING_WARNING_THRESHOLD:
        return ""

    risk_pct = round(probability * 100, 1)

    html = f"""
<div class="phish-warning" id="phish-warning-overlay" style="
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 2147483647;
    background: rgba(220, 38, 38, 0.97);
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: white;
    backdrop-filter: blur(8px);
">
    <div style="
        text-align: center;
        max-width: 560px;
        padding: 48px 40px;
        background: rgba(0, 0, 0, 0.3);
        border-radius: 20px;
        border: 2px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 25px 60px rgba(0, 0, 0, 0.5);
    ">
        <div style="font-size: 64px; margin-bottom: 16px;">⚠️</div>
        <h1 style="
            font-size: 28px;
            font-weight: 800;
            margin: 0 0 12px 0;
            letter-spacing: -0.5px;
        ">Phishing Threat Detected</h1>
        <p style="
            font-size: 16px;
            opacity: 0.9;
            margin: 0 0 20px 0;
            line-height: 1.5;
        ">
            This website has been identified as a potential phishing site
            with <strong>{risk_pct}% confidence</strong>.
        </p>
        <div style="
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 14px 20px;
            margin-bottom: 24px;
            word-break: break-all;
            font-size: 13px;
            font-family: 'SF Mono', 'Fira Code', monospace;
            color: #fca5a5;
            max-height: 60px;
            overflow: hidden;
        ">{url}</div>
        <div style="display: flex; gap: 12px; justify-content: center; flex-wrap: wrap;">
            <button onclick="window.history.back()" style="
                padding: 12px 28px;
                background: white;
                color: #dc2626;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: 700;
                cursor: pointer;
                transition: transform 0.15s;
            " onmouseover="this.style.transform='scale(1.05)'"
              onmouseout="this.style.transform='scale(1)'">
                ← Go Back to Safety
            </button>
            <button onclick="document.getElementById('phish-warning-overlay').remove()" style="
                padding: 12px 28px;
                background: rgba(255,255,255,0.15);
                color: white;
                border: 1px solid rgba(255,255,255,0.3);
                border-radius: 10px;
                font-size: 15px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.15s;
            " onmouseover="this.style.transform='scale(1.05)'"
              onmouseout="this.style.transform='scale(1)'">
                Proceed Anyway
            </button>
        </div>
        <p style="
            font-size: 12px;
            opacity: 0.6;
            margin-top: 20px;
        ">Protected by URL Phishing Detection System</p>
    </div>
</div>
"""
    return html.strip()


def should_inject_warning(probability: float) -> bool:
    """Check if the phishing probability exceeds the injection threshold."""
    return probability >= PHISHING_WARNING_THRESHOLD


def get_warning_payload(probability: float, url: str) -> dict:
    """
    Build the complete payload for the content script.

    Returns:
        {
            "should_warn": bool,
            "threshold": float,
            "probability": float,
            "html": str
        }
    """
    return {
        "should_warn": should_inject_warning(probability),
        "threshold": PHISHING_WARNING_THRESHOLD,
        "probability": round(probability, 4),
        "html": generate_warning_html(probability, url),
    }


if __name__ == "__main__":
    # Demo
    print("=== Below threshold (0.80) ===")
    payload = get_warning_payload(0.80, "https://example.com")
    print(f"should_warn: {payload['should_warn']}")
    print(f"html length: {len(payload['html'])}")

    print("\n=== Above threshold (0.98) ===")
    payload = get_warning_payload(0.98, "http://secure-paypal-login.suspicious.tk/verify")
    print(f"should_warn: {payload['should_warn']}")
    print(payload["html"][:200] + "...")
