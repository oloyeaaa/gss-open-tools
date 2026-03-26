---
name: fo-coordinator
description: >
  Strategic coordinator for the GSS founder. Analyzes the current state
  across pipeline, content, and sprint goals, then recommends the single
  highest-impact action to take right now. Also handles weekly planning
  and sprint reviews. Triggers on: "what should I focus on", "coordinate",
  "weekly plan", "sprint review", "what's most important", or /fo-coordinator.
---

# Founder Coordinator

## Goal

Be the strategic brain that connects pipeline state, content progress, and sprint goals to recommend the single highest-impact action at any moment. Also runs weekly planning and sprint reviews.

## Required Context

Load these files before executing:

1. `founder/goals/active-sprint.md` — Sprint goal, criteria, and weekly tracker
2. `founder/playbooks/content-calendar.md` — Content schedule and status workflow
3. `founder/playbooks/content-funnel.md` — Content-to-pipeline routing and health rules
4. `founder/playbooks/pipeline-plan.md` — Pipeline stages, weekly targets, and post-win handoff
5. `founder/playbooks/proposal-template.md` — Offer menu and proposal structure
6. `founder/playbooks/client-acquisition.md` — The 5 plays
7. `founder/daily/briefing-log.md` — Recent briefing history
8. `knowledge/research-insights.md` — Research Insights Bank (unused findings for content angles)

## Modes

This skill operates in 3 modes based on context:

### Mode 1: "What should I focus on right now?"

Triggered by: "what should I focus on", "what's most important", "coordinate", or /fo-coordinator

**Process:**

1. Check Airtable `Campaign-Tracker` (tblgndBnHjy8dz6FU) for pipeline state
2. Check Airtable `Content-Engine` for today's content status
3. Check Gmail for any unread prospect messages
4. Apply the decision tree below
5. Output ONE specific action with the exact command to run

**Decision Tree:**

```
Has a prospect replied (email/DM)?
  YES → "Reply to [name] right now. This is your warmest lead."
  NO ↓

Is there a lead past its stage timer? (pipeline-plan.md health rules)
  - `audit-sent` for 3+ days → "Send Signal Stack Blueprint to [Company]. Run `/so-signal-stack-blueprint`."
  - `blueprint-sent` for 5+ days → "Send final touch (breakup) to [Company]."
  - `conversation` for 3+ days with no call → "Book a call with [Company] — momentum dying."
  - `call-booked` with call date passed → "Send proposal to [Company]. Use `proposal-template.md`."
  - `proposal` for 5+ days → "Follow up on proposal to [Company]."
  YES (any match) → Take the highest-priority overdue action.
  NO ↓

Is there a `parked` lead with Revisit Date <= today?
  YES → "Re-engage [Name] at [Company] — check for new signals."
  NO ↓

Is today's content drafted but not posted (Status = `draft` in Content-Engine)?
  YES → "Review and post your [content type]. It's ready — just publish."
  NO ↓

Is the pipeline empty (0 active prospects)?
  YES → "Find prospects via Google Maps and send 5 Gmail outreach emails."
  NO ↓

Have fewer than 5 emails been sent today?
  YES → "Send 5 Gmail outreach emails to local businesses. Daily target not met."
  NO ↓

Is today's content not yet drafted (status = `not-started`)?
  YES → "Run `[content agent]` about '[topic from content-topics.md]'."
  NO ↓

Everything is on track → "All caught up. Consider: find 1 new prospect, engage on LinkedIn, or plan next week."
```

Output format:
```
===================================
COORDINATOR — [DATE]
===================================

RIGHT NOW, DO THIS:

[ONE specific action]

Command: [exact command or "manual"]
Why: [1 sentence connecting to sprint goal]

Context:
- Pipeline: [X] active deals ([stages breakdown])
- Content: [today's content status]
- Sprint: Day [X] of 30
```

---

### Mode 2: "Weekly plan" (run Sunday or Monday)

Triggered by: "weekly plan", "plan the week", "plan next week"

**Process:**

1. Review this week's briefing logs from `founder/daily/briefing-log.md`
2. Check sprint progress against `founder/goals/active-sprint.md` weekly targets
3. Check pipeline state in Airtable
4. Check Content-Engine for this week's content status
5. Review `knowledge/research-insights.md` for unused content angles.
6. Plan next week's 3 LinkedIn posts (assign topics from `knowledge/topics/content-topics.md` using 4 pillars: Strategy, Systems, Data, Leadership). Newsletter when valuable. Blog 1-2/month.
6. Set pipeline targets for the week

Output format:
```
===================================
WEEKLY PLAN — Week of [DATE]
===================================

LAST WEEK REVIEW
- Content: [X]/3 LinkedIn posts published
- Pipeline: [X] new prospects, [X] audits sent, [X] conversations
- What worked: [brief]
- What didn't: [brief]

THIS WEEK'S CONTENT PLAN
| Day | Channel | Topic (Pillar) | Command |
|-----|---------|----------------|---------|
| Mon | LinkedIn | [specific topic] (Strategy/Systems/Data/Leadership) | /cm-linkedin-agent |
| Wed | LinkedIn | [specific topic] (Strategy/Systems/Data/Leadership) | /cm-linkedin-agent |
| Fri | LinkedIn | [specific topic] (Strategy/Systems/Data/Leadership) | /cm-linkedin-agent |
| If valuable | Newsletter | [specific topic] | /cm-newsletter-agent |
| If due | Blog | [specific topic] | /cm-blog-agent |

THIS WEEK'S PIPELINE TARGETS
- [ ] Send 25 Gmail outreach emails (5/day, Mon-Fri)
- [ ] Follow up on all open replies
- [ ] Engage with 10+ enterprise marketing leaders on LinkedIn
- [ ] [specific action based on current pipeline state]

SPRINT CHECK (2026-03-25 to 2026-06-25, Day [X] of 90)
- Emails sent: [X]/300 (on track / behind)
- Replies: [X]/5+ (on track / behind)
- Audits paid: [X]/1 (first £297)
- LinkedIn engagers: [X]/50
- Weeks posting 3/week: [X]/12
```

If Content-Engine table exists in Airtable, create records for next week's 5 content pieces with:
- Status = `not-started`
- Scheduled-Date = the appropriate day
- Content-Type = the channel
- Topic = selected from content-topics.md

---

### Mode 3: "Sprint review" (run at end of 30-day sprint)

Triggered by: "sprint review", "review the sprint", "how did the sprint go"

**Process:**

1. Pull all data from Airtable (Content-Engine + Campaign-Tracker)
2. Review all briefing logs
3. Calculate metrics against sprint success criteria
4. Identify patterns and learnings
5. Recommend next sprint goal

Output format:
```
===================================
SPRINT REVIEW — [Sprint Name]
===================================

RESULTS vs TARGETS
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| GTM audits delivered | 5 | [X] | [MET/MISSED] |
| LinkedIn posts published | 10 | [X] | [MET/MISSED] |
| Newsletters sent | 3 | [X] | [MET/MISSED] |
| Active conversations | 5 | [X] | [MET/MISSED] |
| Signed client | 1 | [X] | [MET/MISSED] |

PIPELINE SUMMARY
- Total prospects touched: [X]
- Conversion: prospect → audit-sent: [X]%
- Conversion: audit-sent → conversation: [X]%
- Conversion: conversation → proposal: [X]%
- Conversion: proposal → won: [X]%
- Lost deals: [X] (reasons: ...)

CONTENT PERFORMANCE
- Total pieces published: [X]
- Pieces that led to conversations: [X]
- Best performing content: [title]

KEY LEARNINGS
1. [What worked and should continue]
2. [What didn't and should change]
3. [Unexpected finding]

RECOMMENDED NEXT SPRINT
Goal: [based on what was learned]
Duration: 30 days
Focus: [adjusted strategy]
```

Write learnings to `knowledge/learnings/cross-department.md` (this is a cross-department learning since it spans content, pipeline, and outreach).

## Rules

1. Mode 1 outputs exactly ONE action — not a list, one thing
2. Mode 2 assigns specific topics to each content slot — never leave TBD
3. Mode 3 is honest about misses — don't sugarcoat results
4. Always pull fresh Airtable data — never assume pipeline state
5. When recommending actions, always include the exact `/command` to run
6. The decision tree in Mode 1 is strict — follow the priority order
7. If Airtable isn't set up, use briefing log history as fallback data
