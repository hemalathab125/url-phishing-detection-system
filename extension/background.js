/**
 * background.js — PhishGuard Service Worker (Manifest V3)
 *
 * Intercepts tab URL changes and sends URLs to FastAPI /predict endpoint.
 * Relays phishing results to the content script for DOM warning injection.
 */

const API_BASE = "http://localhost:8000";

// ──────────────────────────────────────────────
// Tab Navigation Listener
// ──────────────────────────────────────────────
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  // Only trigger on completed navigation with a real URL
  if (changeInfo.status !== "complete" || !tab.url) return;

  // Skip internal Chrome pages
  if (
    tab.url.startsWith("chrome://") ||
    tab.url.startsWith("chrome-extension://") ||
    tab.url.startsWith("about:") ||
    tab.url.startsWith("edge://")
  ) {
    return;
  }

  try {
    const result = await analyzeUrl(tab.url);

    if (result && result.is_phishing) {
      // Update badge to warn user
      chrome.action.setBadgeText({ text: "⚠", tabId });
      chrome.action.setBadgeBackgroundColor({ color: "#ef4444", tabId });
    } else {
      chrome.action.setBadgeText({ text: "✓", tabId });
      chrome.action.setBadgeBackgroundColor({ color: "#22c55e", tabId });
    }

    // Send result to content script
    if (result) {
      try {
        await chrome.tabs.sendMessage(tabId, {
          action: "phishing_result",
          data: result,
        });
      } catch {
        // Content script not ready yet — that's OK
      }
    }
  } catch (err) {
    console.error("[PhishGuard] Analysis failed:", err.message);
    chrome.action.setBadgeText({ text: "?", tabId });
    chrome.action.setBadgeBackgroundColor({ color: "#64748b", tabId });
  }
});

// ──────────────────────────────────────────────
// API Communication
// ──────────────────────────────────────────────
async function analyzeUrl(url) {
  try {
    const response = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    if (!response.ok) {
      console.warn(`[PhishGuard] API error: ${response.status}`);
      return null;
    }

    return await response.json();
  } catch (err) {
    console.warn("[PhishGuard] Cannot reach API:", err.message);
    return null;
  }
}

// ──────────────────────────────────────────────
// Message Handler (from popup or content scripts)
// ──────────────────────────────────────────────
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === "scan_url") {
    analyzeUrl(message.url).then((result) => {
      sendResponse({ success: !!result, data: result });
    });
    return true; // Keep channel open for async response
  }

  if (message.action === "get_status") {
    fetch(`${API_BASE}/health`)
      .then((res) => res.json())
      .then((data) => sendResponse({ online: true, data }))
      .catch(() => sendResponse({ online: false }));
    return true;
  }
});

// Log startup
console.log("[PhishGuard] Service worker started");
