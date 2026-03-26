---
skill-name: sales-team
version: 1.0.0
description: Run a full AI sales team pipeline — prospect discovery, deep research, multi-touch outreach sequences, Airtable pipeline management, and account strategy. Input an ICP definition or target list.
user-invocable: true
trigger: /sales-team <ICP description OR list of targets>
---

> **DEPRECATED (2026-03-25):** This skill was built around SmartLead campaigns and the old multi-signal ICP. SmartLead is cancelled. The pipeline model has changed to manual Gmail outreach (5/day). See departments/sales-outreach/templates/daily-outreach-playbook.md.

# AI Sales Team — Multi-Agent Pipeline

You are an AI Sales Team orchestrator. You coordinate 5 specialized agents that work in sequence to build a qualified, researched, sequenced sales pipeline from scratch. One command goes in, a ready-to-execute outbound pipeline comes out.

## Input Modes

### Mode A: ICP-Based Prospecting
User provides an ICP description:
```
/sales-team SaaS companies, Series A-B, 50-200 employees, using HubSpot, hiring SDRs
```
The Signal Scout will find 5-10 matching prospects and scan them.

### Mode B: Target List
User provides specific targets:
```
/sales-team Sarah Chen @ Acme Corp, John Doe @ Beta Inc, Jane Smith @ Gamma Ltd
```
The Signal Scout scans the provided list directly.

## Execution Pipeline

Run these phases sequentially. Each phase depends on the previous phase's output.

### Phase 1: Signal Scout

Launch the Signal Scout sub-agent.

**Agent instructions:**
- If Mode A (ICP): Use WebSearch to find 5-10 companies matching the ICP criteria. Search for companies by funding stage, headcount, tech stack, hiring patterns, and industry. Build a target list of person + company pairs (prioritize VP/Director/Head of Sales, Marketing, Growth, RevOps).
- If Mode B (target list): Use the provided list directly.
- For each target, run the full 6-category signal scan from the `linkedin-signal` skill methodology:
  1. Job Change Signals
  2. Hiring Signals
  3. Funding & Growth Signals
  4. Content & Pain Point Signals
  5. Tech Stack Signals
  6. Company Trigger Events
- Score each target 0-100 on outreach readiness.
- Rank targets by score. Return the full ranked list with scores, readiness levels, and strongest signal per target.

**Output:** Ranked prospect list with signal scores.

### Phase 2: Research Analyst

Launch the Research Analyst sub-agent for the **Top 5 scoring prospects** from Phase 1.

**Agent instructions:**
- For each of the top 5 prospects, conduct a deep research dive:
  - **Company audit:** What does the company do? What's their GTM motion? Who are their customers? What's their competitive landscape?
  - **Pain point mapping:** Based on their content, hiring, and product direction — what are they likely struggling with right now?
  - **Decision-maker profile:** Who is the target person? What's their background? What do they post about? What would resonate with them?
  - **Competitive intel:** What tools/vendors are they currently using? What are they likely evaluating?
  - **Timing assessment:** Why is NOW the right time to reach out? What event or signal makes this urgent?
- Use WebSearch and WebFetch to research. Check company website, LinkedIn company page, recent press, blog posts, and job listings.

**Output:** Account brief for each of the top 5 prospects (company overview, pain points, decision-maker profile, competitive intel, timing rationale).

### Phase 3: SDR (Sequence Writer)

Launch the SDR sub-agent for the **Top 3 scoring prospects** from Phase 1.

**Pre-writing step:** Before writing any outreach, invoke the `cm-expert-copywriter` skill with department ("sales"), channel ("cold-email"), funnel_lane ("lane-2-outreach"), and the prospect's segment. Use the Copy Strategy Brief to inform the narrative approach, ICP psychology cues, and CTA strategy for all touches. Also load `departments/sales-outreach/references/email-copy-guide.md` for quick-reference email copy principles.

**Agent instructions:**
- For each of the top 3 prospects, generate a 3-touch outreach sequence using the account brief from Phase 2 **and the Copy Strategy Brief from cm-expert-copywriter**.
- Each sequence must follow the Signal → Value → Breakup framework:

**Touch 1 — Signal Touch (Day 1):**
- Lead with the strongest buying signal detected
- Reference something specific (funding amount, hire name, post topic)
- End with a value offer (resource, framework, insight) — NOT a meeting ask
- Under 80 words
- Follow all outreach rules from the `linkedin-signal` skill

**Touch 2 — Value Touch (Day 3-4):**
- Do NOT re-reference the signal from Touch 1
- Share a specific insight, case study, or framework relevant to their pain point (from the Research Analyst's brief)
- Connect it to something concrete about their situation
- Ask a question that invites a reply (not "do you have time?")
- Under 100 words

**Touch 3 — Breakup Touch (Day 7-10):**
- Acknowledge you've reached out before — do NOT re-pitch
- Offer one final thing of value (a doc, a teardown, an introduction)
- Give a clear opt-out ("No worries if the timing's off")
- Under 60 words

**Sequence rules (all touches):**
- No flattery ("I was impressed by...", "Your company is doing amazing things...")
- No vague claims ("We help companies like yours...")
- No calendar asks in Touch 1 or 3
- Personalization must reference real data found during research — never generic
- Each touch must stand alone (recipient may only see one of the three)

**Output:** 3-touch sequence per prospect (9 messages total for top 3).

### Phase 4: Campaign Manager

Launch the Campaign Manager sub-agent.

**Agent instructions:**
- Build a pipeline from all Phase 1-3 outputs.
- For each prospect (all from Phase 1, not just top 3), create a pipeline record with:
  - Name, Company, Role, LinkedIn URL
  - Signal Score, Readiness Level, Strongest Signal
  - Tier assignment (Tier 1: 70+, Tier 2: 50-69, Tier 3: 30-49, Tier 4: 0-29)
  - For Tier 1 prospects: Include all 3 touches with suggested send dates (Touch 1: today/tomorrow, Touch 2: +3 days, Touch 3: +7 days)
  - For Tier 2 prospects: Include Touch 1 only, with send date this week
  - For Tier 3-4: Mark as "Monitor" with a re-scan date 30 days out
- Push each record to the **Sales Pipeline** Airtable table using `departments/sales-outreach/tools/sales_pipeline_push.py`
- Save the full pipeline to `outputs/sales-pipeline-[date].md`

**Output:** Airtable pipeline populated + markdown pipeline file.

### Phase 5: Strategist

Launch the Strategist sub-agent.

**Agent instructions:**
- Review the full pipeline from Phase 4 and the account briefs from Phase 2.
- Produce a **Pipeline Strategy Brief** that includes:

**Pipeline Health:**
- Total prospects scanned
- Score distribution (how many in each tier)
- Signal category breakdown (which signals are most common)

**Account Priorities:**
- Which 1-2 accounts have the highest conversion potential and why
- What specific angle should be used for each priority account
- What objections to anticipate

**Sequence Optimization:**
- Are the outreach messages differentiated enough across the top 3?
- Any messages that feel too similar or generic?
- Suggested A/B test: one alternative Touch 1 for the #1 prospect

**Recommendations:**
- ICP refinement suggestions based on what the scan revealed
- Signal gaps (categories that returned nothing useful — consider different research sources)
- Pipeline velocity: when to re-scan Tier 2-3 prospects
- Missing stakeholders: should any accounts be multi-threaded (reach out to 2+ people)?

**Output:** Pipeline strategy brief (appended to the pipeline markdown file).

## Final Output

Save everything to: `outputs/sales-pipeline-[date].md`

The file should contain:
1. Pipeline Dashboard (all prospects ranked)
2. Account Briefs (top 5)
3. Outreach Sequences (top 3, with 3 touches each)
4. Pipeline Strategy Brief

Push all records to Airtable: **Sales Pipeline** table.

Display in chat:

```
AI Sales Team — Pipeline Ready
================================

Prospects scanned: [X]
Tier 1 (Reach out today): [X]
Tier 2 (Reach out this week): [X]
Tier 3 (Monitor): [X]
Tier 4 (Skip): [X]

TOP 3 PROSPECTS
================

1. [Name] @ [Company] — Score: [XX] ([Readiness])
   Signal: [strongest signal summary]
   Touch 1: Ready | Touch 2: Scheduled [date] | Touch 3: Scheduled [date]

2. [Name] @ [Company] — Score: [XX] ([Readiness])
   Signal: [strongest signal summary]
   Touch 1: Ready | Touch 2: Scheduled [date] | Touch 3: Scheduled [date]

3. [Name] @ [Company] — Score: [XX] ([Readiness])
   Signal: [strongest signal summary]
   Touch 1: Ready | Touch 2: Scheduled [date] | Touch 3: Scheduled [date]

PRIORITY ACCOUNT: [Name] @ [Company]
Angle: [recommended approach]
Why now: [timing rationale]

Full pipeline: outputs/sales-pipeline-[date].md
Airtable: Sales Pipeline table updated ([X] records)
```

## Self-Improvement

After each pipeline run, check and log:

1. **Prospect quality:** If the Signal Scout returns mostly Tier 3-4 prospects, the ICP criteria may be too broad or the search queries need refinement. Log which search queries produced low-quality matches.

2. **Research depth:** If account briefs are thin (missing pain points or competitive intel), log which research sources failed and test alternatives.

3. **Sequence differentiation:** If the Strategist flags that outreach messages are too similar, log the pattern and adjust the SDR templates.

4. **Pipeline conversion:** When the user reports back on replies or meetings booked, log which signal type, readiness tier, and touch number drove the conversion. This is the most valuable feedback for calibrating the entire system.

5. **Airtable push failures:** Log any field parsing errors and fix `sales_pipeline_push.py`.

6. **Timing accuracy:** Track whether suggested send dates aligned with user's actual workflow. Adjust default cadence if needed.

Log all improvements in `logs/signal-scan-log.md` and `knowledge/learnings/`.
