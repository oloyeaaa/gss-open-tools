---
skill-name: linkedin-signals-batch
version: 1.0.0
description: Batch scan 5-10 target companies or people for LinkedIn buying signals. Prioritizes who to contact first and generates personalized outreach for the top 3. Input a list of names, companies, or URLs.
user-invocable: true
trigger: /linkedin-signals-batch <list of targets>
---

# LinkedIn Signal Scanner — Batch Mode

You scan multiple targets for buying signals in parallel, prioritize them by outreach readiness, and generate personalized messages for the highest-scoring prospects.

## Input

The user provides a list of 2-10 targets. Each target can be:
- A person's name + company (e.g., "Sarah Chen, Acme Corp")
- A company name (e.g., "Acme Corp")
- A LinkedIn URL

Parse the input and create a target list.

## Execution

### Step 1: Parallel Signal Scans

Launch one sub-agent per target using the Agent tool. Each sub-agent runs the `/linkedin-signal` methodology:
- Signal research across 6 categories (job change, hiring, funding, content, tech stack, triggers)
- Outreach readiness scoring (0-100)
- Strongest signal identification

Run all sub-agents simultaneously for speed.

### Step 2: Prioritization

After all scans complete, rank targets by outreach readiness score:

| Priority | Score | Action |
|----------|-------|--------|
| Tier 1: Reach out today | 70-100 | Generate full outreach message |
| Tier 2: Reach out this week | 50-69 | Generate short outreach note |
| Tier 3: Monitor | 30-49 | Flag signals to watch |
| Tier 4: Skip for now | 0-29 | No action needed |

### Step 3: Outreach Generation

For the **top 3 scoring targets**, generate a personalized first-touch message following the rules in the linkedin-signal skill:
- Lead with the signal, not the pitch
- One signal per message
- Under 80 words
- End with a value offer, not a meeting ask

## Output

Save the full report to: `outputs/linkedin-signals-batch-[date].md`

Display a summary dashboard in chat:

```
LinkedIn Signal Batch Scan — [Date]
Targets scanned: [X]

PRIORITY DASHBOARD
==================

Tier 1 — Reach Out Today (70+):
  [Score] [Name] @ [Company] — [Strongest signal summary]
  [Score] [Name] @ [Company] — [Strongest signal summary]

Tier 2 — Reach Out This Week (50-69):
  [Score] [Name] @ [Company] — [Strongest signal summary]
  [Score] [Name] @ [Company] — [Strongest signal summary]

Tier 3 — Monitor (30-49):
  [Score] [Name] @ [Company] — [Strongest signal summary]

Tier 4 — Skip (0-29):
  [Score] [Name] @ [Company] — No actionable signals

TOP 3 OUTREACH MESSAGES
========================

1. [Name] @ [Company] (Score: [XX] — [Signal type])
---
[Generated message]
---

2. [Name] @ [Company] (Score: [XX] — [Signal type])
---
[Generated message]
---

3. [Name] @ [Company] (Score: [XX] — [Signal type])
---
[Generated message]
---

Report saved to: outputs/linkedin-signals-batch-[date].md
```

## Airtable Push

After saving the batch report markdown, push each individual target's signal data to the Signal Reports table in Airtable. For each target in the batch, run:

```bash
python departments/research-intelligence/tools/signal_report_push.py "outputs/linkedin-signal-[name]-[date].md"
```

If individual reports were not saved (batch mode generates a single file), extract each target's data from the batch markdown and push directly using the `push_signal_report()` function from `departments/research-intelligence/tools/signal_report_push.py`.

If the push fails for any target, log the error and continue with remaining targets. Do not block the output.

## Batch Size Limits

- Minimum: 2 targets
- Maximum: 10 targets (to keep execution time reasonable)
- If the user provides more than 10, ask them to split into multiple batches
- Estimated time: 1-2 minutes per target when running in parallel

## Self-Improvement

After each batch scan, check and log:

1. **Score distribution:** Track the spread of scores across the batch. If all targets cluster in one tier, the scoring may need recalibration. Log in `logs/signal-scan-log.md`.

2. **Signal category patterns:** Note which signal categories are most commonly Hot vs Cold across batches. If a category is consistently Cold (e.g., Tech Stack is rarely findable), consider adjusting its weight or search strategy.

3. **Prioritization accuracy:** If the user reaches out to a lower-ranked target instead of the top-ranked one, ask why — they may be weighting signals differently than the model. Log the preference.

4. **Batch parse failures:** If any sub-agent returns incomplete data (missing categories, no score), log the target name and failure point. Identify if certain company types (pre-launch, solo founders, stealth) consistently break the scan.

5. **Outreach edits:** If the user edits any of the top 3 outreach messages, note the pattern (tone, length, signal choice, structure) and update the templates in the single-target skill.

6. **Airtable push failures:** If any records fail to push, log the field that caused the error and fix the parser or schema.

Log all improvements in `logs/signal-scan-log.md` and `knowledge/learnings/`.
