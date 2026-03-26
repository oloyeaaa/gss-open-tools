---
name: linkedin-creator
description: >
  Use when asked to write a LinkedIn post, LinkedIn carousel, or any LinkedIn content.
  Triggers on: "LinkedIn post", "write a post about", "carousel about",
  "post about", "LinkedIn content", "social post", or /linkedin-post.
  Handles both standard posts (under 1,300 chars) and multi-slide carousels.
---

# LinkedIn Creator Skill

## Goal

Produce a ready-to-publish LinkedIn post or carousel that sounds exactly like Oloye Adeosun wrote it. Every post is a story with loops inside bigger loops. Grabs attention. Evokes emotion. Makes the reader feel something before they learn something.

**Positioning:** Enterprise marketing practitioner who publishes original research on AI visibility and enterprise marketing. "I publish original research on AI visibility and enterprise marketing."
**Primary audience (ICP 1):** Enterprise marketing/sales leaders (VPs, Heads of, Directors of Marketing/Sales/Demand Gen). Mid-market to enterprise.
**Secondary audience (ICP 2):** Local businesses in Kent/SE England (outreach only, never in LinkedIn content).
**Content test:** "Would this make someone think 'this person should be running an enterprise marketing department'?" If not, don't publish.

## Required Context

Before executing, load:
1. `knowledge/voice-guide.md` — Voice characteristics, banned words, preferred lexicon
2. `departments/content-media/references/linkedin-formats.md` — All post format structures
3. `GTM_ICP_Brief.md` — Dual-ICP model, builder psychology, lead magnet strategy
4. `brands/gss/brand_assets/brand-guidelines.md` — Colours and typography (for carousels only)
5. `knowledge/research-insights.md` — Research Insights Bank (your own data points, benchmarks, citable stats)
- **[ACTIVE EXPERIMENT]** Check `departments/business-intelligence/autoresearch/variants/cm-linkedin-creator/` for active variant before executing. Apply variant changes if present.

## Step 1: Classify the Request

Determine output type:

- **Standard post** — Single text post, under 1,300 characters
- **Carousel** — Multi-slide visual sequence, 5-10 slides, 1080x1080px each

If the user does not specify, default to standard post.

## Step 2: Select Theme and Format

**Theme** (pick one — this maps to the content calendar rotation):

| Pillar | What It Proves | Example |
|--------|---------------|---------|
| Strategy | Thinks beyond campaigns | "AI visibility is not an SEO problem. It is a recommendation problem." |
| Systems | Builds, not just manages | "I automated our competitive intelligence with 5 AI agents. 10 minutes." |
| Data | Measures what matters | "We scored 50 enterprise companies. 44% scored 2/25 on citation." |
| Leadership | Cross-functional thinker | "AI visibility sits at the intersection of brand, SEO, content, and product marketing. Most companies have no single owner." |

**Format** (pick one):

| Format | Structure | Best For |
|--------|----------|----------|
| The Story Build | Hook → origin tension → "so I built..." → architecture → result → lesson | Build theme. Flagship format. |
| The Pattern Reveal | Hook → "I noticed something..." → data → pattern → implication → question | Data theme. First-party research. |
| The Diagnosis | Hook → "Here's what I found..." → findings → the hidden thing → reframe | Diagnostic theme. Audit stories. |
| The Unpopular Take | Controversial claim → "Here's why..." → evidence → restate with confidence | Contrast theme. Shareable. |
| The Build Log | "Build Log: [what]. [time]." → what → why → how → result → lesson | Build theme. Quick format. |
| The Diagnostic Question | Question → sub-questions → "If you can't answer yes..." → reframe | Diagnostic theme. Engagement driver. |

If the user specifies a theme/format, use those. If not, classify the topic and select.

## Step 3: The Story Loop Architecture

**This is the most important step.** Every post is a nested story structure. The reader must feel compelled to keep reading because you've opened loops they need closed.

### How Story Loops Work

```
OUTER LOOP (opens in hook, closes at the end)
  The big question/tension/gap. Reader needs this resolved.

  INNER LOOP 1 (opens and closes in the body)
    A mini-story, example, or data point that partially addresses
    the outer loop but opens its own question.
    → Closes with a twist, insight, or "but then..."

  INNER LOOP 2 (opens and closes in the body)
    Another angle on the same tension.
    → Closes with a reveal or connection back to the outer loop.

OUTER LOOP CLOSES (the payoff — lesson, reframe, or question)
```

### Loop Mechanics

**Opening a loop:** Create a gap between what the reader knows and what they want to know.
- State something unexpected: "50 enterprise companies scored. Same finding. Every time."
- Imply a hidden answer: "The problem wasn't the emails."
- Introduce a character with a problem: "A comms agency. 15 people. Zero content published."
- Contrast two things: "300 leads vs 900 leads. The smaller list won."

**Keeping a loop open:** Don't resolve it immediately. Add context, detail, or a second loop first.
- "But that's not the interesting part."
- "I almost missed it."
- "Here's where it gets uncomfortable."

**Closing a loop:** Deliver the payoff. Make the reader feel something.
- Reveal the hidden pattern
- Flip the assumption
- Connect back to the reader's own situation
- End on an emotion, not a fact

### Emotional Beats

Every post must hit at least 2 of these emotions:

| Emotion | How To Trigger It | Example |
|---------|------------------|---------|
| Recognition | Describe their exact situation | "You're sending emails from a personal inbox." |
| Surprise | Reveal something counter-intuitive | "The agencies scored lowest on their own GTM." |
| Discomfort | Name the thing they're avoiding | "Your best asset is buried on page 4 of your website." |
| Pride/Possibility | Show what's achievable | "50 enterprise companies scored for AI visibility. One person. 35+ AI-powered marketing skills built." |
| Relief | Validate their instinct | "You were right to distrust open rate data." |
| Curiosity | Open a gap they must close | "I scored their website. The number was brutal." |

## Step 4: Write the Hook

The hook is the first 1-2 lines. It determines whether the post gets read.

Rules:
- Line 1 must open the outer loop — create a gap the reader must close
- 4-10 words on line 1
- Must evoke an emotion (curiosity, recognition, surprise, discomfort)
- NOT a generic statement — must be specific enough to feel real
- No banned words (check voice-guide.md)

Hook formulas (updated for story loop structure):

```
[Specific number + unexpected outcome.]  → "50 companies scored. Same hidden pattern." (6 words)
[Character + contradiction.]              → "A storytelling agency with zero stories." (6 words)
[Personal moment + tension.]              → "I almost emailed and DM'd the same person." (8 words)
[Counter-intuitive result.]               → "The smaller list outperformed 3 to 1." (7 words)
[Build reveal.]                           → "I replaced 4 paid tools last month." (7 words)
[Direct contradiction of common advice.]  → "Stop tracking your email open rates." (6 words)
[The moment something clicked.]           → "I was looking at the data wrong." (7 words)
```

## Step 5: Write the Body

Follow the story loop architecture from Step 3. The body must:

1. **Keep the outer loop open** — don't answer the hook immediately
2. **Open 1-2 inner loops** — mini-stories, examples, data points
3. **Close inner loops** with a twist or insight
4. **Build toward the outer loop payoff**

Before writing, check `knowledge/research-insights.md` for real data points. Use your own research stats (AI Visibility Benchmark, etc.) over external sources wherever possible. Link to the research page as the source.

Writing rules for ALL formats:
- Short lines. Maximum 8-10 words per line.
- High whitespace. Blank line every 1-3 lines.
- Arrow bullets (→) not dashes or dots for lists.
- No emojis. No exclamation marks. No hashtags.
- Every line earns its place. Cut ruthlessly.
- Transition between loops with emotional beats, not logical connectors.
- The reader should feel the shift between loops, not read "however" or "furthermore."

### Body Structure by Format

**THE STORY BUILD:**
Hook (outer loop opens)
→ "Here's the backstory..." (context — 2-3 lines)
→ The problem/frustration (inner loop 1 opens)
→ "So I built..." (inner loop 1 closes with the build)
→ What it actually does (inner loop 2 — the architecture)
→ The result (inner loop 2 closes)
→ The lesson (outer loop closes)

**THE PATTERN REVEAL:**
Hook (outer loop opens)
→ "The first audit showed..." (inner loop 1 — example)
→ "Then the second..." (inner loop 1 extends)
→ "By the fifth, I saw it." (inner loop 1 closes — pattern revealed)
→ What the pattern means (inner loop 2 — implication)
→ Why it matters to the reader (outer loop closes)

**THE DIAGNOSIS:**
Hook (outer loop opens)
→ "I ran the audit." (inner loop 1 — the process)
→ The score + surface findings (inner loop 1 closes)
→ "But then I found something else." (inner loop 2 opens)
→ The hidden thing (inner loop 2 closes — the real insight)
→ Reframe for the reader (outer loop closes)

**THE UNPOPULAR TAKE:**
Hook — the controversial claim (outer loop opens)
→ "I know that's not what you want to hear." (tension held)
→ Evidence point 1 (inner loop 1 — data)
→ Evidence point 2 (inner loop 2 — experience)
→ "Here's what actually works." (inner loops close)
→ Restate the take with confidence (outer loop closes)

**THE BUILD LOG:**
"Build Log: [what]. [time]." (outer loop opens — what did you build?)
→ Context — why this needed building (inner loop 1)
→ What was built — arrow bullets (inner loop 1 closes)
→ The result — numbers (inner loop 2)
→ The one-line lesson (outer loop closes)

**THE DIAGNOSTIC QUESTION:**
Question (outer loop opens — can you answer this?)
→ Sub-questions — arrow bullets (inner loops — each one is a mini-test)
→ "If you can't answer yes to all five..." (inner loops close)
→ Reframe what it means (outer loop closes)

## Step 6: Write the CTA

CTA depends on the post's purpose. Keep it conversational, not salesy.

| Post Purpose | CTA Style |
|-------------|-----------|
| Engagement driver | Question that invites stories: "What's the most expensive tool you've replaced with AI?" |
| Lead magnet | "I turned this into a template. Link in comments." |
| Authority builder | "Follow for more build logs." or no CTA at all. |
| Conversation starter | "DM me if you've seen this pattern too." |

Rules:
- Never end with "Let's connect" or "Thoughts?"
- Lead magnet links go in FIRST COMMENT only, never in post body
- Maximum 1 CTA per post
- CTA must feel like a natural extension of the story, not a pivot to selling
- Comment CTA links to website (blog, research, playbook, scorecard) or newsletter. NEVER to Calendly or offer page. NEVER include price.

## Step 7: Write Carousel Slides (If Carousel)

Only execute this step if output type is carousel.

Carousel structure:
- Slide 1: Hook slide (bold statement, 3-6 words, brand colours). Opens the outer loop.
- Slides 2-8: One point per slide (headline + 1-2 supporting lines). Each slide is a loop beat.
- Final slide: CTA slide (what to do next). Closes the outer loop.

Slide specifications:
- Dimensions: 1080x1080px
- Background: #07202b (dark navy)
- Headline text: White (#ffffff), bold
- Accent elements: #f17021 (signal orange)
- Slide number: Top-left, orange text (e.g., "3/8")

For each slide, output:

```
SLIDE [N]/[TOTAL]
Headline: [Main text — bold, large]
Supporting: [1-2 lines — smaller, white]
Visual note: [Any specific layout instruction]
Loop beat: [Which loop this opens/advances/closes]
```

## Step 8: Quality Gates

Run every gate before delivering. All must pass.

**Gate 1 — Voice Check:**
- [ ] Zero banned words (scan against full list in voice-guide.md)
- [ ] No exclamation marks, no emojis, no hashtags
- [ ] Clinical tone, not enthusiastic
- [ ] Axiomatic statements, not hedged opinions

**Gate 2 — Story Loop Check:**
- [ ] Outer loop opens in the hook
- [ ] At least 1 inner loop opens and closes in the body
- [ ] Outer loop closes at the end (payoff delivered)
- [ ] Reader feels compelled to keep reading at every line break
- [ ] No section is just "information" — every section is a story beat

**Gate 3 — Emotion Check:**
- [ ] Post triggers at least 2 emotions from the emotion table
- [ ] The hook creates curiosity or recognition
- [ ] The payoff creates surprise, relief, or possibility
- [ ] Reader feels something before they learn something

**Gate 4 — Enterprise ICP Check:**
- [ ] A VP of Marketing would find this valuable or shareable
- [ ] Shows enterprise-level thinking (not beginner tactics)
- [ ] Positions Oloye as someone who should be running an enterprise marketing department
- [ ] Could NOT have been written by a generic marketing agency
- [ ] Repels guru energy (no "5 steps to X", no hype)

**Gate 5 — Specificity Check:**
- [ ] Contains at least one specific number
- [ ] Names at least one specific tool, metric, or finding
- [ ] Target reader thinks "this is my exact situation" or "I want to build that"

**Gate 6 — Format Check:**
- [ ] Standard post: Under 1,300 characters
- [ ] Hook: 4-10 words on first line
- [ ] High whitespace throughout
- [ ] Follows the selected format structure

## Step 9: Test Metadata

Every post output must include test metadata for the content testing framework:

```
**Test metadata:**
- Theme: [The Build / The Data / The Diagnostic / The Contrast]
- Format: [format name]
- Hook style: [story opener / data-led / contradiction / character / personal moment]
- CTA type: [engagement question / lead magnet / authority / conversation / none]
- Emotion targets: [which 2-3 emotions this post aims to trigger]
- Lead magnet tie-in: [what lead magnet could pair with this post, if any]
```

## Step 10: Output

**For standard posts:**

```markdown
## LinkedIn Post: [Topic]

**Theme:** [theme]
**Format:** [format name]
**Characters:** [count]

**Test metadata:**
- Theme: [theme]
- Format: [format]
- Hook style: [style]
- CTA type: [type]
- Emotion targets: [emotions]
- Lead magnet tie-in: [magnet or "none"]

---

[THE COMPLETE POST]

---

**Story loop structure:**
- Outer loop: [what opens / what closes]
- Inner loop 1: [what opens / what closes]
- Inner loop 2: [what opens / what closes] (if applicable)

**Quality gates:** All passed.
```

**For carousels:**

```markdown
## LinkedIn Carousel: [Topic]

**Theme:** [theme]
**Slides:** [count]

**Test metadata:**
[same as above]

---

[SLIDE-BY-SLIDE BREAKDOWN]

---

**Quality gates:** All passed.
**Next step:** Generate slide visuals using infographic-builder skill or design tool.
```

## Rules

1. Never start with "I" on the first line.
2. Never use hedge phrases: "I think", "perhaps", "maybe", "in my opinion".
3. Never use vendor energy: "We'd love to", "Feel free to", "Don't hesitate".
4. Never end with "Let's connect" or "Thoughts?" or "DM me" unless it fits the story.
5. If the output sounds like it could have come from any agency, rewrite it.
6. Always anonymise. Never use real client names. Use role/industry descriptors.
7. Numbers must be specific (not "significant improvement" — say "8.4% vs 0.3%").
8. All LinkedIn image assets must have "gtmsignalstudio.com" overlaid at the bottom centre (Signal Orange #f17021, 18px Arial, 20px from bottom edge).
9. Every post is a story. Not an essay. Not a list. Not a lecture. A story with loops.
10. The reader must feel something before they learn something. Emotion first, insight second.
11. Write for enterprise marketing leaders. The post should make them think "this person understands my world" or "I want this person on my team."

**Image generation:** Every post output MUST include a companion stat image. Use `departments/content-media/tools/linkedin_post_image.py` to generate a branded stat image (1200x628) with the key statistic from the post. Include the image path in the output.

**What NOT to post (guardrails):**
- Tool tutorials (junior level content)
- Generic AI hype ("AI is changing everything!")
- Tactical how-tos ("5 ChatGPT prompts for marketers")
- Anything referencing employer processes or internal data
- Anything that looks like side hustle over career
- Content targeting solo founders or small businesses

## Self-Improvement

After each run:
- If the user edits the post, note what they changed and why.
- If a banned word slipped through, add it to a local watchlist.
- If a format consistently gets edited the same way, update the format rules.
- If a hook style consistently outperforms, log it via `/bi-experiment-log`.
- Log improvements in `knowledge/learnings/`.
