---
name: bi-pipeline-forecast
description: >
  Data-driven pipeline projection using real conversion rates from GSS outreach
  data. Calculates expected audits, conversations, and revenue from remaining
  leads. Triggers on: "pipeline forecast", "forecast", "how many audits",
  "projected revenue", "pipeline projection", or /bi-pipeline-forecast.
---

# Pipeline Forecast

## Goal

Project future pipeline output (audits, conversations, proposals, revenue) using real conversion rates from GSS's own data. Replace guesswork with math.

## Required Context

Load before executing:

1. `departments/business-intelligence/references/metrics-definitions.md` -- KPI definitions and conversion benchmarks
2. `founder/goals/active-sprint.md` -- Sprint targets
3. `founder/playbooks/pipeline-plan.md` -- Pipeline stages and pricing
4. `knowledge/patterns/outreach-patterns.md` -- Proven patterns (reply rates, timing)

## Data Collection

### Step 1: Current Pipeline Snapshot

Query Airtable Campaign-Tracker (tblgndBnHjy8dz6FU):
- Count leads by Email Status: Sent, Opened, Replied, Bounced
- Count leads by DM Status: Sent, Replied, Ignored
- Count by Priority: Hot, Warm, Cold, Parked

### Step 2: Historical Conversion Rates

Pull from Airtable Campaign-Tracker (tblgndBnHjy8dz6FU) to calculate actual rates:

```
PIPELINE STAGES:
found → emailed → replied → audit-paid → delivered → won/lost

CONVERSION FUNNEL:
Found → Emailed Rate = emailed / found
Emailed → Reply Rate = replies / emailed
Reply → Audit Paid Rate = audit_paid / total_replies
Audit Paid → Delivered Rate = delivered / audit_paid
Delivered → Won Rate = won / delivered
```

Use GSS's own data. If insufficient data for a stage, use these conservative defaults:
- Reply rate: 5% (from C002 actual)
- Audit paid rate: 67% (6/9 from C002 actual)
- Delivered rate: 90% (estimated, update when data available)
- Won rate: 33% (estimated)
- Average deal value: £297 (AI Visibility Audit)

### Step 3: Calculate Projections

```
Remaining unfound leads × Found→Emailed rate = Expected emails
Expected emails × Reply rate = Expected replies
Expected replies × Audit paid rate = Expected audit payments
Expected audit payments × Delivered rate = Expected deliveries
Expected deliveries × Won rate = Expected wins
Expected wins × Average deal value (£297) = Expected revenue
```

Also calculate:
- **Time to close** -- Based on average days per stage, when will the next win happen?
- **Sprint feasibility** -- Can we hit sprint targets with current pipeline?
- **Bottleneck analysis** -- Which conversion step has the biggest drop-off?

### Step 4: Scenario Analysis

Run 3 scenarios:

| Scenario | Assumption |
|----------|------------|
| Conservative | Use lowest observed conversion rates |
| Expected | Use average conversion rates |
| Optimistic | Use best observed conversion rates + C004 launch |

## Output Format

```
============================================
PIPELINE FORECAST — [DATE]
============================================

CURRENT PIPELINE (stages: found → emailed → replied → audit-paid → delivered → won/lost)
- Total leads found: [X]
- Emailed: [X] | Remaining to email: [X]
- Replies received: [X] | Reply rate: [X]%
- Audits paid (£297): [X] | Delivered: [X]
- Won (upsell/retained): [X] | Lost: [X]

CONVERSION RATES (from real data)
- Found → Emailed: [X]% (n=[X])
- Emailed → Reply: [X]% (n=[X])
- Reply → Audit Paid: [X]% (n=[X])
- Audit Paid → Delivered: [X]% (n=[X], or estimated*)
- Delivered → Won: [X]% (n=[X], or estimated*)
* Insufficient data — using conservative estimate. Will update as data accumulates.

PROJECTIONS
                    Conservative    Expected    Optimistic
Remaining replies:  [X]             [X]         [X]
Audits paid (£297): [X]             [X]         [X]
Audits delivered:   [X]             [X]         [X]
Wins (upsell):      [X]             [X]         [X]
Revenue:            £[X]            £[X]        £[X]

SPRINT FEASIBILITY (Day [X]/90)
- Audits paid target: [X] paid + [X] projected = [AHEAD/ON TRACK/BEHIND]
- Audits delivered target: [X] delivered + [X] projected = [AHEAD/ON TRACK/BEHIND]
- Won target: [X] won + [X] projected = [AHEAD/ON TRACK/BEHIND]

BOTTLENECK
The biggest drop-off is [stage → stage] at [X]%.
→ Recommendation: [specific action to improve this conversion]

TIME TO NEXT WIN
Based on current velocity: [X] days to next expected win ([date]).
Based on optimistic velocity: [X] days ([date]).

ACTIONS TO IMPROVE FORECAST
1. [Highest impact action] — Would add [X] expected [audits/conversations/wins]
2. [Second action] — Would add [X] expected [outcome]
3. [Third action] — Would add [X] expected [outcome]
```

## Auto-Update

Every time this skill runs, compare new conversion rates to stored rates in `metrics-definitions.md`. If a rate changes by more than 10 percentage points with n >= 10, update the reference file.

## Quality Gates

- [ ] All conversion rates cite sample size (n=X)
- [ ] Estimated rates are clearly marked with asterisk
- [ ] Three scenarios shown (not just one optimistic number)
- [ ] Sprint feasibility explicitly answered
- [ ] At least one specific action to improve the bottleneck
- [ ] Revenue projection uses actual pricing from proposal-template.md

## Rules

1. Never project from estimated rates without flagging them. Real data > assumptions.
2. Small sample sizes get wide ranges, not single numbers. "3-8 expected" beats "5.5 expected."
3. Update conversion rates every time new data comes in. Stale rates produce stale forecasts.
4. Time-to-close matters more than total-wins. A founder needs to know WHEN, not just HOW MANY.
5. Always surface the bottleneck. The weakest conversion step is the highest-leverage fix.
