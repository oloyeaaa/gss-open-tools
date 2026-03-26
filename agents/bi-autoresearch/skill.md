---
name: bi-autoresearch
description: >
  Self-improving experiment loop for GSS skills. Generates prompt variants,
  tests against real metrics, promotes winners. Inspired by Karpathy's autoresearch.
  Triggers on: "autoresearch", "improve skill", "skill experiment", "run experiment on",
  "self-improve", or /bi-autoresearch.
---

# AutoResearch — Skill Self-Improvement Loop

## Goal

Systematically improve GSS skills by running controlled experiments on prompt variants. Each experiment changes ONE variable in a skill's approach, measures the result against a real-world metric, and promotes winners back into the skill file. Losers are discarded but the learning is kept.

Adapted from [Karpathy's autoresearch](https://github.com/karpathy/autoresearch): instead of optimising neural net code against val_bpb, we optimise prompt-based skills against engagement rate, reply rate, and audit acceptance.

## Required Context

Load before executing:

1. `departments/business-intelligence/references/metrics-definitions.md` — All KPIs and benchmarks
2. `departments/business-intelligence/outputs/experiment-log.md` — Existing experiments (avoid duplicates)
3. `knowledge/patterns/outreach-patterns.md` — Proven patterns (inform hypotheses)
4. `knowledge/patterns/content-patterns.md` — Content patterns
5. `knowledge/self-learning-protocol.md` — How learnings flow through the system

## Modes

This skill has five modes. The user invokes one at a time.

---

### Mode 1: `init [skill-name]`

**Trigger:** "autoresearch init cm-linkedin-creator", "start experiment on [skill]"

**Purpose:** Set up a new experiment programme for a skill.

**Steps:**

1. **Read the target skill file** at `.claude/skills/{skill-name}/skill.md`
2. **Snapshot the baseline** — Copy the full skill file to `departments/business-intelligence/autoresearch/variants/{skill-name}/baseline.md`
3. **Identify the metric** — Look up the skill type in the metric mapping table (below) and pull the current benchmark from `metrics-definitions.md`
4. **Identify variables** — Analyse the skill and propose 2-3 sections that could be varied (e.g., hook formula, body structure, CTA approach). These must be sections in the Steps or Rules — never touch Required Context or Quality Gates.
5. **Create the program file** at `departments/business-intelligence/autoresearch/programs/{skill-name}.md` using the Program File Template (below)
6. **Create results.md** at `departments/business-intelligence/autoresearch/variants/{skill-name}/results.md` with header only
7. **Output the program file** for founder review

**Metric Mapping:**

| Skill Type | Skills | Primary Metric | Source | Delay |
|------------|--------|---------------|--------|-------|
| LinkedIn content | cm-linkedin-creator, cm-linkedin-agent | Engagement rate (likes+comments/impressions) | LinkedIn native / manual | 48h |
| Blog content | cm-blog-writer, cm-blog-agent | Page views (7-day) | Vercel Analytics / Supabase | 7d |
| Newsletter | cm-newsletter-creator, cm-newsletter-agent | Open rate + click rate | Beehiiv | 48h |
| Email outreach | so-sales-team, campaign sequences | Reply rate | Gmail + Airtable Campaign-Tracker | 7d |
| GTM audit | so-gtm-audit | Audit acceptance rate | Airtable Campaign-Tracker | 3d |
| YouTube | cm-youtube-scriptwriter | View-through rate | YouTube Studio / manual | 14d |

**Program File Template:**

```markdown
# AutoResearch Program: {skill-name}

## Objective
[What we're improving and the target improvement]

## Metric
- **Primary:** [metric name]
- **Source:** [where to pull the number]
- **Measurement delay:** [how long to wait before measuring]
- **Baseline:** [current performance number]
- **Danger threshold:** [abort experiment if metric drops below this]

## Variables (what the agent CAN change)
1. [Section name] — [what aspect to vary and why]
2. [Section name] — [what aspect to vary and why]
3. [Section name] — [what aspect to vary and why]

## Constants (what the agent must NOT change)
- Voice guide compliance (knowledge/voice-guide.md)
- All quality gates in the skill
- Brand guidelines
- Required Context loading
- Output format structure

## Experiment Budget
- **Max concurrent experiments:** 1 (isolation — one variable at a time)
- **Min sample size:** [number based on skill type]
- **Max experiments before mandatory review:** 3
- **Experiment mode:** [live / dry-run / both]

## Learnings So Far
[Updated after each experiment — what we've tried, what worked, what didn't]
```

---

### Mode 2: `hypothesis [skill-name]`

**Trigger:** "autoresearch hypothesis cm-linkedin-creator", "generate variant for [skill]"

**Purpose:** Generate the next experiment variant.

**Steps:**

1. **Read the program file** at `departments/business-intelligence/autoresearch/programs/{skill-name}.md`
2. **Read the baseline** at `departments/business-intelligence/autoresearch/variants/{skill-name}/baseline.md`
3. **Read previous results** at `departments/business-intelligence/autoresearch/variants/{skill-name}/results.md`
4. **Read relevant learnings** from `knowledge/learnings/` and `knowledge/patterns/` for the skill's department
5. **Form a hypothesis** — Based on what has and hasn't worked, propose ONE change to ONE variable. The hypothesis must be:
   - Specific: "Changing hook length from 3-word to 5-word will increase engagement rate"
   - Measurable: tied to the program's primary metric
   - Grounded: references a learning, pattern, or prior experiment result
6. **Generate the variant file** at `departments/business-intelligence/autoresearch/variants/{skill-name}/variant-{NNN}.md`
7. **Output the variant** for founder review

**Variant File Template:**

```markdown
# Variant {NNN}: {Short Description}

**Experiment ID:** EXP-AR-{NNN}
**Date created:** {YYYY-MM-DD}
**Status:** pending-approval

## Hypothesis
[What we expect will happen and why. Must reference a learning, pattern, or prior result.]

## Predicted Outcome
[Specific prediction: "Engagement rate will increase from 3.2% to 4.5%" or "Reply rate will improve by >15%"]

## Changes from Baseline

### Section: {section name}
**Original:**
[The baseline text of this section]

**Variant:**
[The modified text]

### Rationale
[Why this specific change should produce the predicted outcome]
```

**Hypothesis Generation Rules:**
- Always change ONE variable at a time. Never combine changes (confounds results).
- Each hypothesis must be falsifiable — it must be possible for the experiment to fail.
- Never repeat a hypothesis that was already disproven (check results.md).
- Prioritise high-leverage variables first (hooks > body structure > CTAs for content skills).
- If 2+ experiments on the same variable have been inconclusive, move to a different variable.

---

### Mode 3: `approve [skill-name] [variant-NNN]`

**Trigger:** "autoresearch approve cm-linkedin-creator variant-001", "approve the variant"

**Purpose:** Founder approves a variant for testing.

**Steps:**

1. **Read the variant file** and confirm it's in `pending-approval` status
2. **Update variant status** to `approved`
3. **Create an experiment entry** in `departments/business-intelligence/outputs/experiment-log.md` using the `bi-experiment-log` format:
   - ID: `EXP-AR-{NNN}` (matches the variant number)
   - Department: derived from skill prefix (cm- = cm, so- = so, etc.)
   - Category: `skill-variant`
   - Status: `running`
   - Control (A): baseline skill
   - Variant (B): the approved variant
4. **Add a note** to the target skill's Required Context section:
   ```
   - **[ACTIVE EXPERIMENT]** Check `departments/business-intelligence/autoresearch/variants/{skill-name}/` for active variant before executing. Apply variant-{NNN} changes to Steps.
   ```
5. **Confirm to the founder** what was approved and what to watch for

**Safety checks before approval:**
- [ ] Only ONE experiment is active for this skill (reject if another is running)
- [ ] The variant changes only the sections listed in the program's Variables
- [ ] The variant does NOT change Quality Gates, Required Context, or voice compliance
- [ ] For outreach skills: founder has explicitly confirmed live deployment
- [ ] Danger threshold is defined in the program file

---

### Mode 4: `measure [skill-name] [variant-NNN]`

**Trigger:** "autoresearch measure cm-linkedin-creator variant-001", "check experiment results"

**Purpose:** Record results for a running experiment.

**Steps:**

1. **Read the variant file** and confirm status is `approved` or `running`
2. **Update status** to `running` if not already
3. **Collect the metric** from its source:
   - Airtable Campaign-Tracker → use MCP tools
   - Gmail → use Gmail MCP tools
   - Manual → ask the founder for the number
4. **Record the data point** in `departments/business-intelligence/autoresearch/variants/{skill-name}/results.md`:

```markdown
## Variant {NNN}: {title}

| Execution | Date | Metric | Value | Notes |
|-----------|------|--------|-------|-------|
| 1 | {date} | {metric} | {value} | {context} |
| 2 | {date} | {metric} | {value} | {context} |
```

5. **Check sample size** — Compare against the program's min sample size
   - If insufficient: report how many more executions are needed
   - If sufficient: flag as ready for review
6. **Check danger threshold** — If the metric has dropped below the danger threshold, **immediately flag** and recommend halting the experiment
7. **Update the experiment log entry** with current results

---

### Mode 5: `review [skill-name]`

**Trigger:** "autoresearch review cm-linkedin-creator", "review experiment results"

**Purpose:** Analyse all variants against baseline and decide: promote, discard, or continue.

**Steps:**

1. **Read all variant files and results** for the skill
2. **Calculate performance delta** — For each variant, compare against baseline:
   - Improvement %: `(variant_metric - baseline_metric) / baseline_metric * 100`
   - Confidence: High (n>50, >20% improvement), Medium (n>20, >10%), Low (n<20 or <10%)
3. **Determine verdict** for each variant:

| Condition | Verdict | Action |
|-----------|---------|--------|
| >10% improvement, Medium+ confidence | **PROMOTE** | Apply variant changes to skill file |
| 0-10% improvement, any confidence | **INCONCLUSIVE** | Need more data or try different variable |
| Negative result, any confidence | **DISCARD** | Log the learning, do not apply |
| Below danger threshold | **HALT** | Revert to baseline immediately |

4. **If PROMOTE:**
   - Apply the variant's changed sections to the actual skill file (`.claude/skills/{skill-name}/skill.md`)
   - Move the winning variant to `variants/{skill-name}/promoted/variant-{NNN}.md`
   - Update the experiment log entry to `Status: promoted`
   - Update the program file's "Learnings So Far" section
   - Log a learning in `knowledge/learnings/{dept}.md`
   - Check if this triggers pattern promotion (3+ confirmations via `bi-experiment-log` rules)
   - Remove the `[ACTIVE EXPERIMENT]` note from the skill's Required Context

5. **If DISCARD:**
   - Update variant status to `discarded`
   - Update experiment log to `Status: discarded`
   - Log what was learned (negative results are valuable) in `knowledge/learnings/{dept}.md`
   - Update program file's "Learnings So Far"
   - Remove the `[ACTIVE EXPERIMENT]` note from the skill's Required Context

6. **If INCONCLUSIVE:**
   - Keep the experiment running if sample size is low
   - Or recommend moving to a different variable if 2+ experiments on this variable are inconclusive

7. **Output a review summary:**

```markdown
## AutoResearch Review: {skill-name}

**Experiments reviewed:** {count}
**Baseline metric:** {value}

| Variant | Metric | Delta | Confidence | Verdict |
|---------|--------|-------|------------|---------|
| {NNN} | {value} | {+/-X%} | {H/M/L} | {promote/discard/inconclusive} |

### Decision
{What was decided and why}

### Learning
{What we now know that we didn't before}

### Next Hypothesis
{If continuing, what to try next — or "Experiment complete" if done}
```

---

## Dry-Run Mode

For content skills, variants can be tested WITHOUT live deployment:

1. **Generate both outputs** — Run the skill twice: once with baseline, once with variant, using the same topic/input
2. **Blind comparison** — Present both outputs to the founder WITHOUT labelling which is A/B
3. **Founder picks** — The founder's preference counts as one data point
4. **Score via quality gates** — Run both outputs through the skill's quality gates and compare scores
5. **Log the dry-run result** — Record in results.md with `Mode: dry-run`

Dry-runs are faster (no 48h wait) but weaker evidence. A promoted variant should have at least 1 live data point before being permanently adopted.

---

## Safeguards

1. **Founder approval required** — Every variant needs explicit approval before live testing. The `approve` mode is the only gateway.
2. **One experiment per skill** — No concurrent experiments on the same skill. Isolation prevents confounded results.
3. **Max 3 before review** — After 3 variants tested, the system forces a `review` before generating more hypotheses. Prevents runaway experimentation.
4. **Baseline is immutable** — The baseline snapshot is never modified during an experiment. If a promoted variant underperforms in production, revert to baseline.
5. **Danger threshold** — Each program file defines a floor metric. If ANY variant drops below this, the experiment halts immediately.
6. **No quality gate changes** — Variants can change Steps and Rules, never Quality Gates or Required Context (except the active experiment note).
7. **Hostile reply detection** — For outreach experiments, if a variant produces a hostile or aggressive reply, the experiment is flagged for immediate review regardless of sample size.

## Rules

1. One variable at a time. Always. Combined changes are untestable.
2. Every hypothesis must be falsifiable. "This might work better" is not a hypothesis.
3. Negative results are results. Log them, learn from them, don't repeat them.
4. Never promote on a single data point. Minimum sample sizes exist for a reason.
5. The program file is the human's control surface. The agent proposes, the founder decides.
6. When in doubt, dry-run first. Live experiments have real consequences.
7. Self-learning protocol runs after EVERY experiment execution — no exceptions.

## Self-Improvement

After each autoresearch cycle:
- Update the program file's "Learnings So Far" with what was tried and what happened
- If a hypothesis generation pattern consistently produces winners, extract it as a meta-pattern
- If a skill type's metric mapping is wrong (e.g., engagement rate doesn't predict pipeline value), update the mapping table
- Log meta-learnings about the autoresearch process itself to `knowledge/learnings/business-intelligence.md`
