---
name: fo-briefing
description: >
  Morning briefing for the GSS founder. Checks Google Calendar, Gmail,
  Airtable pipeline, Airtable content calendar, and content backlog to
  produce today's top 3 priorities focused on the current sprint goal.
  Triggers on: "morning briefing", "daily briefing", "what should I do today",
  "today's priorities", "brief me", or /fo-briefing.
---

# Founder Morning Briefing

## Goal

Give the founder a clear, actionable start to the day. Check all inputs (calendar, email, pipeline, content schedule), assess what's urgent, and output exactly 3 priorities ranked by impact on the current sprint goal.

## Required Context

Load these files before executing:

1. `founder/goals/active-sprint.md` — Current sprint goal and success criteria
2. `founder/playbooks/content-calendar.md` — Weekly content schedule and status workflow
3. `founder/playbooks/content-funnel.md` — Content-to-pipeline routing, conversion triggers, health rules
4. `founder/playbooks/pipeline-plan.md` — Pipeline stages and health rules
5. `founder/playbooks/client-acquisition.md` — Available plays and daily action priorities
6. `founder/playbooks/proposal-template.md` — Offer menu and proposal structure (for pipeline stage recommendations)
7. `knowledge/research-insights.md` — Research Insights Bank (recent findings for content fuel)

## Instructions

When this skill is triggered, execute these steps in order:

### Step 1: Check Calendar

Use the Google Calendar MCP to get today's events.

- Call `gcal_list_events` for today's date
- Note: meeting times, free blocks, and total available work hours
- Flag any prospect calls or client meetings as high priority

### Step 2: Check Email

Use the Gmail MCP to scan for actionable messages.

- Call `gmail_search_messages` with query: `is:unread newer_than:1d`
- Look for: prospect replies, newsletter signups, audit requests, client inquiries
- Flag any message that relates to the sprint goal (client acquisition)
- Note the count of unread messages and any that need a reply today

### Step 2b: Check Outreach (Gmail MCP)

Search Gmail for replies to outreach emails sent in the past 7 days. Count: emails sent this week, replies received, audit requests. Use Gmail MCP (gmail_search_messages) to search for recent replies from outreach targets.

### Step 2c: Weekly Intelligence Brief (Mondays only)

On Mondays, invoke `/bi-weekly-intel` to produce the Weekly Intelligence Brief. This analyses the past 7 days of outreach, content, and pipeline data and produces actionable recommendations.

Include the output as a `WEEKLY INTELLIGENCE` section after OUTREACH. The top recommendation from the brief should be considered as a candidate for Priority #1 if it's higher impact than other options.

On non-Mondays, skip this step.

### Step 3: Check Pipeline (Airtable)

Use the Airtable MCP to check the `Campaign-Tracker` table (tblgndBnHjy8dz6FU). Pipeline stages and health rules are defined in `founder/playbooks/pipeline-plan.md`.

- List all records
- Count by status: found, emailed, replied, audit-paid, delivered, won, lost
- Check health rules for each stage:
  - Email sent with no reply after 5 business days → park
  - Reply received → respond within 4 hours
  - Audit paid → deliver within 48 hours
- Flag `replied`, `audit-paid`, and `delivered` stages as active deals (highest priority)
- If pipeline has 0 records at found/emailed stage: note "Pipeline empty — finding prospects is priority #1"

If Airtable MCP fails or table doesn't exist yet, note "Pipeline not set up" and move on.

### Step 4: Check Content Schedule (Airtable)

Use the Airtable MCP to check the `Content-Engine` table.

**4a. What's due today?**

Check today's day of week against the content calendar:
- Monday / Wednesday / Friday → LinkedIn post due (`/cm-linkedin-agent`) — 4 pillars: Strategy, Systems, Data, Leadership
- Newsletter → when there is something worth sharing (not on a fixed day)
- Blog → 1-2 posts/month, portfolio quality (`/cm-blog-agent`)
- Saturday / Sunday → No content due

Query Content-Engine for records where `Content Type` matches today's channel and `Date Created` is recent (today or yesterday).

**4b. Check status and generate the right instruction:**

| Status Found | Briefing Says |
|-------------|---------------|
| No record exists for today's content type | "Run `[agent command]` to create today's [content type]" |
| `draft` | "Review your [content type] draft and publish it. Then update Airtable Status to `published`." |
| `published` | Nothing — already done |

**4c. Check yesterday's content:**

Query Content-Engine for records where `Content Type` matches yesterday's channel and `Status` = `draft`.
- If found: "Yesterday's [content type] wasn't posted. Review and publish it."

**4d. Content health check:**

Check content health rules from `founder/playbooks/content-funnel.md`:
- Is a draft sitting in `review` for 4+ hours?
- Was a publish slot missed this week?
- Is the topic bank below 5 pending topics?
- Was the Tuesday newsletter missing its companion LinkedIn article?
- Has the same theme been used 3 weeks in a row?

Flag any violations in the briefing output.

**4e. Fallback (no Airtable):**

If Airtable MCP fails or Content-Engine table doesn't exist:
- Read `founder/daily/briefing-log.md` for recent history
- Read `knowledge/topics/content-topics.md` for pending topics
- Use the content calendar schedule to determine what's due today
- Note "Content-Engine table not set up — see `founder/playbooks/airtable-setup.md`"

### Step 5: Set Priorities

**5a. Sprint Velocity Check (do this FIRST):**

Calculate sprint velocity before setting priorities:
- Days elapsed: [today - 2026-03-25]
- Days remaining: [2026-06-25 - today]
- Sprint targets: 50+ enterprise leaders engaging on LinkedIn, first £297 AI Visibility Audit paid, 12 consecutive weeks of 3 posts/week, 300+ outreach emails sent, 5+ meaningful replies

**If behind pace, override normal priority ranking:**
- < 1 audit delivered per week elapsed → Priority #1 MUST be "Run an audit on [specific prospect]"
- 0 active conversations → Priority #1 MUST be "Send outreach to [highest-signal prospect]"
- 0 proposals sent after day 20 → Priority #1 MUST be "Convert [best conversation] to a call NOW"
- Pipeline has 0 records at `prospect` stage → Priority #1 MUST be "Find prospects — pipeline is empty"

**5b. Priority ranking (highest to lowest):**

1. Reply to a prospect who responded (direct revenue path)
2. Follow up on a lead going cold (save the opportunity)
3. Follow up on overdue Next-Action in pipeline
4. Deliver a GTM audit to a prospect (lead magnet)
5. Run outreach to a signal-qualified lead (new pipeline)
6. Post content that's already drafted (Status = `draft` in Content-Engine)
7. Run content agent for today's scheduled content (no record in Content-Engine)
8. Write a blog post (long-term SEO/AEO)

**Constraints:**
- At least 1 priority must be a direct client acquisition action (priorities 1-5)
- If content is due today and not yet drafted, 1 priority must be running the content agent
- If content is drafted but not posted, 1 priority must be reviewing and posting
- Priorities must be specific: include the person, company, topic, or exact command
- Sprint velocity overrides always take priority #1 slot

**Content-specific instructions:**
- Check `knowledge/research-insights.md` for recent findings that can fuel this week's content.
- When telling the founder to create content, specify the topic from `knowledge/topics/content-topics.md`
- Example: "Run `/cm-linkedin-agent` about 'Inconsistent Agency Performance — 0.35% vs 100+ Responses'"
- When telling the founder to review, specify the file path from the Airtable record

### Step 6: Output the Briefing

Format the output exactly like this:

```
===================================
SPRINT DAY [X]/30 — [DATE] ([DAY OF WEEK])
===================================
Goal: [sprint goal from active-sprint.md]
Pace: [X] enterprise engagers (target 50) | [X] emails sent (target 300) | [X] replies (target 5) | [X] audits paid (target 1) | [X] weeks posting (target 12)
Verdict: [ON PACE / BEHIND — need X more audits this week / CRITICAL — 0 conversations]

===================================
WHAT YOU MUST DO TODAY (non-negotiable)
===================================

1. [THE ONE THING] — [why, in 10 words max]
   Do this FIRST. Before content. Before email.
   Command: [the /command to run, or "manual" if it's a reply/call]
   Time: [X] mins

2. [SECOND THING] — [why]
   Command: [command]
   Time: [X] mins

3. [THIRD THING] — [why]
   Command: [command]
   Time: [X] mins

Time budget: [X]h available (6-8am blocks). Allocate above.

===================================
STATUS (what informed the priorities)
===================================

PIPELINE (Campaign-Tracker)
- found: [X] | emailed: [X] | replied: [X]
- audit-paid: [X] | delivered: [X]
- won: [X] | lost: [X]
- Active deals: [X] (replied + audit-paid + delivered)
- Overdue follow-ups: [list any leads past their stage timer]

CALENDAR
- [time] [event] | [time] [event] | ...
- Free blocks: [list available work windows]

EMAIL
- [X] unread messages
- Action needed: [list any prospect/client emails that need replies]

OUTREACH (Gmail)
- Emails sent this week: [X] (target: 25/week)
- Replies received: [X]
- Audit requests: [X]
- Audits paid: [X]

CONTENT
- Today ([day]): [content type] — Status: [status]
  → [instruction based on status]
- Yesterday's unposted: [any]
```

### Step 7: Log the Briefing

Append today's briefing summary to `founder/daily/briefing-log.md`:

```
## [DATE] ([DAY])
P1: [priority 1 summary]
P2: [priority 2 summary]
P3: [priority 3 summary]
Pipeline: [X] found, [X] emailed, [X] replied, [X] audit-paid, [X] delivered, [X] won/lost
Content: [today's content type] — [status]
Calendar: [X] meetings, [X]h free
```

### Step 8: Schedule Follow-Up Reminders

After identifying overdue follow-ups in Step 3, use Google Calendar MCP to create reminder events for any pipeline lead that needs action:

For each lead with an overdue follow-up:
1. Call `gcal_create_event` with:
   - Title: "FOLLOW UP: [Company] — [action needed]"
   - Date: tomorrow at 6:00am
   - Duration: 15 minutes
   - Description: "[Lead name] at [Company]. Stage: [stage]. Action: [specific next step from pipeline-plan.md]"

For each lead approaching a timer deadline (within 24h):
1. Call `gcal_create_event` with:
   - Title: "PIPELINE: [Company] — [action] due tomorrow"
   - Date: the deadline date at 6:00am
   - Duration: 15 minutes
   - Description: same format

Rules:
- Only create events for CRITICAL and WARNING items (not ATTENTION)
- Check existing calendar events first (via `gcal_list_events`) to avoid duplicates
- Never create more than 5 follow-up events per briefing
- If Google Calendar MCP is not available, list the follow-ups in the briefing output instead and note "Calendar MCP not connected — add these manually"

## Rules

1. Always check all 4 inputs (calendar, email, pipeline, content) — never skip one
2. If an MCP tool fails, note it in the output and continue with what's available
3. Never set more than 3 priorities — focus beats volume
4. At least 1 priority must directly advance client acquisition
5. Be specific — name the person, company, or topic in each priority
6. Don't fabricate pipeline data — if Airtable is empty, say so
7. Keep the briefing concise — this should take under 2 minutes to read
8. Saturday/Sunday: no content due, focus on pipeline review and planning
9. If the founder hasn't posted yesterday's content, nag them before suggesting new content
10. Sprint velocity overrides always take the #1 priority slot — if behind pace, say so bluntly
11. Time estimates must fit within the 6-8am morning block (2 hours max)
