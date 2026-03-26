---
name: fo-pipeline-pulse
description: >
  Check the sales pipeline health and surface urgent actions. Scans the
  Airtable Campaign-Tracker table for leads going cold, overdue follow-ups,
  stale prospects, and pipeline gaps. Triggers on: "pipeline check",
  "pipeline pulse", "check my leads", "how's the pipeline", or /fo-pipeline-pulse.
---

# Pipeline Pulse

## Goal

Give a real-time health check of the sales pipeline. Surface what needs attention right now to prevent leads from going cold and keep deals moving forward.

## Required Context

Load these files before executing:

1. `founder/playbooks/pipeline-plan.md` — Pipeline stages, health rules, and targets
2. `founder/goals/active-sprint.md` — Sprint targets for pipeline metrics

## Instructions

### Step 1: Pull Pipeline Data

Use the Airtable MCP to list all records from the `Campaign-Tracker` table (tblgndBnHjy8dz6FU).

If Airtable MCP fails or table doesn't exist:
- Note "Campaign-Tracker table not set up"
- Output a template the founder can use to start tracking manually
- Stop execution

### Step 2: Pipeline Summary

Count records by pipeline stage:

| Stage | Count | Health |
|-------|-------|--------|
| found | [X] | Prospect identified — need to email |
| emailed | [X] | Outreach sent — monitor for replies |
| replied | [X] | ENGAGED — respond within 4 hours |
| audit-paid | [X] | Payment received — deliver within 48 hours |
| delivered | [X] | Audit delivered — follow up for next steps |
| won | [X] | Closed — deliver and overdeliver |
| lost | [X] | Closed — log reason |

Also count:
- Active deals (replied + audit-paid + delivered)
- Total pipeline size (excluding won/lost)

### Step 3: Urgency Scan

Check each record against the pipeline health rules from `founder/playbooks/pipeline-plan.md`:

**CRITICAL (act today):**
- Stage = `replied` AND no response sent within 4 hours → "Reply to [Company] NOW — they responded and you haven't"
- Stage = `audit-paid` AND not delivered within 48 hours → "Deliver audit to [Company] — they paid and are waiting"
- Any lead where a reply was received but stage hasn't been updated → "Update [Company] — reply received, classify and act"

**WARNING (act within 48h):**
- Stage = `emailed` AND 5+ business days with no reply → "Park [Company] — no reply after 5 days"
- Stage = `delivered` AND 5+ days with no follow-up → "Follow up with [Company] on audit delivery"

**ATTENTION (this week):**
- 0 records at `found` or `emailed` stage → "Pipeline empty — find prospects today via Google Maps"
- Fewer than 5 emails sent today → "Send outreach emails — daily target is 5"
- 0 audits paid this sprint → "No revenue yet — focus on converting replies to paid audits"

### Step 4: Recommended Actions

Based on the urgency scan, output 1-3 specific actions ranked by urgency:

```
===================================
PIPELINE PULSE — [DATE]
===================================

SUMMARY
- Total pipeline: [X] active records
- found: [X] | emailed: [X] | replied: [X]
- audit-paid: [X] | delivered: [X]
- won: [X] | lost: [X]
- Pipeline health: [HEALTHY / NEEDS ATTENTION / CRITICAL]

CRITICAL (act today)
- [action with company name and specific next step]

WARNING (act within 48h)
- [action with company name]

ATTENTION (this week)
- [action or gap to fill]

===================================
RECOMMENDED ACTIONS
===================================

1. [SPECIFIC ACTION] — [company] — [why urgent]
   Command: [command or "manual"]

2. [SPECIFIC ACTION] — [company]
   Command: [command]

3. [SPECIFIC ACTION] — [company or general]
   Command: [command]

===================================
SPRINT PIPELINE TARGETS (2026-03-25 to 2026-06-25)
===================================
- Outreach emails sent: [X]/300
- Replies received: [X]/5+
- Audits paid: [X]/1 (first £297)
- Enterprise LinkedIn engagers: [X]/50
- Consecutive weeks posting 3/week: [X]/12
```

### Step 5: Pipeline Velocity Check

Calculate and report:
- Average days at each stage (if enough data)
- Fastest deal progression (if any)
- Bottleneck stage (where leads sit longest)

If not enough data yet (< 3 records), skip this and note "Not enough data for velocity metrics yet."

## Rules

1. Always pull fresh data from Airtable — never use cached/assumed data
2. Be specific — use company names, contact names, and exact dates
3. Don't suggest actions for `won` or `lost` deals
4. If pipeline is completely empty, make the #1 action about finding prospects
5. Flag any lead that's been at the same stage for longer than the health rules allow
6. Never fabricate leads or pipeline data
7. Keep output concise — this is a pulse check, not a full report
