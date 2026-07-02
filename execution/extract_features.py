"""
extract_features.py — 30-Feature Extraction for URL Phishing Detection

Extracts features grouped into 3 categories:
  - Lexical Features (1-10)
  - Host-based Features (11-20)
  - Page Behavior Features (21-30)
"""

import re
import math
import socket
from urllib.parse import urlparse, parse_qs
from collections import Counter

import tldextract  # type: ignore

# ---------- Constants ----------
SHORTENING_SERVICES = frozenset([
    "bit.ly", "t.co", "goo.gl", "tinyurl.com", "ow.ly", "is.gd",
    "buff.ly", "adf.ly", "bl.ink", "lnkd.in", "rb.gy", "cutt.ly",
    "shorturl.at", "tiny.cc",
])

SUSPICIOUS_KEYWORDS = frozenset([
    "login", "verify", "update", "secure", "account", "banking",
    "confirm", "password", "signin", "security", "alert", "suspend",
    "authenticate", "wallet", "paypal", "ebay", "amazon", "apple",
    "microsoft", "google", "facebook", "instagram", "netflix",
])

SUSPICIOUS_TLDS = frozenset([
    "tk", "ml", "ga", "cf", "gq", "xyz", "top", "pw", "cc",
    "buzz", "club", "work", "date", "racing", "win", "bid",
    "stream", "download", "loan", "cricket",
])

SUSPICIOUS_PORTS = frozenset([
    8080, 8443, 8888, 4443, 2082, 2083, 2086, 2087, 2095, 2096,
])


def _entropy(text: str) -> float:
    """Calculate Shannon entropy of a string."""
    if not text:
        return 0.0
    freq = Counter(text)
    length = len(text)
    return -sum((c / length) * math.log2(c / length) for c in freq.values())


def _has_ip_address(url: str) -> int:
    """Check if the URL uses an IP address instead of a domain name."""
    hostname = urlparse(url).hostname or ""
    # IPv4 pattern
    ipv4 = re.compile(
        r"^(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}"
        r"(?:25[0-5]|2[0-4]\d|[01]?\d\d?)$"
    )
    if ipv4.match(hostname):
        return 1
    # IPv6 quick check
    if ":" in hostname:
        try:
            socket.inet_pton(socket.AF_INET6, hostname)
            return 1
        except (socket.error, OSError):
            pass
    # Hex/octal encoded IP
    if re.match(r"^0x[\da-fA-F]+$", hostname) or re.match(r"^0[0-7]+$", hostname):
        return 1
    return 0


def _vowel_consonant_ratio(text: str) -> float:
    """Ratio of vowels to consonants in a string."""
    vowels = sum(1 for c in text.lower() if c in "aeiou")
    consonants = sum(1 for c in text.lower() if c.isalpha() and c not in "aeiou")
    return vowels / max(consonants, 1)


def _brand_in_subdomain(parsed_url, ext) -> int:
    """Check if a well-known brand name appears in the subdomain."""
    brands = {
        "google", "facebook", "apple", "microsoft", "amazon",
        "paypal", "netflix", "instagram", "twitter", "linkedin",
        "ebay", "dropbox", "chase", "wellsfargo", "bankofamerica",
    }
    subdomain = ext.subdomain.lower()
    return 1 if any(brand in subdomain for brand in brands) else 0


def extract_features(url: str) -> dict:
    """
    Extract 30 features from a given URL.

    Returns a dict with keys f1..f30 and human-readable aliases.
    """
    parsed = urlparse(url if "://" in url else f"http://{url}")
    ext = tldextract.extract(url)

    hostname = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""
    fragment = parsed.fragment or ""

    url_lower = url.lower()
    full_domain = f"{ext.subdomain}.{ext.domain}.{ext.suffix}" if ext.subdomain else f"{ext.domain}.{ext.suffix}"

    # ────────────────────────────────────────
    # LEXICAL FEATURES (1-10)
    # ────────────────────────────────────────
    f1_url_length = len(url)
    f2_dot_count = url.count(".")
    f3_hyphen_count = url.count("-")
    f4_at_symbol = 1 if "@" in url else 0
    f5_double_slash_redirect = 1 if url.rfind("//") > 7 else 0
    f6_prefix_suffix = 1 if "-" in (ext.domain or "") else 0
    f7_digit_count = sum(c.isdigit() for c in url)
    f8_digit_ratio = f7_digit_count / max(len(url), 1)
    f9_letter_count = sum(c.isalpha() for c in url)
    f10_special_char_count = sum(
        1 for c in url if not c.isalnum() and c not in (".", "/", ":", "-", "_")
    )

    # ────────────────────────────────────────
    # HOST-BASED FEATURES (11-20)
    # ────────────────────────────────────────
    f11_has_ip = _has_ip_address(url)
    f12_domain_age = -1  # Placeholder; WHOIS lookups are slow — handled async in API
    f13_https = 1 if parsed.scheme == "https" else 0
    f14_subdomain_count = len(ext.subdomain.split(".")) if ext.subdomain else 0
    f15_tld_length = len(ext.suffix) if ext.suffix else 0
    f16_domain_length = len(ext.domain) if ext.domain else 0
    f17_path_length = len(path)
    f18_query_length = len(query)
    f19_fragment_length = len(fragment)
    f20_is_shortened = 1 if full_domain.lower() in SHORTENING_SERVICES else 0

    # ────────────────────────────────────────
    # PAGE BEHAVIOR FEATURES (21-30)
    # ────────────────────────────────────────
    try:
        port = parsed.port
    except ValueError:
        port = None

    f21_suspicious_port = 1 if port and port in SUSPICIOUS_PORTS else 0
    f22_suspicious_keywords = sum(
        1 for kw in SUSPICIOUS_KEYWORDS if kw in url_lower
    )
    f23_url_entropy = round(float(_entropy(url)), 4)  # type: ignore
    f24_suspicious_tld_count = (
        1 if ext.suffix.lower() in SUSPICIOUS_TLDS else 0
    )
    f25_url_depth = path.strip("/").count("/") + 1 if path.strip("/") else 0
    f26_has_encoded_chars = 1 if "%" in url else 0
    f27_vowel_consonant_ratio = round(float(_vowel_consonant_ratio(url)), 4)  # type: ignore
    f28_brand_in_subdomain = _brand_in_subdomain(parsed, ext)
    f29_multiple_subdomains = 1 if f14_subdomain_count > 1 else 0
    f30_abnormal_url = (
        1 if hostname and hostname not in url else 0
    )

    features = {
        "url_length":            f1_url_length,
        "dot_count":             f2_dot_count,
        "hyphen_count":          f3_hyphen_count,
        "at_symbol":             f4_at_symbol,
        "double_slash_redirect": f5_double_slash_redirect,
        "prefix_suffix":         f6_prefix_suffix,
        "digit_count":           f7_digit_count,
        "digit_ratio":           f8_digit_ratio,
        "letter_count":          f9_letter_count,
        "special_char_count":    f10_special_char_count,
        "has_ip":                f11_has_ip,
        "domain_age":            f12_domain_age,
        "https":                 f13_https,
        "subdomain_count":       f14_subdomain_count,
        "tld_length":            f15_tld_length,
        "domain_length":         f16_domain_length,
        "path_length":           f17_path_length,
        "query_length":          f18_query_length,
        "fragment_length":       f19_fragment_length,
        "is_shortened":          f20_is_shortened,
        "suspicious_port":       f21_suspicious_port,
        "suspicious_keywords":   f22_suspicious_keywords,
        "url_entropy":           f23_url_entropy,
        "suspicious_tld":        f24_suspicious_tld_count,
        "url_depth":             f25_url_depth,
        "has_encoded_chars":     f26_has_encoded_chars,
        "vowel_consonant_ratio": f27_vowel_consonant_ratio,
        "brand_in_subdomain":    f28_brand_in_subdomain,
        "multiple_subdomains":   f29_multiple_subdomains,
        "abnormal_url":          f30_abnormal_url,
    }
    return features


# Feature names in order — used by model training / inference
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


if __name__ == "__main__":
    import json
    test_urls = [
        "https://www.google.com",
        "http://192.168.1.1/phishing/login.html?user=admin",
        "http://secure-login-paypal.com.suspicious.tk/verify?id=12345&token=abc",
    ]
    for u in test_urls:
        print(f"\n{'='*60}")
        print(f"URL: {u}")
        feats = extract_features(u)
        print(json.dumps(feats, indent=2))
