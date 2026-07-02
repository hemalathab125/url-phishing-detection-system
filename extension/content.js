/**
 * content.js — PhishGuard Content Script
 *
 * Injects a phishing warning overlay into the DOM when the backend
 * determines the current page is a phishing threat (probability > 95%).
 */

(() => {
  "use strict";

  const WARNING_OVERLAY_ID = "phish-warning-overlay";
  const THRESHOLD = 0.95;

  // ──────────────────────────────────────────────
  // Listen for messages from background / popup
  // ──────────────────────────────────────────────
  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === "phishing_result" && message.data) {
      handlePhishingResult(message.data);
      sendResponse({ received: true });
    }
    return false;
  });

  // ──────────────────────────────────────────────
  // Handle Phishing Result
  // ──────────────────────────────────────────────
  function handlePhishingResult(data) {
    // Remove any existing overlay first
    removeWarning();

    // Only inject if probability exceeds threshold
    if (data.probability < THRESHOLD) {
      return;
    }

    // If the server provided warning HTML, use it
    if (data.warning_payload && data.warning_payload.html) {
      injectWarningHtml(data.warning_payload.html);
    } else {
      // Fallback: build our own warning
      injectFallbackWarning(data.probability, data.url || window.location.href);
    }
  }

  // ──────────────────────────────────────────────
  // Inject Warning HTML from Server
  // ──────────────────────────────────────────────
  function injectWarningHtml(html) {
    const wrapper = document.createElement("div");
    wrapper.id = WARNING_OVERLAY_ID + "-wrapper";
    wrapper.innerHTML = html;

    // Ensure it's on top of everything
    const overlay = wrapper.firstElementChild;
    if (overlay) {
      overlay.style.zIndex = "2147483647";
    }

    document.body.appendChild(wrapper);
  }

  // ──────────────────────────────────────────────
  // Fallback Warning (if server HTML not available)
  // ──────────────────────────────────────────────
  function injectFallbackWarning(probability, url) {
    const pct = Math.round(probability * 100);

    const overlay = document.createElement("div");
    overlay.id = WARNING_OVERLAY_ID;
    overlay.className = "phish-warning";

    Object.assign(overlay.style, {
      position: "fixed",
      top: "0",
      left: "0",
      width: "100vw",
      height: "100vh",
      zIndex: "2147483647",
      background: "rgba(220, 38, 38, 0.97)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
      color: "white",
      backdropFilter: "blur(8px)",
    });

    overlay.innerHTML = `
      <div style="text-align:center;max-width:520px;padding:48px 40px;background:rgba(0,0,0,0.3);border-radius:20px;border:2px solid rgba(255,255,255,0.15);">
        <div style="font-size:64px;margin-bottom:16px;">⚠️</div>
        <h1 style="font-size:28px;font-weight:800;margin:0 0 12px 0;">Phishing Threat Detected</h1>
        <p style="font-size:16px;opacity:0.9;margin:0 0 20px 0;line-height:1.5;">
          This website has been identified as a potential phishing site
          with <strong>${pct}% confidence</strong>.
        </p>
        <div style="background:rgba(0,0,0,0.3);border-radius:10px;padding:14px 20px;margin-bottom:24px;word-break:break-all;font-size:13px;font-family:monospace;color:#fca5a5;max-height:60px;overflow:hidden;">
          ${url}
        </div>
        <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;">
          <button id="phish-go-back" style="padding:12px 28px;background:white;color:#dc2626;border:none;border-radius:10px;font-size:15px;font-weight:700;cursor:pointer;">
            ← Go Back to Safety
          </button>
          <button id="phish-dismiss" style="padding:12px 28px;background:rgba(255,255,255,0.15);color:white;border:1px solid rgba(255,255,255,0.3);border-radius:10px;font-size:15px;font-weight:600;cursor:pointer;">
            Proceed Anyway
          </button>
        </div>
        <p style="font-size:12px;opacity:0.6;margin-top:20px;">Protected by PhishGuard</p>
      </div>
    `;

    document.body.appendChild(overlay);

    // Button handlers
    document.getElementById("phish-go-back")?.addEventListener("click", () => {
      window.history.back();
    });

    document.getElementById("phish-dismiss")?.addEventListener("click", () => {
      removeWarning();
    });
  }

  // ──────────────────────────────────────────────
  // Remove Warning
  // ──────────────────────────────────────────────
  function removeWarning() {
    const existing = document.getElementById(WARNING_OVERLAY_ID);
    if (existing) existing.remove();

    const wrapper = document.getElementById(WARNING_OVERLAY_ID + "-wrapper");
    if (wrapper) wrapper.remove();
  }

})();
