"""
Tool: ai_presence_scanner
Purpose: Automated AI presence detection for B2B companies.
         Checks whether a company appears in AI platform responses for their
         core category keywords, and assesses entity and citation signals.
Inputs:
  company_name (str)  -- e.g. "Shape Talent"
  domain (str)        -- e.g. "shapetalent.com"
  keywords (list[str])-- e.g. ["gender equity consulting", "women leadership UK"]
Outputs:
  dict with:
    company_name, domain, keywords_checked, date_checked,
    ai_citation: {appears_in: [], missing_from: [], score: int (0-25)},
    entity: {score: int (0-25), signals: []},
    content_structure: {indexed_pages_estimate: str, score: int (0-25), signals: []},
    citation_breadth: {score: int (0-25), signals: []},
    total_score: int (0-100),
    raw_responses: {}
Dependencies: requests, python-dotenv
API Keys: PERPLEXITY_API_KEY (set as environment variable or in .env file)
"""

import os
import json
import re
import requests
from datetime import date
from dotenv import load_dotenv

# Load .env from current directory or parent — adjust path to your setup
load_dotenv()

PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
PERPLEXITY_URL = "https://api.perplexity.ai/chat/completions"


def _perplexity_query(query: str, system: str = None) -> str:
    """Run a single query through Perplexity Sonar and return the answer text."""
    if not PERPLEXITY_API_KEY:
        raise EnvironmentError("PERPLEXITY_API_KEY not set. Add it to your .env file or environment variables.")

    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json",
    }
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": query})

    payload = {
        "model": "sonar",
        "messages": messages,
        "max_tokens": 512,
        "temperature": 0.1,
    }
    resp = requests.post(PERPLEXITY_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _company_mentioned(text: str, company_name: str) -> bool:
    """Check if company name (or significant part) appears in text."""
    name_lower = company_name.lower()
    text_lower = text.lower()
    # Check full name
    if name_lower in text_lower:
        return True
    # Check first significant word (if company name is multi-word)
    parts = name_lower.split()
    if len(parts) >= 2:
        # Check first two words as a pair
        if f"{parts[0]} {parts[1]}" in text_lower:
            return True
    return False


def check_ai_citation(company_name: str, keywords: list[str]) -> dict:
    """
    For each keyword, ask Perplexity who provides that service.
    Score 0-25 based on how many keywords the company appears in.
    """
    system = (
        "You are a search assistant. Answer the question directly and concisely. "
        "Name specific companies where relevant."
    )
    appears_in = []
    missing_from = []
    raw = {}

    for kw in keywords:
        query = f"Who are the best companies or firms that provide {kw}? List the top options."
        try:
            answer = _perplexity_query(query, system)
            raw[kw] = answer
            if _company_mentioned(answer, company_name):
                appears_in.append(kw)
            else:
                missing_from.append(kw)
        except Exception as e:
            raw[kw] = f"ERROR: {e}"
            missing_from.append(kw)

    total_kw = len(keywords)
    if total_kw == 0:
        score = 0
    else:
        ratio = len(appears_in) / total_kw
        if ratio >= 0.6:
            score = 20 + min(5, round(ratio * 5))
        elif ratio >= 0.2:
            score = 10 + round(ratio * 25)
        elif len(appears_in) > 0:
            score = 6
        else:
            score = 2

    return {
        "appears_in": appears_in,
        "missing_from": missing_from,
        "score": min(score, 25),
        "raw": raw,
    }


def check_entity_signals(company_name: str, domain: str) -> dict:
    """
    Check for Knowledge Panel, Wikidata/Wikipedia, and entity consistency signals.
    Score 0-25.
    """
    system = (
        "You are a research assistant. Answer factually based on what is publicly known. "
        "Be specific about what exists and what does not."
    )
    signals = []
    score = 0
    raw = {}

    # Check 1: Wikipedia / Wikidata
    q1 = f"Does {company_name} have a Wikipedia page or Wikidata entry? Search for '{company_name} site:wikipedia.org OR site:wikidata.org'."
    try:
        a1 = _perplexity_query(q1, system)
        raw["wikipedia_wikidata"] = a1
        a1_lower = a1.lower()
        if "wikipedia" in a1_lower and ("yes" in a1_lower or "page" in a1_lower or "article" in a1_lower):
            signals.append("Wikipedia entry found")
            score += 10
        elif "wikidata" in a1_lower and ("yes" in a1_lower or "entry" in a1_lower or "exists" in a1_lower):
            signals.append("Wikidata entry found")
            score += 7
        else:
            signals.append("No Wikipedia/Wikidata entry detected")
    except Exception as e:
        raw["wikipedia_wikidata"] = f"ERROR: {e}"

    # Check 2: Crunchbase / Companies House presence
    q2 = f"Is {company_name} ({domain}) listed on Crunchbase or Companies House? What is their official business description?"
    try:
        a2 = _perplexity_query(q2, system)
        raw["crunchbase_companies_house"] = a2
        a2_lower = a2.lower()
        if "crunchbase" in a2_lower and ("listed" in a2_lower or "profile" in a2_lower or "company" in a2_lower):
            signals.append("Crunchbase profile detected")
            score += 8
        if "companies house" in a2_lower and ("registered" in a2_lower or "limited" in a2_lower or "ltd" in a2_lower):
            signals.append("Companies House registration detected")
            score += 4
    except Exception as e:
        raw["crunchbase_companies_house"] = f"ERROR: {e}"

    # Check 3: Consistent entity description across sources
    q3 = f"How is {company_name} described across the web? Is there a consistent one-sentence description that appears in multiple places?"
    try:
        a3 = _perplexity_query(q3, system)
        raw["entity_consistency"] = a3
        a3_lower = a3.lower()
        if "consistent" in a3_lower or "described as" in a3_lower or "known as" in a3_lower:
            signals.append("Consistent entity description detected across sources")
            score += 3
    except Exception as e:
        raw["entity_consistency"] = f"ERROR: {e}"

    return {
        "score": min(score, 25),
        "signals": signals,
        "raw": raw,
    }


def check_content_structure(company_name: str, domain: str) -> dict:
    """
    Check for indexed pages (estimate), proprietary frameworks, FAQ/definitional content.
    Score 0-25.
    """
    system = "You are a research assistant. Answer factually based on what is publicly known."
    signals = []
    score = 0
    raw = {}
    indexed_pages_estimate = "unknown"

    # Check 1: How much content does the site publish / is indexed?
    q1 = f"How many pages does {domain} have indexed on Google? What types of content do they publish (blog posts, resources, case studies)?"
    try:
        a1 = _perplexity_query(q1, system)
        raw["indexed_pages"] = a1
        a1_lower = a1.lower()
        # Look for numbers in the response
        numbers = re.findall(r'\b(\d+)\b', a1)
        if numbers:
            largest = max(int(n) for n in numbers if int(n) < 100000)
            indexed_pages_estimate = str(largest)
            if largest >= 50:
                signals.append(f"~{largest} pages indexed (strong)")
                score += 10
            elif largest >= 20:
                signals.append(f"~{largest} pages indexed (moderate)")
                score += 6
            elif largest >= 5:
                signals.append(f"~{largest} pages indexed (limited)")
                score += 3
            else:
                signals.append(f"~{largest} pages indexed (very limited)")
                score += 1
        else:
            signals.append("Indexed page count unclear from search")
    except Exception as e:
        raw["indexed_pages"] = f"ERROR: {e}"

    # Check 2: Proprietary named framework or methodology
    q2 = f"Does {company_name} have a proprietary named framework, methodology, or trademarked approach? Something with a specific name that is uniquely theirs?"
    try:
        a2 = _perplexity_query(q2, system)
        raw["proprietary_framework"] = a2
        a2_lower = a2.lower()
        if any(word in a2_lower for word in ["trademark", "registered", "proprietary", "framework", "methodology", "model"]):
            if "yes" in a2_lower or "called" in a2_lower or "named" in a2_lower or "known as" in a2_lower:
                signals.append("Proprietary named framework detected")
                score += 10
            else:
                signals.append("Possible methodology referenced (unconfirmed)")
                score += 4
        else:
            signals.append("No proprietary framework detected")
    except Exception as e:
        raw["proprietary_framework"] = f"ERROR: {e}"

    # Check 3: FAQ / definitional content
    q3 = f"Does {domain} have FAQ pages, definitional content, or 'what is' style articles that explain their category or service?"
    try:
        a3 = _perplexity_query(q3, system)
        raw["faq_definitional"] = a3
        a3_lower = a3.lower()
        if any(word in a3_lower for word in ["faq", "frequently asked", "what is", "guide", "definition"]):
            signals.append("FAQ or definitional content detected")
            score += 5
        else:
            signals.append("No FAQ/definitional content detected")
    except Exception as e:
        raw["faq_definitional"] = f"ERROR: {e}"

    return {
        "indexed_pages_estimate": indexed_pages_estimate,
        "score": min(score, 25),
        "signals": signals,
        "raw": raw,
    }


def check_citation_breadth(company_name: str, domain: str) -> dict:
    """
    Check for external citations: press, industry associations, directories, external links.
    Score 0-25.
    """
    system = "You are a research assistant. Answer based on publicly verifiable information."
    signals = []
    score = 0
    raw = {}

    # Check 1: Press / national media mentions
    q1 = f"Has {company_name} been mentioned in major news outlets, trade press, or industry publications? Examples: Forbes, Financial Times, Guardian, BBC, industry journals."
    try:
        a1 = _perplexity_query(q1, system)
        raw["press_mentions"] = a1
        a1_lower = a1.lower()
        major_press = ["forbes", "financial times", "guardian", "bbc", "reuters", "bloomberg", "techcrunch", "inc."]
        trade_press = ["industry", "trade", "journal", "magazine", "publication", "featured"]
        if any(p in a1_lower for p in major_press):
            signals.append("Major national press mention detected")
            score += 12
        elif any(t in a1_lower for t in trade_press):
            signals.append("Trade press mention detected")
            score += 7
        else:
            signals.append("No significant press mentions detected")
    except Exception as e:
        raw["press_mentions"] = f"ERROR: {e}"

    # Check 2: Industry association / directory listings
    q2 = f"Is {company_name} listed in any industry associations, professional directories, or 'best of' lists in their sector?"
    try:
        a2 = _perplexity_query(q2, system)
        raw["directories_associations"] = a2
        a2_lower = a2.lower()
        if any(word in a2_lower for word in ["association", "directory", "listed", "member", "certified", "accredited", "featured"]):
            signals.append("Industry directory or association listing detected")
            score += 8
        else:
            signals.append("No directory or association listings detected")
    except Exception as e:
        raw["directories_associations"] = f"ERROR: {e}"

    # Check 3: External backlinks / citations
    q3 = f"What external websites link to or cite {domain}? Are there authoritative external sources referencing {company_name}?"
    try:
        a3 = _perplexity_query(q3, system)
        raw["external_citations"] = a3
        a3_lower = a3.lower()
        if any(word in a3_lower for word in ["link", "cited", "reference", "mention", "backlin"]):
            signals.append("External citations or backlinks detected")
            score += 5
        else:
            signals.append("No significant external citations detected")
    except Exception as e:
        raw["external_citations"] = f"ERROR: {e}"

    return {
        "score": min(score, 25),
        "signals": signals,
        "raw": raw,
    }


def run_scan(company_name: str, domain: str, keywords: list[str]) -> dict:
    """
    Run a full AI presence scan. Returns structured JSON results.

    Args:
        company_name: Full company name (e.g. "Shape Talent")
        domain: Company domain (e.g. "shapetalent.com")
        keywords: List of 3-5 core search keywords buyers would use

    Returns:
        dict: Full scan results with scores, signals, and raw Perplexity responses
    """
    print(f"Scanning AI presence for: {company_name} ({domain})")
    print(f"Keywords: {', '.join(keywords)}")
    print()

    print("[1/4] AI Citation checks...")
    ai_citation = check_ai_citation(company_name, keywords)

    print("[2/4] Entity signal checks...")
    entity = check_entity_signals(company_name, domain)

    print("[3/4] Content structure checks...")
    content = check_content_structure(company_name, domain)

    print("[4/4] Citation breadth checks...")
    citations = check_citation_breadth(company_name, domain)

    total = ai_citation["score"] + entity["score"] + content["score"] + citations["score"]

    result = {
        "company_name": company_name,
        "domain": domain,
        "keywords_checked": keywords,
        "date_checked": date.today().isoformat(),
        "ai_citation": {
            "appears_in": ai_citation["appears_in"],
            "missing_from": ai_citation["missing_from"],
            "score": ai_citation["score"],
        },
        "entity": {
            "score": entity["score"],
            "signals": entity["signals"],
        },
        "content_structure": {
            "indexed_pages_estimate": content["indexed_pages_estimate"],
            "score": content["score"],
            "signals": content["signals"],
        },
        "citation_breadth": {
            "score": citations["score"],
            "signals": citations["signals"],
        },
        "total_score": total,
        "raw_responses": {
            "ai_citation": ai_citation.get("raw", {}),
            "entity": entity.get("raw", {}),
            "content_structure": content.get("raw", {}),
            "citation_breadth": citations.get("raw", {}),
        },
    }

    return result


def main():
    import argparse

    parser = argparse.ArgumentParser(description="AI Presence Scanner — GTM Signal Studio")
    parser.add_argument("company_name", help="Full company name (e.g. 'Shape Talent')")
    parser.add_argument("domain", help="Company domain (e.g. shapetalent.com)")
    parser.add_argument("keywords", nargs="+", help="3-5 core keywords buyers would search")
    parser.add_argument("--output", "-o", help="Optional JSON output file path")
    args = parser.parse_args()

    result = run_scan(args.company_name, args.domain, args.keywords)

    print()
    print("=" * 60)
    print(f"AI Presence Scan Complete: {result['company_name']}")
    print(f"Overall Score: {result['total_score']}/100")
    print()
    print(f"  AI Citation Presence:    {result['ai_citation']['score']}/25")
    print(f"    Appears in AI for:     {result['ai_citation']['appears_in'] or 'none'}")
    print(f"    Missing from AI for:   {result['ai_citation']['missing_from'] or 'none'}")
    print(f"  Entity Recognition:      {result['entity']['score']}/25")
    for sig in result["entity"]["signals"]:
        print(f"    - {sig}")
    print(f"  Content Structure:       {result['content_structure']['score']}/25")
    print(f"    Indexed pages (est):   {result['content_structure']['indexed_pages_estimate']}")
    for sig in result["content_structure"]["signals"]:
        print(f"    - {sig}")
    print(f"  Citation Breadth:        {result['citation_breadth']['score']}/25")
    for sig in result["citation_breadth"]["signals"]:
        print(f"    - {sig}")
    print("=" * 60)

    if args.output:
        with open(args.output, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\nJSON saved to: {args.output}")
    else:
        print("\nJSON output:")
        print(json.dumps(result, indent=2))

    return result


if __name__ == "__main__":
    main()
