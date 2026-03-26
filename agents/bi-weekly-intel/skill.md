---
name: bi-weekly-intel
description: >
  Weekly intelligence brief that analyses outreach, content, and pipeline data
  from the past 7 days and produces actionable recommendations. Feeds into
  fo-briefing on Monday mornings. Triggers on: "weekly intel", "weekly report",
  "intelligence brief", "what's working", "data review", or /bi-weekly-intel.
---

# Weekly Intelligence Brief

## Goal

Analyse the past 7 days of GSS operational data and produce a single-page intelligence brief with 3 sections: What Worked, What Didn't, What to Change. Every recommendation must trace to a specific data point.

## Required Context

Load before executing:

1. `departments/business-intelligence/references/metrics-definitions.md` -- KPI definitions and benchmarks
2. `knowledge/learnings/sales-outreach.md` -- Recent outreach learnings
3. `knowledge/learnings/content-media.md` -- Recent content learnings
4. `knowledge/patterns/outreach-patterns.md` -- Proven outreach patterns
5. `knowledge/patterns/content-patterns.md` -- Proven content patterns
6. `founder/goals/active-sprint.md` -- Current sprint goal (for context)

## Data Collection

### Step 1: Outreach Data (Gmail MCP)

Use Gmail MCP (gmail_search_messages) to analyse outreach activity from the past 7 days:

- **Emails sent this week** -- Count outreach emails sent via Gmail (search for sent emails to outreach targets)
- **Replies received** -- Count replies from outreach targets
- **Reply rate** -- Replies / emails sent
- **Triage breakdown** -- Of replies received, how many were: audit interest, question, not interested, OOO?
- **Audits requested** -- How many leads expressed interest in the AI Visibility Audit
- **Audits paid** -- How many £297 payments received

### Step 2: Pipeline Data (Airtable Campaign-Tracker)

Query Airtable Campaign-Tracker (tblgndBnHjy8dz6FU):
- **Leads by status** -- Count by Email Status and DM Status
- **Audit delivery rate** -- Of those who said yes, how many got an audit within 48 hours?
- **Stage progression** -- How many moved from reply → audit → conversation → call this week?
- **Stale leads** -- How many have been in the same status for 5+ days?
- **DM vs Email performance** -- Compare reply rates across channels

### Step 3: Content Data (Airtable Content-Engine + Vercel Analytics)

Query Airtable Content-Engine (tbl6JM8SLMDP84IGb):
- **Content published this week** -- Count by type (LinkedIn, blog, newsletter)
- **Publishing consistency** -- Were all scheduled slots filled? (Mon/Wed/Fri LinkedIn, newsletter when valuable, blog 1-2/month)

Check Vercel Analytics for blog performance:
- **Blog post performance** -- Views on posts published this week vs last week

### Step 4: Pattern Recognition

Cross-reference data to find patterns:
- **Industry x Reply correlation** -- Do certain business types (accountants, solicitors, IFAs) reply more than others?
- **Day-of-week effects** -- Do replies cluster on certain days? Best day to send?
- **Email approach patterns** -- What do successful outreach emails have in common? (length, personalisation, AI visibility angle)
- **Content x Engagement** -- Which LinkedIn pillar (Strategy/Systems/Data/Leadership) drives the most enterprise marketing leader engagement?

### Step 5: Recommendations

For each finding, produce a specific, actionable recommendation:

| Finding Type | Recommendation Format |
|-------------|----------------------|
| Winning industry | "Double down on [industry type]. Prioritise [X] in Google Maps prospecting next week." |
| Low reply rate | "Test a new email angle for [industry]. Current approach is [X]% — try [specific alternative]." |
| Stale leads | "Follow up on [N] leads stuck at [stage]. Use [specific approach]." |
| Content gap | "No [content type] published on [day]. Missed [topic opportunity]." |
| Conversion bottleneck | "[Stage] → [Stage] conversion is [X]%. Investigate [specific friction point]." |
| Emerging pattern | "3+ data points suggest [pattern]. Test with [specific experiment]." |

## Output Format

```
============================================
WEEKLY INTELLIGENCE BRIEF — Week of [DATE]
============================================

SPRINT CONTEXT
Sprint day [X]/30. Goal: [goal]. Pace: [on track / behind / ahead].

--------------------------------------------
WHAT WORKED (keep doing)
--------------------------------------------

1. [Finding] — [Data point]
   → Keep: [specific action to continue]

2. [Finding] — [Data point]
   → Keep: [specific action to continue]

--------------------------------------------
WHAT DIDN'T (stop or fix)
--------------------------------------------

1. [Finding] — [Data point]
   → Fix: [specific action to take]

2. [Finding] — [Data point]
   → Fix: [specific action to take]

--------------------------------------------
WHAT TO CHANGE (experiments for next week)
--------------------------------------------

1. [Hypothesis] — Based on [data point]
   → Experiment: [specific test to run]
   → Success metric: [how to measure]
   → Log in: /bi-experiment-log

--------------------------------------------
KEY METRICS SNAPSHOT
--------------------------------------------

OUTREACH (Gmail)
- Emails sent: [X] (target: 25/week) | Replies: [X] ([X]%)
- Audits requested: [X] | Audits paid: [X]
- Reply rate: [X]% (vs last week: [X]%)
- Best performing day/approach: [insight]

PIPELINE
- Active leads: [X] | Moved forward: [X] | Stale: [X]
- Conversations: [X] | Calls booked: [X] | Proposals: [X]

CONTENT
- Published: [X] pieces | Missed slots: [X]
- Best performing: [title] ([metric])

--------------------------------------------
RECOMMENDATIONS (ranked by impact)
--------------------------------------------

1. [HIGHEST IMPACT] [recommendation] — Expected impact: [what changes]
2. [recommendation] — Expected impact: [what changes]
3. [recommendation] — Expected impact: [what changes]
```

## Integration with fo-briefing

On Monday mornings, `fo-briefing` should invoke this skill and include the output as a new `WEEKLY INTELLIGENCE` section between `OUTREACH` and `CONTENT`. The briefing should highlight the top recommendation as a candidate for Priority #1 if it's higher impact than other options.

## Quality Gates

- [ ] Every recommendation traces to a specific data point (no gut feelings)
- [ ] At least one recommendation involves stopping something (not just adding)
- [ ] Metrics are compared to last week (not shown in isolation)
- [ ] Sprint context is included (recommendations align with sprint goal)
- [ ] No vanity metrics (impressions without conversion data are meaningless)
- [ ] At least one experiment proposed for next week

## Rules

1. Numbers without context are noise. Always compare to last week, to target, or to benchmark.
2. Correlation is not causation. Flag patterns but don't overstate confidence.
3. Recommend experiments, not conclusions. "Test X" is better than "X is the answer."
4. Kill recommendations are as valuable as grow recommendations. Stopping waste is growth.
5. Never recommend adding more without recommending what to cut.
6. Write for a founder with 10 minutes, not an analyst with 10 hours.
