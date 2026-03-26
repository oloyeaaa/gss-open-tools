"""
Batch AI Presence Scanner — scan multiple companies and output summary.
Usage: python batch_ai_scan.py
"""

import json
import os
import sys
import time

# Add parent paths so we can import the scanner
sys.path.insert(0, os.path.dirname(__file__))
from ai_presence_scanner import run_scan


# 10 UK management consulting firms (11-50 employees)
# Selected for Thursday's LinkedIn post data
COMPANIES = [
    {
        "name": "Elixirr",
        "domain": "elixirr.com",
        "keywords": ["management consulting UK", "digital transformation consulting"],
    },
    {
        "name": "Moorhouse Consulting",
        "domain": "moorhouseconsulting.com",
        "keywords": ["management consulting UK", "change management consulting"],
    },
    {
        "name": "Curzon Consulting",
        "domain": "curzonconsulting.com",
        "keywords": ["management consulting UK", "strategy consulting London"],
    },
    {
        "name": "Baringa Partners",
        "domain": "baringa.com",
        "keywords": ["management consulting UK", "energy consulting UK"],
    },
    {
        "name": "Nous Group",
        "domain": "nousgroup.com",
        "keywords": ["management consulting UK", "public sector consulting"],
    },
    {
        "name": "Argon & Co",
        "domain": "argonandco.com",
        "keywords": ["supply chain consulting UK", "operations consulting"],
    },
    {
        "name": "Vendigital",
        "domain": "vendigital.com",
        "keywords": ["cost transformation consulting", "procurement consulting UK"],
    },
    {
        "name": "Oaklin",
        "domain": "oaklin.com",
        "keywords": ["management consulting UK", "technology consulting London"],
    },
    {
        "name": "Altman Solon",
        "domain": "altmansolon.com",
        "keywords": ["telecom consulting", "media consulting UK"],
    },
    {
        "name": "Projective Group",
        "domain": "projectivegroup.com",
        "keywords": ["financial services consulting", "banking consulting UK"],
    },
]


def main():
    results = []
    output_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", "ai-presence-audits")
    os.makedirs(output_dir, exist_ok=True)

    for i, company in enumerate(COMPANIES, 1):
        print(f"\n{'='*60}")
        print(f"[{i}/10] Scanning: {company['name']}")
        print(f"{'='*60}")

        try:
            result = run_scan(company["name"], company["domain"], company["keywords"])
            results.append(result)

            # Save individual result
            filename = f"ai-scan-{company['domain'].replace('.', '-')}-2026-03-22.json"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, "w") as f:
                json.dump(result, f, indent=2)

            print(f"  Score: {result['total_score']}/100")
            print(f"  Saved: {filepath}")

        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({
                "company_name": company["name"],
                "domain": company["domain"],
                "total_score": -1,
                "error": str(e),
            })

        # Small delay between companies to avoid rate limits
        if i < len(COMPANIES):
            time.sleep(2)

    # Print summary table
    print(f"\n\n{'='*70}")
    print("BATCH SCAN SUMMARY — 10 UK Management Consulting Firms")
    print(f"{'='*70}")
    print(f"{'Company':<25} {'Citation':>8} {'Entity':>8} {'Content':>8} {'Breadth':>8} {'TOTAL':>8}")
    print("-" * 70)

    for r in results:
        if r.get("total_score", -1) >= 0:
            print(
                f"{r['company_name']:<25} "
                f"{r['ai_citation']['score']:>5}/25 "
                f"{r['entity']['score']:>5}/25 "
                f"{r['content_structure']['score']:>5}/25 "
                f"{r['citation_breadth']['score']:>5}/25 "
                f"{r['total_score']:>5}/100"
            )
        else:
            print(f"{r['company_name']:<25} {'ERROR':>50}")

    # Stats
    valid = [r for r in results if r.get("total_score", -1) >= 0]
    if valid:
        scores = [r["total_score"] for r in valid]
        above_40 = len([s for s in scores if s >= 40])
        print("-" * 70)
        print(f"Average: {sum(scores)/len(scores):.0f}/100  |  Highest: {max(scores)}/100  |  Lowest: {min(scores)}/100")
        print(f"Scored 40+: {above_40}/{len(valid)}  |  Below 40: {len(valid)-above_40}/{len(valid)}")

    # Save summary
    summary_path = os.path.join(output_dir, "batch-scan-consulting-2026-03-22.json")
    with open(summary_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nFull results saved: {summary_path}")


if __name__ == "__main__":
    main()
