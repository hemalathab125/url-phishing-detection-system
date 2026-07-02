/**
 * popup.js — PhishGuard Chrome Extension Popup Logic
 *
 * Handles URL scanning, gauge animation, feature display, and scan history.
 */

const API_BASE = "http://localhost:8000";
const GAUGE_ARC_LENGTH = 251.2; // Total arc length of SVG gauge path

// ──────────────────────────────────────────────
// DOM Elements
// ──────────────────────────────────────────────
const elements = {
  currentUrl: document.getElementById("currentUrl"),
  apiStatus: document.getElementById("apiStatus"),
  gaugeArc: document.getElementById("gaugeArc"),
  gaugeValue: document.getElementById("gaugeValue"),
  gaugeLabel: document.getElementById("gaugeLabel"),
  riskBadge: document.getElementById("riskBadge"),
  riskIcon: document.getElementById("riskIcon"),
  riskText: document.getElementById("riskText"),
  scanBtn: document.getElementById("scanBtn"),
  featuresPanel: document.getElementById("featuresPanel"),
  featuresGrid: document.getElementById("featuresGrid"),
  historyList: document.getElementById("historyList"),
};

// ──────────────────────────────────────────────
// State
// ──────────────────────────────────────────────
let currentTabUrl = "";
let isScanning = false;

// ──────────────────────────────────────────────
// Initialization
// ──────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", async () => {
  await loadCurrentTab();
  await checkApiStatus();
  loadHistory();

  elements.scanBtn.addEventListener("click", scanUrl);
});

async function loadCurrentTab() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab?.url) {
      currentTabUrl = tab.url;
      elements.currentUrl.textContent = tab.url;
    } else {
      elements.currentUrl.textContent = "No URL available";
    }
  } catch (err) {
    elements.currentUrl.textContent = "Unable to get URL";
  }
}

async function checkApiStatus() {
  try {
    const res = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(3000) });
    const data = await res.json();
    elements.apiStatus.classList.toggle("online", data.model_loaded);
    elements.apiStatus.classList.toggle("offline", !data.model_loaded);
    elements.apiStatus.title = data.model_loaded ? "API Online" : "Model Not Loaded";
  } catch {
    elements.apiStatus.classList.add("offline");
    elements.apiStatus.title = "API Offline";
  }
}

// ──────────────────────────────────────────────
// Scan URL
// ──────────────────────────────────────────────
async function scanUrl() {
  if (isScanning || !currentTabUrl) return;

  // Ignore chrome:// and extension pages
  if (currentTabUrl.startsWith("chrome://") || currentTabUrl.startsWith("chrome-extension://")) {
    showError("Cannot scan internal Chrome pages");
    return;
  }

  setScanning(true);

  try {
    const res = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: currentTabUrl }),
      signal: AbortSignal.timeout(10000),
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail?.message || `Server error (${res.status})`);
    }

    const data = await res.json();
    displayResult(data);
    saveToHistory(data);

    // Send result to content script for DOM warning injection
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (tab?.id) {
        chrome.tabs.sendMessage(tab.id, {
          action: "phishing_result",
          data: data,
        });
      }
    } catch {
      // Content script might not be available on some pages
    }

  } catch (err) {
    showError(err.message || "Failed to connect to API");
  } finally {
    setScanning(false);
  }
}

function setScanning(scanning) {
  isScanning = scanning;
  elements.scanBtn.disabled = scanning;
  elements.scanBtn.querySelector(".scan-btn-text").style.display = scanning ? "none" : "";
  elements.scanBtn.querySelector(".scan-btn-loading").style.display = scanning ? "" : "none";
}

// ──────────────────────────────────────────────
// Display Results
// ──────────────────────────────────────────────
function displayResult(data) {
  const pct = Math.round(data.probability * 100);

  // Animate gauge
  animateGauge(data.probability);

  // Update gauge value
  elements.gaugeValue.textContent = `${pct}%`;
  elements.gaugeLabel.textContent = data.is_phishing ? "Phishing Risk" : "Safe Score";

  // Update risk badge
  const riskConfig = {
    low: { icon: "✅", text: "Low Risk — Likely Safe", class: "low" },
    medium: { icon: "⚠️", text: "Medium Risk — Exercise Caution", class: "medium" },
    high: { icon: "🔶", text: "High Risk — Likely Phishing", class: "high" },
    critical: { icon: "🚨", text: "CRITICAL — Phishing Detected!", class: "critical" },
  };
  const config = riskConfig[data.risk_level] || riskConfig.low;

  elements.riskBadge.className = `risk-badge ${config.class}`;
  elements.riskIcon.textContent = config.icon;
  elements.riskText.textContent = config.text;

  // Display key features
  displayFeatures(data.features);
}

function animateGauge(probability) {
  const targetDash = probability * GAUGE_ARC_LENGTH;
  let current = 0;
  const duration = 800;
  const start = performance.now();

  function step(timestamp) {
    const elapsed = timestamp - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic

    current = eased * targetDash;
    elements.gaugeArc.setAttribute("stroke-dasharray", `${current} ${GAUGE_ARC_LENGTH}`);

    if (progress < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

function displayFeatures(features) {
  const keyFeatures = [
    { key: "url_length", label: "URL Length" },
    { key: "has_ip", label: "Has IP", isDanger: v => v === 1 },
    { key: "https", label: "HTTPS", isSafe: v => v === 1 },
    { key: "suspicious_keywords", label: "Sus. Keywords", isDanger: v => v > 0 },
    { key: "suspicious_tld", label: "Sus. TLD", isDanger: v => v === 1 },
    { key: "subdomain_count", label: "Subdomains" },
    { key: "url_entropy", label: "Entropy" },
    { key: "brand_in_subdomain", label: "Brand Spoof", isDanger: v => v === 1 },
    { key: "dot_count", label: "Dot Count" },
    { key: "special_char_count", label: "Special Chars" },
  ];

  elements.featuresGrid.innerHTML = "";
  for (const feat of keyFeatures) {
    const val = features[feat.key];
    if (val === undefined) continue;

    let valClass = "";
    if (feat.isDanger && feat.isDanger(val)) valClass = "danger";
    else if (feat.isSafe && feat.isSafe(val)) valClass = "safe";

    const item = document.createElement("div");
    item.className = "feature-item";
    item.innerHTML = `
      <span class="feature-name">${feat.label}</span>
      <span class="feature-value ${valClass}">${val}</span>
    `;
    elements.featuresGrid.appendChild(item);
  }

  elements.featuresPanel.style.display = "block";
}

function showError(message) {
  elements.riskBadge.className = "risk-badge high";
  elements.riskIcon.textContent = "❌";
  elements.riskText.textContent = message;
}

// ──────────────────────────────────────────────
// Scan History
// ──────────────────────────────────────────────
function saveToHistory(data) {
  chrome.storage.local.get("scanHistory", (result) => {
    const history = result.scanHistory || [];
    history.unshift({
      url: data.url,
      probability: data.probability,
      risk_level: data.risk_level,
      timestamp: Date.now(),
    });
    // Keep last 20
    chrome.storage.local.set({ scanHistory: history.slice(0, 20) });
    renderHistory(history.slice(0, 5));
  });
}

function loadHistory() {
  chrome.storage.local.get("scanHistory", (result) => {
    const history = result.scanHistory || [];
    if (history.length > 0) renderHistory(history.slice(0, 5));
  });
}

function renderHistory(history) {
  if (!history.length) return;

  elements.historyList.innerHTML = "";
  for (const entry of history) {
    const dotClass = entry.probability < 0.3 ? "safe" :
      entry.probability < 0.6 ? "warning" : "danger";
    const pct = Math.round(entry.probability * 100);

    const item = document.createElement("div");
    item.className = "history-item";
    item.innerHTML = `
      <span class="history-dot ${dotClass}"></span>
      <span class="history-url" title="${entry.url}">${entry.url}</span>
      <span class="history-score" style="color: var(--accent-${dotClass === 'safe' ? 'green' : dotClass === 'warning' ? 'yellow' : 'red'})">${pct}%</span>
    `;
    elements.historyList.appendChild(item);
  }
}
