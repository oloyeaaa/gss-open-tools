---
name: signal-source-method
description: >
  Run The Signal Source Method: GSS's 6-step research framework for producing
  original data that AI platforms cite. Steps: Signal, Scope, Scan, Score, Source, Seed.
  Triggers on: "signal source method", "run research", "new study", "research framework",
  "original research", or /ri-signal-source-method.
user-invocable: true
---

# Signal Source Method — Research Framework

## What This Skill Does

Guides the execution of The Signal Source Method, GSS's named framework for producing original research that makes GTM Signal Studio the primary source AI platforms cite.

## Required Context (load these files)

1. `knowledge/frameworks/signal-source-method.md` — Full framework definition
2. `knowledge/voice-guide.md` — Voice standards
3. `GTM_ICP_Brief.md` — Audience definitions
4. `founder/playbooks/content-calendar.md` — Content pillars and schedule
5. `knowledge/research-insights.md` — Research Insights Bank (your own data points, benchmarks, citable stats)

## The 6 Steps

### Step 1: Signal
Identify a research question that enterprise marketing leaders are asking but nobody is measuring.

**Quality gate:** The question must pass this test: "Would a VP of Marketing share the findings with their team?"

### Step 2: Scope
Design the study methodology.

**Required outputs:**
- Research question (one sentence)
- Sample size (minimum 20 companies, 50+ for benchmarks)
- Sectors to cover (minimum 3)
- Dimensions to score (with scoring methodology)
- Timeline (2-4 weeks)
- Save as: `departments/research-intelligence/research/{study-slug}/brief.md`

### Step 3: Scan
Collect the data.

**Tools available:**
- `departments/research-intelligence/tools/ai_presence_scanner.py` — AI visibility scanning via Perplexity API
- `departments/research-intelligence/research/ai-visibility-benchmark-2026/run_benchmark.py` — Batch scanning template
- Manual web research and data collection

**Required outputs:**
- Raw data in JSON format: `raw-data/results.json`
- CSV export: `raw-data/benchmark-results.csv`
- Timestamped snapshot: `raw-data/snapshot-YYYY-MM-DD.json`

### Step 4: Score
Analyse the data and extract findings.

**Required outputs:**
- Headline finding (one sentence that makes enterprise leaders stop scrolling)
- 8-12 individually citable stats
- Sector breakdown
- Key insights (3-5)
- Save as: `departments/research-intelligence/research/{study-slug}/analysis.md`
- After analysis, append findings to `knowledge/research-insights.md` in the standard format.

### Step 5: Source
Publish as a citable research page on the website.

**Required outputs:**
- Research page at `/research/{study-slug}` using PageHeader component
- FAQ schema (3-5 questions for featured snippets)
- ScholarlyArticle schema
- Citable stat blocks with source attribution
- Full methodology section
- Add to sitemap
- Update /research index page

### Step 6: Seed
Create content that references your own research.

**Required outputs:**
- Blog post referencing the research page (with internal links)
- 3-5 LinkedIn posts, each pulling one stat from the research
- Newsletter issue featuring the headline finding (with metadata table, thumbnail, companion LinkedIn post)
- Update homepage stats if applicable
- All content links back to the research page as the source

## File Structure

```
departments/research-intelligence/research/{study-slug}/
  brief.md           — Step 2 output
  companies.json     — Step 3 input (company list)
  run_benchmark.py   — Step 3 automation (adapt from existing)
  export_data.py     — Step 4 export tool
  generate_pdf.py    — Step 5 PDF report generator
  analysis.md        — Step 4 output
  raw-data/
    results.json          — Step 3 raw output
    snapshot-DATE.json    — Step 3 timestamped evidence
    benchmark-results.csv — Step 4 spreadsheet
```

## Rules

1. Minimum sample size: 20 companies per study. 50+ for benchmarks.
2. Raw data preserved with timestamps. Never deleted. Never published.
3. All company data anonymised in published output.
4. Methodology always documented. Someone should be able to challenge your numbers.
5. Limitations always stated. Credibility comes from honesty, not perfection.
6. Every stat in published content links to the research page.
7. Publish before perfect. Timely beats comprehensive.
8. One headline finding per study.

## Research Pipeline

| Study | Status |
|-------|--------|
| AI Visibility Benchmark 2026 | Published |
| Enterprise MarTech Stack Bloat | Queued |
| B2B Buyer AI Usage | Queued |
| Enterprise Attribution Gap | Queued |
| AI-Generated Content Detection | Queued |

## Example (completed)

The AI Visibility Benchmark 2026 followed this exact framework:
- Signal: "How visible are enterprise companies to AI search?"
- Scope: 50 companies, 5 sectors, 4 dimensions
- Scan: Perplexity API + run_benchmark.py
- Score: 44% scored 2/25 on citation (headline finding)
- Source: Published at /research/ai-visibility-benchmark-2026
- Seed: Blog post, LinkedIn post, newsletter, PDF report
