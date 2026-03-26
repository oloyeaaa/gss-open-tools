---
name: daily-outreach
description: >
  Guide the daily manual outreach workflow: Google Maps prospecting, AI Mode
  visibility check, Gmail email. Target: 5 emails/day to local Kent businesses
  before noon. Triggers on: "daily outreach", "send emails", "outreach check",
  "how many emails today", "outreach workflow", or /so-daily-outreach.
user-invocable: true
---

# Daily Outreach — Manual Gmail Workflow

## What This Skill Does

Guides the founder through the daily 5-email outreach routine. Checks progress, finds prospects, drafts emails, and logs activity.

## Required Context (load these files)

1. `departments/sales-outreach/templates/daily-outreach-playbook.md` — Step-by-step workflow
2. `departments/sales-outreach/templates/ai-visibility-audit-email.md` — Email template
3. `departments/sales-outreach/templates/outreach-tracker.csv` — Tracker format
4. `GTM_ICP_Brief.md` — ICP 2 definition (local businesses)

## Daily Routine

### Step 1: Check Progress
Use Gmail MCP (gmail_search_messages) to count emails sent today from the outreach workflow.
- If 5+ sent: "Outreach complete for today. Move to content."
- If < 5: "You need [5 - count] more emails. Let's go."

### Step 2: Find Prospects (if needed)
Guide the user to find local businesses:
1. Open Google Maps
2. Search: "[profession] in [Kent town]" (e.g., "accountants in Maidstone", "solicitors in Canterbury")
3. For each business: note name, website, phone, address
4. Check their AI visibility: search their service on Google AI Mode. Do they appear?

### Step 3: Draft Email
For each prospect, draft a personalised email using the template:
- Company name and location
- Specific AI Mode finding ("I searched [their service] on Google AI Mode. You do not appear.")
- Clear offer: AI Visibility Audit, £297, 48-hour delivery
- No free audit offer. Paid only.
- Send from Google Workspace (Gmail)

### Step 4: Log
Record each email in the outreach tracker:
- Date, Company, Contact, Email, Town, Profession, AI Mode Result, Email Sent (Y/N), Follow-Up Date

### Step 5: Follow-Up Check
Check for replies to emails sent 4+ business days ago.
- Reply received: respond within 4 hours
- No reply after 5 business days: park the lead
- Never follow up more than once

## Target

- 5 emails/day, Monday to Friday
- Before noon. No exceptions.
- Emails before content. Every day.
- 25/week, 100/month
- At 5% reply rate: 5 conversations/month
- Need ONE to convert at £297

## Tools

- Google Maps (Chrome, manual)
- Google AI Mode (google.com/search?udm=50)
- Gmail (Google Workspace)
- Google Sheet tracker (or local CSV)
- Chrome extension: gmaps-lead-scraper (departments/content-media/tools/gmaps-lead-scraper/)

## Rules

1. Emails before content. Every day.
2. No free audits. £297 paid offer only.
3. One follow-up at Day 4. Then park.
4. Local businesses only (Kent/SE England).
5. Target: accountants, solicitors, IFAs, mortgage brokers, estate agents.
6. Personalise every email. Reference their specific AI Mode result.
7. 30 minutes max per day on outreach. Then move to content.
