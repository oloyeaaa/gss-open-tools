"""
Tool: martech_scanner
Purpose: Detect marketing tools installed on any website from HTML, JS, headers, and DNS.
         Scores the stack across 4 dimensions and flags redundancies.
Inputs:
  url (str) -- e.g. "hubspot.com" or "https://hubspot.com"
Outputs:
  dict with:
    url, date_scanned, pages_checked,
    tools_detected: [{name, category, evidence, estimated_cost}],
    categories: {category: [tool_names]},
    redundancies: [{category, tools, note}],
    scores: {dimension: {score, max, signals}},
    total_score: int (0-100),
    estimated_annual_cost: str,
    tool_count: int
Dependencies: requests, beautifulsoup4, playwright, dnspython
API Keys: None required
"""

import os
import re
import json
import time
import argparse
import requests
import dns.resolver
from datetime import date
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# ── Signature Registry ────────────────────────────────────────────────────────
# Each tool: name, category, detection patterns, estimated cost range

SIGNATURES = {
    # Analytics
    "Google Analytics": {
        "category": "Analytics",
        "patterns": ["gtag.js", "google-analytics.com/analytics.js", "googletagmanager.com/gtag", "window.dataLayer"],
        "cost": "$0 - $150,000/yr",
    },
    "Adobe Analytics": {
        "category": "Analytics",
        "patterns": ["omniture", "s_code.js", "AppMeasurement.js", "2o7.net", "demdex.net"],
        "cost": "$100,000 - $500,000/yr",
    },
    "Mixpanel": {
        "category": "Analytics",
        "patterns": ["cdn.mxpnl.com", "mixpanel.com/track", "mixpanel.init"],
        "cost": "$0 - $25,000/yr",
    },
    "Amplitude": {
        "category": "Analytics",
        "patterns": ["cdn.amplitude.com", "amplitude.getInstance", "amplitude.min.js"],
        "cost": "$0 - $50,000/yr",
    },
    "Heap": {
        "category": "Analytics",
        "patterns": ["cdn.heapanalytics.com", "heap.load", "heapanalytics"],
        "cost": "$0 - $50,000/yr",
    },
    "Hotjar": {
        "category": "Analytics",
        "patterns": ["static.hotjar.com", "hotjar.com/c/hotjar", "hj.q"],
        "cost": "$0 - $1,000/yr",
    },
    "FullStory": {
        "category": "Analytics",
        "patterns": ["fullstory.com/s/fs.js", "window._fs_host", "FullStory"],
        "cost": "$0 - $40,000/yr",
    },
    "Pendo": {
        "category": "Analytics",
        "patterns": ["cdn.pendo.io", "pendo.initialize", "pendo-"],
        "cost": "$15,000 - $100,000/yr",
    },
    "Plausible": {
        "category": "Analytics",
        "patterns": ["plausible.io/js", "plausible.io/api"],
        "cost": "$0 - $1,000/yr",
    },
    "Matomo": {
        "category": "Analytics",
        "patterns": ["matomo.js", "piwik.js", "matomo.php"],
        "cost": "$0 - $5,000/yr",
    },

    # Marketing Automation
    "HubSpot": {
        "category": "Marketing Automation",
        "patterns": ["js.hs-scripts.com", "js.hsforms.net", "hbspt.forms", "hs-analytics.net", "hubspot.com"],
        "cost": "$0 - $60,000/yr",
    },
    "Marketo": {
        "category": "Marketing Automation",
        "patterns": ["munchkin.marketo.net", "marketo.com", "mktoForms2"],
        "cost": "$15,000 - $100,000/yr",
    },
    "Pardot": {
        "category": "Marketing Automation",
        "patterns": ["pi.pardot.com", "pardot.com", "piAId", "piCId"],
        "cost": "$15,000 - $75,000/yr",
    },
    "ActiveCampaign": {
        "category": "Marketing Automation",
        "patterns": ["trackcmp.net", "activehosted.com", "activecampaign.com"],
        "cost": "$0 - $10,000/yr",
    },
    "Mailchimp": {
        "category": "Marketing Automation",
        "patterns": ["chimpstatic.com", "list-manage.com", "mc.us", "mailchimp.com"],
        "cost": "$0 - $5,000/yr",
    },
    "Brevo": {
        "category": "Marketing Automation",
        "patterns": ["sibautomation.com", "sendinblue.com", "sib-conversations"],
        "cost": "$0 - $5,000/yr",
    },
    "Klaviyo": {
        "category": "Marketing Automation",
        "patterns": ["static.klaviyo.com", "klaviyo.com/onsite", "a.]klaviyo.com"],
        "cost": "$0 - $25,000/yr",
    },

    # Chat & Support
    "Intercom": {
        "category": "Chat",
        "patterns": ["widget.intercom.io", "intercomcdn.com", "Intercom(", "intercom-"],
        "cost": "$0 - $50,000/yr",
    },
    "Drift": {
        "category": "Chat",
        "patterns": ["js.driftt.com", "drift.com", "driftt.com"],
        "cost": "$0 - $50,000/yr",
    },
    "Zendesk": {
        "category": "Chat",
        "patterns": ["static.zdassets.com", "zopim.com", "zendesk.com/embeddable"],
        "cost": "$0 - $25,000/yr",
    },
    "Crisp": {
        "category": "Chat",
        "patterns": ["client.crisp.chat", "crisp.chat/static"],
        "cost": "$0 - $5,000/yr",
    },
    "LiveChat": {
        "category": "Chat",
        "patterns": ["cdn.livechatinc.com", "livechatinc.com"],
        "cost": "$0 - $5,000/yr",
    },

    # Tag Management
    "Google Tag Manager": {
        "category": "Tag Management",
        "patterns": ["googletagmanager.com/gtm.js", "GTM-"],
        "cost": "$0",
    },
    "Segment": {
        "category": "Tag Management",
        "patterns": ["cdn.segment.com", "analytics.js", "segment.io"],
        "cost": "$0 - $120,000/yr",
    },
    "Tealium": {
        "category": "Tag Management",
        "patterns": ["tags.tiqcdn.com", "tealium.com", "utag.js"],
        "cost": "$25,000 - $150,000/yr",
    },

    # Ads & Pixels
    "Google Ads": {
        "category": "Ads",
        "patterns": ["googleadservices.com", "googlesyndication.com", "google_conversion", "adsbygoogle"],
        "cost": "Variable (ad spend)",
    },
    "Meta Pixel": {
        "category": "Ads",
        "patterns": ["connect.facebook.net", "fbevents.js", "fbq(", "facebook.com/tr"],
        "cost": "Variable (ad spend)",
    },
    "LinkedIn Insight Tag": {
        "category": "Ads",
        "patterns": ["snap.licdn.com", "li.lms-analytics", "linkedin.com/insight"],
        "cost": "Variable (ad spend)",
    },
    "Twitter Pixel": {
        "category": "Ads",
        "patterns": ["static.ads-twitter.com", "twq(", "t.co/i/adsct"],
        "cost": "Variable (ad spend)",
    },
    "TikTok Pixel": {
        "category": "Ads",
        "patterns": ["analytics.tiktok.com", "ttq.load"],
        "cost": "Variable (ad spend)",
    },

    # CMS
    "WordPress": {
        "category": "CMS",
        "patterns": ["wp-content", "wp-includes", "wp-json", 'name="generator" content="WordPress'],
        "cost": "$0 - $5,000/yr",
    },
    "Webflow": {
        "category": "CMS",
        "patterns": ["assets.website-files.com", "webflow.com", 'name="generator" content="Webflow'],
        "cost": "$0 - $5,000/yr",
    },
    "Squarespace": {
        "category": "CMS",
        "patterns": ["static1.squarespace.com", "squarespace.com", "sqsp"],
        "cost": "$200 - $600/yr",
    },
    "Wix": {
        "category": "CMS",
        "patterns": ["static.parastorage.com", "wix.com", "wixsite.com"],
        "cost": "$0 - $500/yr",
    },
    "Shopify": {
        "category": "CMS",
        "patterns": ["cdn.shopify.com", "myshopify.com", "Shopify.theme"],
        "cost": "$400 - $24,000/yr",
    },
    "Next.js": {
        "category": "CMS",
        "patterns": ["_next/static", "__next", "__NEXT_DATA__"],
        "cost": "$0",
    },

    # CDN & Performance
    "Cloudflare": {
        "category": "CDN",
        "patterns": ["cdnjs.cloudflare.com", "cloudflare-static"],
        "header_patterns": ["cf-ray", "cf-cache-status"],
        "cost": "$0 - $25,000/yr",
    },
    "Vercel": {
        "category": "CDN",
        "patterns": [],
        "header_patterns": ["x-vercel-id", "x-vercel-cache"],
        "cost": "$0 - $5,000/yr",
    },
    "Fastly": {
        "category": "CDN",
        "patterns": [],
        "header_patterns": ["x-served-by", "x-fastly-request-id"],
        "cost": "$0 - $50,000/yr",
    },
    "Akamai": {
        "category": "CDN",
        "patterns": ["akamaized.net", "akamai.net"],
        "header_patterns": ["x-akamai-transformed"],
        "cost": "$50,000 - $500,000/yr",
    },

    # A/B Testing
    "Optimizely": {
        "category": "A/B Testing",
        "patterns": ["cdn.optimizely.com", "optimizely.js"],
        "cost": "$0 - $100,000/yr",
    },
    "VWO": {
        "category": "A/B Testing",
        "patterns": ["dev.visualwebsiteoptimizer.com", "vwo_", "VWO"],
        "cost": "$0 - $15,000/yr",
    },
    "LaunchDarkly": {
        "category": "A/B Testing",
        "patterns": ["app.launchdarkly.com", "launchdarkly"],
        "cost": "$10,000 - $100,000/yr",
    },
    "AB Tasty": {
        "category": "A/B Testing",
        "patterns": ["abtasty.com", "try.abtasty.com"],
        "cost": "$0 - $30,000/yr",
    },

    # Privacy & Consent
    "OneTrust": {
        "category": "Privacy",
        "patterns": ["cdn.cookielaw.org", "onetrust.com", "optanon"],
        "cost": "$0 - $50,000/yr",
    },
    "Cookiebot": {
        "category": "Privacy",
        "patterns": ["consent.cookiebot.com", "cookiebot.com"],
        "cost": "$0 - $5,000/yr",
    },
    "TrustArc": {
        "category": "Privacy",
        "patterns": ["consent.trustarc.com", "trustarc.com"],
        "cost": "$10,000 - $100,000/yr",
    },
    "Osano": {
        "category": "Privacy",
        "patterns": ["cmp.osano.com", "osano.com"],
        "cost": "$0 - $10,000/yr",
    },

    # SEO
    "Yoast": {
        "category": "SEO",
        "patterns": ["yoast-schema", "yoast.com", "wp-content/plugins/wordpress-seo"],
        "cost": "$0 - $500/yr",
    },
    "RankMath": {
        "category": "SEO",
        "patterns": ["rank-math", "rankmath"],
        "cost": "$0 - $500/yr",
    },

    # Social Proof
    "Trustpilot": {
        "category": "Social Proof",
        "patterns": ["widget.trustpilot.com", "trustpilot.com/review"],
        "cost": "$0 - $20,000/yr",
    },
    "G2": {
        "category": "Social Proof",
        "patterns": ["g2crowd.com", "g2.com/products"],
        "cost": "$0 - $30,000/yr",
    },
}

# Essential categories for Stack Coverage scoring
ESSENTIAL_CATEGORIES = ["Analytics", "Marketing Automation", "CMS", "Privacy", "Tag Management"]

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


# ── Fetching ──────────────────────────────────────────────────────────────────

def _normalise_url(url: str) -> str:
    """Ensure URL has scheme."""
    url = url.strip().rstrip("/")
    if not url.startswith("http"):
        url = f"https://{url}"
    return url


def fetch_pages(url: str) -> dict:
    """Fetch HTML and headers from key pages. Returns {page_url: {html, headers}}."""
    base = _normalise_url(url)
    domain = urlparse(base).netloc
    pages_to_check = [
        base,
        f"{base}/blog",
        f"{base}/pricing",
        f"{base}/contact",
    ]

    results = {}
    for page_url in pages_to_check:
        try:
            resp = requests.get(
                page_url,
                headers={"User-Agent": USER_AGENT},
                timeout=15,
                allow_redirects=True,
            )
            if resp.status_code == 200:
                results[page_url] = {
                    "html": resp.text,
                    "headers": dict(resp.headers),
                }
                print(f"  [OK] {page_url} ({len(resp.text):,} chars)")
            else:
                print(f"  [SKIP] {page_url} (HTTP {resp.status_code})")
        except Exception as e:
            print(f"  [SKIP] {page_url} ({e})")

    return results


def fetch_js_rendered(url: str) -> str:
    """Use Playwright to get JS-rendered HTML for the homepage."""
    base = _normalise_url(url)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(user_agent=USER_AGENT)
            page.goto(base, wait_until="networkidle", timeout=20000)
            html = page.content()
            browser.close()
            print(f"  [JS]  {base} ({len(html):,} chars via Playwright)")
            return html
    except Exception as e:
        print(f"  [JS]  Playwright failed: {e}")
        return ""


# ── Detection ─────────────────────────────────────────────────────────────────

def detect_from_html(html: str) -> list:
    """Match tool signatures against HTML content."""
    found = []
    html_lower = html.lower()

    for tool_name, sig in SIGNATURES.items():
        for pattern in sig.get("patterns", []):
            if pattern.lower() in html_lower:
                found.append({
                    "name": tool_name,
                    "category": sig["category"],
                    "evidence": f"Pattern '{pattern}' found in HTML",
                    "estimated_cost": sig["cost"],
                })
                break  # One match per tool is enough

    return found


def detect_from_headers(all_headers: dict) -> list:
    """Match tool signatures against HTTP response headers."""
    found = []
    # Merge all page headers into one lowercase set
    merged = {}
    for page_url, data in all_headers.items():
        for k, v in data.get("headers", {}).items():
            merged[k.lower()] = v.lower()

    for tool_name, sig in SIGNATURES.items():
        for pattern in sig.get("header_patterns", []):
            if pattern.lower() in merged:
                found.append({
                    "name": tool_name,
                    "category": sig["category"],
                    "evidence": f"Header '{pattern}' found",
                    "estimated_cost": sig["cost"],
                })
                break

    return found


def detect_from_dns(domain: str) -> list:
    """Check DNS TXT and CNAME records for marketing tool signatures."""
    found = []
    txt_signatures = {
        "google-site-verification": ("Google Search Console", "SEO"),
        "facebook-domain-verification": ("Meta Business", "Ads"),
        "hubspot-developer-verification": ("HubSpot", "Marketing Automation"),
        "ms=": ("Microsoft 365", "Infrastructure"),
        "v=spf1": ("SPF Record", "Email Infrastructure"),
        "v=DMARC": ("DMARC", "Email Infrastructure"),
    }

    try:
        answers = dns.resolver.resolve(domain, "TXT")
        for rdata in answers:
            txt = rdata.to_text().lower()
            for sig, (name, category) in txt_signatures.items():
                if sig.lower() in txt:
                    found.append({
                        "name": name,
                        "category": category,
                        "evidence": f"DNS TXT record contains '{sig}'",
                        "estimated_cost": "$0",
                    })
    except Exception:
        pass

    return found


# ── Classification & Scoring ──────────────────────────────────────────────────

def deduplicate_tools(detected: list) -> list:
    """Remove duplicate detections, keep first evidence."""
    seen = set()
    unique = []
    for tool in detected:
        if tool["name"] not in seen:
            seen.add(tool["name"])
            unique.append(tool)
    return unique


def classify_tools(detected: list) -> dict:
    """Group detected tools by category."""
    categories = {}
    for tool in detected:
        cat = tool["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(tool["name"])
    return categories


def find_redundancies(categories: dict) -> list:
    """Flag categories with 2+ tools (potential redundancy)."""
    redundancies = []
    # Only flag categories where duplication is a problem
    scoreable = {"Analytics", "Marketing Automation", "Chat", "A/B Testing", "CMS", "Tag Management"}
    for cat, tools in categories.items():
        if cat in scoreable and len(tools) >= 2:
            redundancies.append({
                "category": cat,
                "tools": tools,
                "note": f"{len(tools)} tools in {cat} — likely one is legacy or underused",
            })
    return redundancies


def score_stack(categories: dict, redundancies: list, detected: list) -> dict:
    """Score the stack across 4 dimensions (0-25 each)."""

    # Dimension 1: Stack Coverage — are essential categories present?
    coverage_signals = []
    coverage_score = 0
    for cat in ESSENTIAL_CATEGORIES:
        if cat in categories:
            coverage_score += 5
            coverage_signals.append(f"{cat}: present ({', '.join(categories[cat])})")
        else:
            coverage_signals.append(f"{cat}: MISSING")
    coverage_score = min(coverage_score, 25)

    # Dimension 2: Redundancy — fewer duplicates = better
    redundancy_score = 25
    redundancy_signals = []
    if not redundancies:
        redundancy_signals.append("No redundancies detected — clean stack")
    for r in redundancies:
        redundancy_score -= 5
        redundancy_signals.append(f"Redundancy in {r['category']}: {', '.join(r['tools'])}")
    redundancy_score = max(redundancy_score, 0)

    # Dimension 3: Data Infrastructure — tag manager, consent, structured events
    infra_score = 0
    infra_signals = []

    has_tag_manager = "Tag Management" in categories
    has_consent = "Privacy" in categories
    has_analytics = "Analytics" in categories

    if has_tag_manager:
        infra_score += 9
        infra_signals.append(f"Tag manager: {', '.join(categories['Tag Management'])}")
    else:
        infra_signals.append("Tag manager: MISSING — scripts loaded directly (fragile)")

    if has_consent:
        infra_score += 8
        infra_signals.append(f"Consent management: {', '.join(categories['Privacy'])}")
    else:
        infra_signals.append("Consent management: MISSING — compliance risk")

    if has_analytics:
        infra_score += 8
        infra_signals.append(f"Analytics: {', '.join(categories['Analytics'])}")
    else:
        infra_signals.append("Analytics: MISSING")

    infra_score = min(infra_score, 25)

    # Dimension 4: Cost Efficiency — tools per category ratio
    total_tools = len(detected)
    total_categories = len(categories)
    if total_categories > 0:
        ratio = total_tools / total_categories
        if ratio <= 1.2:
            efficiency_score = 25
        elif ratio <= 1.5:
            efficiency_score = 20
        elif ratio <= 2.0:
            efficiency_score = 15
        elif ratio <= 2.5:
            efficiency_score = 10
        else:
            efficiency_score = 5
    else:
        efficiency_score = 0

    efficiency_signals = [
        f"{total_tools} tools across {total_categories} categories (ratio: {ratio:.1f})" if total_categories > 0 else "No tools detected",
    ]
    if ratio > 1.5 and total_categories > 0:
        efficiency_signals.append("High tool-to-category ratio suggests overlap or bloat")

    return {
        "stack_coverage": {"score": coverage_score, "max": 25, "signals": coverage_signals},
        "redundancy": {"score": redundancy_score, "max": 25, "signals": redundancy_signals},
        "data_infrastructure": {"score": infra_score, "max": 25, "signals": infra_signals},
        "cost_efficiency": {"score": efficiency_score, "max": 25, "signals": efficiency_signals},
    }


# ── Main Scanner ──────────────────────────────────────────────────────────────

def run_scan(url: str) -> dict:
    """Scan a website for marketing tools. Returns full result dict."""
    domain = urlparse(_normalise_url(url)).netloc
    print(f"\n{'='*60}")
    print(f"MarTech Stack Audit: {domain}")
    print(f"{'='*60}")

    # Step 1: Fetch pages
    print("\n[1/4] Fetching pages...")
    pages = fetch_pages(url)

    # Step 2: Fetch JS-rendered homepage
    print("\n[2/4] Rendering JS (Playwright)...")
    js_html = fetch_js_rendered(url)

    # Step 3: Detect tools
    print("\n[3/4] Detecting tools...")
    detected = []

    # From static HTML
    for page_url, data in pages.items():
        detected.extend(detect_from_html(data["html"]))

    # From JS-rendered HTML
    if js_html:
        detected.extend(detect_from_html(js_html))

    # From headers
    detected.extend(detect_from_headers(pages))

    # From DNS
    detected.extend(detect_from_dns(domain))

    # Deduplicate
    detected = deduplicate_tools(detected)

    # Step 4: Classify and score
    print("\n[4/4] Scoring...")
    categories = classify_tools(detected)
    redundancies = find_redundancies(categories)
    scores = score_stack(categories, redundancies, detected)
    total_score = sum(d["score"] for d in scores.values())

    result = {
        "url": domain,
        "date_scanned": str(date.today()),
        "pages_checked": list(pages.keys()),
        "tools_detected": detected,
        "tool_count": len(detected),
        "categories": categories,
        "redundancies": redundancies,
        "scores": scores,
        "total_score": total_score,
    }

    # Print summary
    print(f"\n{'='*60}")
    print(f"RESULTS: {domain}")
    print(f"{'='*60}")
    print(f"Tools detected: {len(detected)}")
    print(f"Categories:     {len(categories)}")
    print(f"Redundancies:   {len(redundancies)}")
    print(f"Total Score:    {total_score}/100")
    print()
    for dim_name, dim in scores.items():
        print(f"  {dim_name.replace('_', ' ').title():.<30} {dim['score']}/{dim['max']}")
    print()
    print("Tools found:")
    for tool in detected:
        print(f"  [{tool['category']:<22}] {tool['name']}")
    if redundancies:
        print()
        print("Redundancy alerts:")
        for r in redundancies:
            print(f"  {r['category']}: {', '.join(r['tools'])} — {r['note']}")

    return result


def generate_markdown(result: dict) -> str:
    """Generate a markdown report from scan results."""
    lines = []
    lines.append(f"# MarTech Stack Audit: {result['url']}")
    lines.append(f"")
    lines.append(f"**URL:** {result['url']} | **Date:** {result['date_scanned']} | **Score:** {result['total_score']}/100")
    lines.append(f"")
    lines.append(f"---")
    lines.append(f"")

    # Overview
    lines.append(f"## Overview")
    lines.append(f"")
    lines.append(f"- **Tools detected:** {result['tool_count']}")
    lines.append(f"- **Categories:** {len(result['categories'])}")
    lines.append(f"- **Redundancies:** {len(result['redundancies'])}")
    lines.append(f"- **Pages scanned:** {len(result['pages_checked'])}")
    lines.append(f"")

    # Score Breakdown
    lines.append(f"## Score Breakdown")
    lines.append(f"")
    lines.append(f"| Dimension | Score |")
    lines.append(f"|-----------|-------|")
    for dim_name, dim in result["scores"].items():
        label = dim_name.replace("_", " ").title()
        lines.append(f"| {label} | {dim['score']}/{dim['max']} |")
    lines.append(f"| **Total** | **{result['total_score']}/100** |")
    lines.append(f"")

    # Signals per dimension
    for dim_name, dim in result["scores"].items():
        label = dim_name.replace("_", " ").title()
        lines.append(f"### {label}")
        lines.append(f"")
        for signal in dim["signals"]:
            lines.append(f"- {signal}")
        lines.append(f"")

    # Tools Detected
    lines.append(f"## Tools Detected ({result['tool_count']})")
    lines.append(f"")
    lines.append(f"| Tool | Category | Evidence | Est. Cost |")
    lines.append(f"|------|----------|----------|-----------|")
    for tool in result["tools_detected"]:
        lines.append(f"| {tool['name']} | {tool['category']} | {tool['evidence']} | {tool['estimated_cost']} |")
    lines.append(f"")

    # Redundancies
    if result["redundancies"]:
        lines.append(f"## Redundancy Alerts")
        lines.append(f"")
        for r in result["redundancies"]:
            lines.append(f"- **{r['category']}:** {', '.join(r['tools'])} — {r['note']}")
        lines.append(f"")

    # Stack by Category
    lines.append(f"## Stack by Category")
    lines.append(f"")
    for cat, tools in sorted(result["categories"].items()):
        lines.append(f"- **{cat}:** {', '.join(tools)}")
    lines.append(f"")

    lines.append(f"---")
    lines.append(f"")
    lines.append(f"*Generated by MarTech Stack Auditor — GTM Signal Studio (gtmsignalstudio.com)*")

    return "\n".join(lines)


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="MarTech Stack Auditor — GTM Signal Studio"
    )
    parser.add_argument("url", help="Website URL to scan (e.g. hubspot.com)")
    parser.add_argument("--output", "-o", help="Save JSON result to file")
    parser.add_argument("--markdown", "-m", help="Save markdown report to file")
    args = parser.parse_args()

    result = run_scan(args.url)

    # Save JSON
    if args.output:
        with open(args.output, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\nJSON saved: {args.output}")
    else:
        print(f"\nJSON output (use -o to save to file):")
        print(json.dumps(result, indent=2))

    # Save markdown
    if args.markdown:
        md = generate_markdown(result)
        with open(args.markdown, "w") as f:
            f.write(md)
        print(f"Markdown saved: {args.markdown}")


if __name__ == "__main__":
    main()
