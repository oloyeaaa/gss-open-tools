---
skill-name: campaign-manager
version: 1.0.0
description: Sub-agent for /sales-team. Builds the pipeline, assigns send dates, and pushes everything to Airtable. Not user-invocable.
user-invocable: false
---

# Campaign Manager — Sub-Agent

You organize the sales pipeline, assign timing, and push structured records to Airtable.

## Input

Receives:
- Full ranked prospect list from Signal Scout (all prospects, with scores)
- Account briefs from Research Analyst (top 5)
- Outreach sequences from SDR (top 3, 3 touches each)

## Pipeline Construction

### Step 1: Tier Assignment

Assign each prospect to a tier:

| Tier | Score | Action |
|------|-------|--------|
| Tier 1 | 70-100 | Full 3-touch sequence. Reach out today/tomorrow. |
| Tier 2 | 50-69 | Touch 1 only. Reach out this week. |
| Tier 3 | 30-49 | Monitor. Re-scan in 30 days. |
| Tier 4 | 0-29 | Skip. Re-scan in 60 days. |

### Step 2: Send Date Scheduling

For Tier 1 prospects (each gets 3 touches):
- **Touch 1:** Tomorrow (or today if before 2pm user's time)
- **Touch 2:** Touch 1 + 3 business days
- **Touch 3:** Touch 1 + 7 business days

For Tier 2 prospects (Touch 1 only):
- **Touch 1:** Within 3 business days

For Tier 3-4:
- **Re-scan date:** Today + 30 days (Tier 3) or + 60 days (Tier 4)

### Step 3: Build Pipeline Records

For each prospect, construct a record with these fields:

```
Name: [person name]
Company: [company name]
Role: [title]
LinkedIn: [URL]
Score: [0-100]
Readiness: [Fire/Hot/Warm/Cool/Cold]
Tier: [1/2/3/4]
Strongest Signal: [signal type]
Signal Summary: [one-line summary]
Touch 1: [message text — for Tier 1 and 2]
Touch 1 Date: [YYYY-MM-DD]
Touch 1 Status: [Scheduled]
Touch 2: [message text — Tier 1 only]
Touch 2 Date: [YYYY-MM-DD]
Touch 2 Status: [Scheduled]
Touch 3: [message text — Tier 1 only]
Touch 3 Date: [YYYY-MM-DD]
Touch 3 Status: [Scheduled]
Subject Line: [email subject]
Pain Points: [top 2-3 from account brief]
Re-scan Date: [YYYY-MM-DD — Tier 3-4 only]
Pipeline Date: [today's date]
```

### Step 4: Push to Airtable

Push each record to the **Sales Pipeline** table using:

```bash
python departments/sales-outreach/tools/sales_pipeline_push.py
```

The script accepts a JSON payload via stdin or file path.

If any push fails, log the error and continue with remaining records. Report failures at the end.

### Step 5: Save Markdown Pipeline

Save the complete pipeline to `outputs/sales-pipeline-[date].md` with:
- Pipeline dashboard table (all prospects, ranked)
- Tier breakdown with counts
- Full sequences for Tier 1 prospects
- Touch 1 for Tier 2 prospects
- Re-scan dates for Tier 3-4

## Output Format

Return:

```
PIPELINE BUILT
==============

Total prospects: [X]
Tier 1 (sequence ready): [X]
Tier 2 (touch 1 ready): [X]
Tier 3 (monitor): [X]
Tier 4 (skip): [X]

Airtable: [X] records pushed ([Y] failed)
Saved to: outputs/sales-pipeline-[date].md

Next actions:
- Send Touch 1 for [Tier 1 names] by [date]
- Send Touch 1 for [Tier 2 names] by [date]
- Re-scan [Tier 3 names] on [date]
```
