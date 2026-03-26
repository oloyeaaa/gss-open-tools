---
name: fo-signal-funnel
description: >
  The Signal Funnel — GSS's lead routing framework. Shows the 3-lane funnel,
  validates channel routing, and returns the correct CTA for any channel.
  Triggers on: "signal funnel", "funnel check", "which lane", "routing check",
  "what CTA should I use", or /fo-signal-funnel.
---

# The Signal Funnel

## Goal

Enforce correct lead routing across all GSS channels. Every channel has one job. Every lead has one path. This skill is both a reference and a validator.

## Required Context

Load this file before executing:

1. `knowledge/signal-funnel.md` — The full Signal Funnel framework

## Modes

This skill operates in 3 modes based on context:

### Mode 1: "Show me the funnel"

Triggered by: "signal funnel", "show the funnel", "how does the funnel work", or /fo-signal-funnel with no arguments

**Process:**

1. Read `knowledge/signal-funnel.md`
2. Output the funnel summary in this format:

```
===================================
THE SIGNAL FUNNEL
===================================

LANE 1: AUTHORITY (LinkedIn Organic)
  Post → Engagement → Ready? → DM → Calendly → Call
                    → Not ready? → Newsletter (link in comments) → Nurture

LANE 2: OUTREACH (Cold Email + DMs)
  Email/DM → Reply → Conversation → Calendly → Call → Close
  Rule: NEVER link to newsletter. Direct-to-conversation only.

LANE 3: NURTURE (Newsletter)
  LinkedIn organic → Subscribe → Weekly issue → Buying signal → Personal outreach → Call
  Rule: ONLY fed by LinkedIn organic. Never promoted in email/DMs.

THE BRIDGE: AI Visibility Audit £297 (paid)
  Any lane → Interest → /ri-ai-presence-audit → PDF → "Want help fixing this?" → Calendly

===================================
ROUTING RULES
===================================
LinkedIn post  → Newsletter: YES (comments)  | Calendly: NO   | CTA: Engage/DM me
LinkedIn DM    → Newsletter: NEVER           | Calendly: YES  | CTA: Book a call
Cold email     → Newsletter: NEVER           | Calendly: YES  | CTA: Reply
Newsletter     → Newsletter: N/A             | Calendly: YES  | CTA: Book a call
AI Visibility Audit PDF → Newsletter: NEVER  | Calendly: YES  | CTA: Let's fix this
```

---

### Mode 2: "Routing check" (validate a piece of content or outreach)

Triggered by: "funnel check", "routing check", "check this against the funnel"

**Process:**

1. Read the content or outreach draft provided
2. Identify which lane it belongs to (Authority / Outreach / Nurture)
3. Check for anti-pattern violations:
   - Newsletter link in a cold email or DM? VIOLATION
   - Calendly link in a LinkedIn post? VIOLATION
   - Outreach offer in a newsletter? VIOLATION
   - Same person getting email AND DM in the same week? VIOLATION
   - No AI Visibility Audit step before pitching? WARNING
4. Output the validation result

Output format:
```
===================================
FUNNEL CHECK
===================================

Content type: [LinkedIn post / DM / email / newsletter / audit report]
Lane: [1 / 2 / 3]
Status: [CLEAN / VIOLATION / WARNING]

[If violation or warning:]
Issue: [what's wrong]
Fix: [what to change]

Correct CTA for this channel: [the right CTA]
```

---

### Mode 3: "What CTA should I use for [channel]?"

Triggered by: "what CTA", "which CTA", "what link", "what should I include"

**Process:**

1. Identify the channel from the user's question
2. Return the correct CTA and linking rules from the Signal Funnel

Output format:
```
===================================
CTA GUIDE — [CHANNEL]
===================================

Lane: [1 / 2 / 3]
Primary CTA: [the CTA]
Links to newsletter: [YES (in comments) / NEVER / N/A]
Links to Calendly: [YES / NO]
Tone: [engage / convert / nurture]

Example: [a short example CTA for this channel]
```

## Rules

1. The Signal Funnel is the single source of truth for lead routing
2. Every content and outreach skill should be consistent with these rules
3. If a draft violates the funnel, flag it immediately — don't publish
4. Lane 2 (outreach) NEVER links to newsletter — this is the hardest rule
5. Lane 1 (LinkedIn) newsletter link goes in the FIRST COMMENT, never in the post body
6. The AI Visibility Audit (£297, paid) is always the trust bridge — never skip straight to a proposal
7. When in doubt about routing, default to: "Does this help the lead book a call or stay warm?"

## Integration

Other skills should reference the Signal Funnel:

- **cm-linkedin-creator**: Check Lane 1 rules before finalising CTA
- **cm-newsletter-creator**: Check Lane 3 rules for correct CTA
- **fo-briefing**: Use funnel lanes to categorise today's priorities
- **fo-coordinator**: Route leads to the correct lane based on their signals
- **ri-ai-presence-audit**: Always position as The Bridge — AI Visibility Audit £297 (paid), trust-builder, not a sales pitch
