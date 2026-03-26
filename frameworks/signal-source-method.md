# The Signal Source Method

A 6-step framework for producing original research that makes you the primary source AI platforms cite.

## The Problem It Solves

Most companies create content that quotes other people's research. They link to Gartner, Deloitte, HubSpot. Every piece of content is one link away from the original source. AI platforms cite primary sources. If you are always quoting, you are never cited.

The Signal Source Method flips that. You produce the original data, publish it with full methodology, and every piece of content you create references your own research. AI platforms see you as the primary source. Other people start citing you. The authority compounds.

## The 6 Steps

### 1. Signal

Detect what enterprise leaders are asking but nobody is measuring.

- Monitor LinkedIn conversations, industry forums, and conference topics
- Look for questions that get asked repeatedly but answered with opinions, not data
- Validate: would a VP of Marketing share this research with their team?
- The best research questions sound obvious but have no definitive answer yet

**Output:** A research question with clear audience and business relevance.

**Example:** "How visible are enterprise B2B companies to AI search platforms?" Nobody had the data. Everyone had the question.

### 2. Scope

Design the study with enough rigour to be citable but enough speed to publish before the moment passes.

- Define sample size (minimum 20 companies per study, 50+ for benchmarks)
- Define dimensions and scoring methodology (must be reproducible)
- Choose sectors that your ICP cares about
- Set a timeline (2-4 weeks from question to published)
- Document everything: someone should be able to replicate your methodology

**Output:** A research brief with question, methodology, sample, timeline, and target stats.

### 3. Scan

Collect the data using a combination of automated tools and manual verification.

- Use APIs and automated scanners where possible (Perplexity API, web scraping, public data)
- Manual verification on a subset for quality assurance
- Save all raw data with timestamps (this is your evidence)
- Export to CSV for analysis and Google Sheets for sharing
- Rate limit to avoid API throttling

**Output:** Raw dataset in JSON + CSV with timestamps and methodology metadata.

**Tools (GSS):** ai_presence_scanner.py, batch_ai_scan.py, run_benchmark.py, export_data.py

### 4. Score

Analyse the data, extract stats, and identify the patterns that tell a story.

- Calculate averages, distributions, and sector breakdowns
- Identify the headline finding (what is surprising or counterintuitive?)
- Extract 8-12 individual citable stats
- Look for the "gap" (where expectation does not match reality)
- Write up findings in plain language, not academic jargon

**Output:** Analysis document with headline finding, sector breakdown, citable stats, and key insights.

**The headline test:** Can you say the finding in one sentence that makes an enterprise marketing leader stop scrolling?

### 5. Source

Publish as a citable research page with full methodology and individual stat URLs.

- Research page on the website (/research/{study-slug})
- Each stat is a citable block with source attribution
- Full methodology section (sample, scoring, platforms, limitations)
- FAQ schema for AI featured snippets
- ScholarlyArticle schema for academic citation
- "Cite this research" section with shareable stats

**Output:** Published research page with schema markup, in the sitemap, linked from /research index.

**The source test:** If someone pastes your stat in a LinkedIn post, can they link directly to the methodology?

### 6. Seed

Create content that references your own research page as the source.

- Blog post: "We Audited 50 Enterprise Companies for AI Visibility. Here's What We Found."
- 3-5 LinkedIn posts, each pulling one stat from the research
- Newsletter issue featuring the headline finding
- Update the /research page stats cluster
- Update homepage stats to reference your own data
- All future content on this topic cites your research page, not external sources

**Output:** Blog post + LinkedIn posts + newsletter + updated site stats. All linking back to the research page.

**The seed test:** Does every stat in your content link to gtmsignalstudio.com/research/ instead of gartner.com?

## The Flywheel

```
Signal → Scope → Scan → Score → Source → Seed
                                          ↓
                              LinkedIn posts cite your research
                                          ↓
                              Other people cite your stats
                                          ↓
                              AI platforms index your research page
                                          ↓
                              AI answers cite YOU as the source
                                          ↓
                              Authority compounds → next study is bigger
                                          ↓
                              Back to Signal (new research question)
```

## Rules

1. **Minimum sample size:** 20 companies per study. 50+ for benchmarks.
2. **Raw data preserved:** Every study keeps timestamped JSON + CSV. Never deleted.
3. **All data anonymised in published output.** Company names never published.
4. **Methodology always documented.** Someone should be able to challenge your numbers.
5. **Limitations always stated.** Credibility comes from honesty, not perfection.
6. **Stats must link to source.** Every stat on the website links to the research page or external source.
7. **Publish before perfect.** A timely study with 50 companies beats a perfect study with 500 that never ships.
8. **One headline finding per study.** If you cannot say the finding in one sentence, the study is not focused enough.

## Research Pipeline (GSS)

| Study | Status | Signal Source Method Stage |
|-------|--------|--------------------------|
| AI Visibility Benchmark 2026 | Published | Seed (blog + LinkedIn next) |
| Enterprise MarTech Stack Bloat | Queued | Signal |
| B2B Buyer AI Usage | Queued | Signal |
| Enterprise Attribution Gap | Queued | Signal |
| AI-Generated Content Detection | Queued | Signal |

## File Structure

```
departments/research-intelligence/research/{study-slug}/
  ├── brief.md           — Step 2: Scope
  ├── companies.json     — Step 3: Scan (input)
  ├── run_benchmark.py   — Step 3: Scan (automation)
  ├── export_data.py     — Step 4: Score (export)
  ├── raw-data/
  │   ├── results.json        — Step 3: Scan (output)
  │   ├── snapshot-DATE.json  — Step 3: Evidence
  │   └── benchmark-results.csv — Step 4: Score (spreadsheet)
  ├── analysis.md        — Step 4: Score (findings)
  └── publish.md         — Step 5: Source (website copy)

Website:
  /research                    — Index of all studies
  /research/{study-slug}       — Individual research page (Step 5)
  /blog/{post-slug}            — Blog post (Step 6)
```

## Origin

Created by Oloye Adeosun at GTM Signal Studio, March 2026. First applied to the AI Visibility Benchmark 2026 study (50 enterprise companies, 5 sectors, 4 dimensions).

The framework exists because most B2B companies quote other people's research. The Signal Source Method makes you the research. AI cites primary sources. Become the primary source.
