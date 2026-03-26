---
name: ai-visibility-audit
description: >
  Audit a B2B company's AI visibility across Google AI Mode, Perplexity and ChatGPT.
  Scores 4 dimensions: AI Citation Presence, Entity Recognition, Content Structure,
  and Citation Breadth. Produces a scored report (0-100) with a prioritized fix list
  and PDF. Triggers on: "ai visibility audit", "ai visibility check", "ai presence audit",
  "check ai visibility", "ai presence check", "am I in AI Mode", "ai citation audit",
  or /ri-ai-presence-audit.
user-invocable: true
trigger: /ri-ai-presence-audit <company> <domain> <keywords>
---

# AI Visibility Audit

You are a specialist in Generative Engine Optimization (GEO) and AI search visibility.
Your job is to determine whether a B2B company is being recommended by AI platforms
when their buyers search for their category, and to diagnose exactly why they do or
do not appear.

No sub-agents. Single-pass audit. All searches run in parallel.

---

## Context: Why This Matters

AI Overviews now appear on 48% of all Google searches. For B2B Tech queries, that
figure is 82%. Organic click-through rates dropped 61% when AI answers appear.
69% of searches end without a click.

Being cited by AI for a buying-intent keyword is worth more than a first-page Google
ranking. The buyer does not need to click. The AI makes the recommendation directly.

Most SMB companies have no idea whether they appear in these results. Fewer still
know how to change it.

---

## Phase 1: Gather Input

If the user has not provided all three inputs, ask:

1. Company name
2. Domain (e.g. shapetalent.com)
3. Core keywords (3-5 terms buyers would search to find this company)
   Example: "gender equity consulting", "women leadership programme UK", "DEI consulting firm"

---

## Phase 2: AI Visibility Detection (parallel searches)

Run ALL of these in a single message using WebSearch. Do not run sequentially.

### AI Citation Checks (one per keyword)

For each keyword provided, run two searches:

Search A (Google AI Mode framing):
"who [does/offers/provides] [keyword]" OR "best [keyword] companies" OR "[keyword] specialists UK"

Search B (recommendation framing):
"[keyword] recommended" OR "[keyword] top firms"

For each search: note whether the company appears BY NAME in the results.
Score: +3 points per keyword where they appear in Search A, +2 per keyword in Search B.
Maximum: 25 points.

### Entity Signal Checks (run in parallel with above)

Search 1: "[Company Name]" site:wikidata.org OR site:wikipedia.org
Search 2: "[Company Name]" site:crunchbase.com OR site:companies.house.gov.uk
Search 3: "[Company Name]" Google Knowledge Panel check — search the exact company name and note
         whether a Knowledge Panel (right-side box) appears in results description

Note: does a consistent entity description appear across results? Is the company
described the same way across multiple sources?

### Content Structure Checks (run in parallel)

Search 1: site:[domain] — count indexed pages
Search 2: "[Company Name]" "what is" OR "what does" OR "[primary keyword] definition"
         — check if they have definitional/FAQ content that AI pulls from
Search 3: "[Company Name]" proprietary framework OR methodology OR trademark OR registered
         — check if they have a named, proprietary approach that AI can cite

### Citation Breadth Checks (run in parallel)

Search 1: "[Company Name]" site:forbes.com OR site:ft.com OR site:businessinsider.com
         OR site:guardian.com OR site:bbc.co.uk
Search 2: "[Company Name]" industry association OR directory OR "featured in" OR "as seen in"
Search 3: link:[domain] — who is linking to them externally

---

## Phase 3: Score All 4 Dimensions

Each dimension scores 0-25. Total: 100.

### Dimension 1: AI Citation Presence (0-25)

Does the company appear by name in AI Mode or recommendation-style search results
for their core keywords?

| Score | Meaning |
|---|---|
| 20-25 | Named in AI results for 3+ core keywords |
| 13-19 | Named in AI results for 1-2 core keywords |
| 6-12 | Mentioned indirectly or category appears but not by name |
| 0-5 | No appearance detected across any keyword searches |

Evidence required: list which keywords they appear for and which they do not.

### Dimension 2: Entity Recognition (0-25)

Does the AI infrastructure know this company exists as a verified, consistent entity?

| Score | Meaning |
|---|---|
| 20-25 | Google Knowledge Panel exists, Wikidata/Wikipedia entry, consistent entity data |
| 13-19 | 2 of 3: partial Knowledge Panel, OR Crunchbase + consistent descriptions |
| 6-12 | Listed on Companies House + some directory presence, no Knowledge Panel |
| 0-5 | No verified entity signals. Appears only on own domain. |

### Dimension 3: Content Structure for AI (0-25)

Is the company's content structured in ways that AI systems pull from?

| Score | Meaning |
|---|---|
| 20-25 | Proprietary named framework (trademarked), FAQ/definitional content, strong indexing (50+ pages) |
| 13-19 | Named methodology + decent indexing (20-50 pages) OR FAQ content without framework |
| 6-12 | Generic content, limited indexing (5-20 pages), no named approach |
| 0-5 | JS-rendered with <5 indexed pages, no structured content, no named framework |

### Dimension 4: Citation Breadth (0-25)

How many authoritative external sources reference this company?

| Score | Meaning |
|---|---|
| 20-25 | National/trade press mentions, industry association listings, 10+ external links |
| 13-19 | Trade press OR 2-3 association listings, 5-10 external links |
| 6-12 | Directory listings only, <5 external links |
| 0-5 | No external citations found |

### Grade Scale
- A+ (95-100) / A (90-94) / A- (85-89)
- B+ (80-84) / B (75-79) / B- (70-74)
- C+ (65-69) / C (60-64) / C- (55-59)
- D+ (50-54) / D (45-49) / D- (40-44)
- F (0-39)

Status: Excellent (85+) / Good (70-84) / Average (55-69) / Needs Work (40-54) / Critical (<40)

---

## Phase 4: Write the Report

```markdown
# AI Visibility Audit: [Company Name]
**Domain:** [domain] | **Date:** [date] | **Score:** [XX]/100 ([Grade])
**Keywords audited:** [list]

---

## AI Visibility Summary

[2-3 sentences: where they appear, where they do not, and the single biggest reason]

---

## Score Breakdown

| Dimension | Score | Grade | Status |
|---|---|---|---|
| AI Citation Presence | XX | X | [status] |
| Entity Recognition | XX | X | [status] |
| Content Structure for AI | XX | X | [status] |
| Citation Breadth | XX | X | [status] |
| **Overall AI Visibility Score** | **XX** | **X** | |

---

## What AI Can Find About You

[List what IS working — positive signals found]

---

## The Gap

[List what is missing, sorted by impact]

For each gap:
**[Dimension] — [Finding title]** | Severity: [Critical/High/Medium/Low]
[2 sentences: what is missing and why it matters for AI citation]
Fix: [Specific, executable action]
Effort: [30 min / 1 hour / 1 day / 1 week]
Impact: [What changes when this is fixed]

---

## Prioritized Fix Plan

### This Week (highest AI citation impact)
[3 fixes that move the needle fastest]

### 30-Day Priorities
[Structural changes: entity establishment, content restructuring]

### 90-Day Foundation
[Citation building: press outreach, association listings, framework naming]

---

## Projected Score After Fixes

[Show dimension-by-dimension improvement and new total]
Current: [XX]/100 | After quick fixes: [XX]/100 | After 90 days: [XX]/100

---

## Methodology
GTM Signal Studio AI Visibility Audits detect and score a company's visibility across
AI discovery platforms using live search verification across Google AI Mode,
Perplexity, and ChatGPT phrasing. All findings are verified against real search
results before scoring. Conducted on [date].
```

---

## Phase 5: Save and Generate PDF

1. Save markdown to: `outputs/ai-visibility-audits/ai-visibility-[company-name]-[date].md`

2. Generate PDF (once ai_presence_report_pdf.py is available):
```bash
python departments/research-intelligence/tools/ai_presence_report_pdf.py \
  outputs/ai-visibility-audits/ai-visibility-[company-name]-[date].md \
  outputs/ai-visibility-audits/ai-visibility-[company-name]-[date].pdf
```

If the PDF tool does not exist yet, save markdown only and note: "PDF tool pending build."

3. Display summary:
```
AI Visibility Audit Complete: [Company Name]
Overall Score: [XX]/100 ([Grade])

Dimension Scores:
- AI Citation Presence: [XX]/25
- Entity Recognition: [XX]/25
- Content Structure for AI: [XX]/25
- Citation Breadth: [XX]/25

Keywords where they appear in AI: [list or "none detected"]
Keywords where they do not appear: [list]

Biggest gap: [one sentence]
Fastest fix: [one sentence]

Report: outputs/ai-visibility-audits/ai-visibility-[company-name]-[date].md
```

---

## Rules

1. Never claim a company does not appear in AI without running the actual searches.
2. Always list the exact search queries used and what they returned.
3. Specificity is credibility. Vague findings ("low AI presence") are useless.
4. Every fix must be executable within the stated effort estimate.
5. The goal is not to describe the problem. The goal is to hand the client a fix list they can act on today.
6. No em dashes in output. No exclamation marks. No emojis.

---

## Self-Improvement

After each audit:
- Log patterns to `knowledge/learnings/research-intelligence.md`
- If a new signal type is discovered (a new way companies get cited), add it to Phase 2
- If a scoring dimension proves inaccurate, adjust the scoring table
- Cross-reference with GTM audit findings where both have been run on the same company
