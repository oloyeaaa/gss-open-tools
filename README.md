# GSS Open Tools

Custom-built agents, Python tools, Chrome extensions, and workflows from [GTM Signal Studio](https://gtmsignalstudio.com).

Built for AI visibility audits, content pipelines, GTM research, and signal-led outreach.

---

## What's Inside

| Folder | What | Count |
|--------|------|-------|
| [agents/](agents/) | Claude Code skill definitions (markdown) | 40 skills |
| [chrome-extensions/](chrome-extensions/) | Browser extensions for prospecting and engagement | 3 |
| [python-tools/](python-tools/) | Standalone Python scripts for scanning, PDFs, and images | 6 |
| [workflows/](workflows/) | End-to-end pipeline scripts | 1 |
| [frameworks/](frameworks/) | Research and strategy frameworks | 1 |

---

## Agents

Claude Code skills that run as slash commands. Each is a markdown file that defines the agent's role, inputs, routine, and quality gates.

**Content (12):** Blog Agent, LinkedIn Agent, Newsletter Agent, YouTube Agent, Copywriter, Expert Copywriter, Infographic Builder, Excalidraw Builder

**Research (7):** AI Visibility Audit, ICP Research, LinkedIn Signal Scanner, Signal Source Method

**Sales (9):** GTM Audit (6 dimensions), Daily Outreach, Signal Stack Blueprint

**Ops (5):** Morning Briefing, Pipeline Pulse, Coordinator, Accountability, Signal Funnel

**Intelligence (4):** Weekly Intel, Pipeline Forecast, Experiment Log, Autoresearch

---

## Chrome Extensions

- **[gmaps-lead-scraper](chrome-extensions/gmaps-lead-scraper/)** — Scrapes business data from Google Maps. Exports CSV with name, address, phone, website, rating.
- **[linkedin-comment-extension](chrome-extensions/linkedin-comment-extension/)** — AI-powered LinkedIn comment generator using Claude API. Reads post context, generates on-brand replies.
- **[reddit-comment-extension](chrome-extensions/reddit-comment-extension/)** — AI-powered Reddit comment generator. Matches subreddit tone and community norms.

---

## Python Tools

- **[ai_presence_scanner.py](python-tools/ai_presence_scanner.py)** — Scans a company's AI visibility across Perplexity. 4-dimension scoring (Citation, Entity, Structure, Breadth). Requires Perplexity API key.
- **[batch_ai_scan.py](python-tools/batch_ai_scan.py)** — Batch version. Processes a list of companies with rate limiting.
- **[ai_presence_report_pdf.py](python-tools/ai_presence_report_pdf.py)** — Converts audit markdown to branded PDF reports using reportlab.
- **[gtm_audit_pdf.py](python-tools/gtm_audit_pdf.py)** — GTM audit markdown to branded PDF with scoring visuals and action plans.
- **[linkedin_post_image.py](python-tools/linkedin_post_image.py)** — Generates stat-based LinkedIn images (1200x628) using Playwright.
- **[branded_infographic.py](python-tools/branded_infographic.py)** — AI image generation via fal.ai with programmatic logo overlay.

---

## Workflows

- **[publish-post.js](workflows/publish-post.js)** — Blog publishing pipeline. Markdown file + image in, Supabase row + storage upload + Airtable push out.

---

## Frameworks

- **[signal-source-method.md](frameworks/signal-source-method.md)** — The Signal Source Method. 6-step research framework: Signal, Scope, Scan, Score, Source, Seed.

---

## Setup

### Python tools
```bash
pip install requests python-dotenv reportlab playwright
playwright install chromium
```

Create a `.env` file with your API keys:
```
PERPLEXITY_API_KEY=your_key_here
```

### Chrome extensions
Load as unpacked extensions in Chrome:
1. Go to `chrome://extensions/`
2. Enable Developer Mode
3. Click "Load unpacked" and select the extension folder

### Workflows
```bash
npm install @supabase/supabase-js
```

---

## About

These tools power [GTM Signal Studio](https://gtmsignalstudio.com) — a research and insights brand focused on AI visibility and enterprise marketing.

Built by [Oloye Adeosun](https://linkedin.com/in/oloyeadeosun).

## License

MIT
