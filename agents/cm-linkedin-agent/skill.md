---
name: linkedin-agent
description: >
  Run the full LinkedIn post pipeline: research (if needed), write, generate companion
  image, and save outputs locally. Triggers on: "run linkedin", "linkedin pipeline",
  "linkedin agent", "create a linkedin post", or /linkedin-agent. Orchestrates
  linkedin-creator and infographic-builder skills with optional Perplexity research.
---

# LinkedIn Agent — Pipeline Launcher

## What This Skill Does

This skill launches the full LinkedIn post production pipeline. It is the orchestrator — it does not write the post itself.

## When This Skill Fires

- User says: "run linkedin", "linkedin pipeline", "linkedin agent", "create a linkedin post"
- User invokes: /linkedin-agent
- Signal registry routes: linkedin-publish signal

## What It Loads

1. `agents/linkedin/agent.md` — Agent scope, process, quality gates
2. `agents/linkedin/routine.md` — Step-by-step execution with tools and error handling
3. `.claude/skills/cm-linkedin-creator/skill.md` — LinkedIn writing expertise
4. `.claude/skills/cm-infographic-builder/skill.md` — Image generation (if image requested)
5. `knowledge/voice-guide.md` — Voice standards
6. `departments/content-media/references/linkedin-formats.md` — 6 post format structures
7. `knowledge/signal-types.md` — Topic classification

## Pipeline Summary

1. Validate inputs (topic required)
2. Research via Perplexity (conditional — skip for opinion/observation posts)
3. Write post via linkedin-creator skill (format selection, hook, body, quality gates)
4. Generate companion image via infographic-builder (1080x1080, conditional). For stat-based images, prefer `departments/content-media/tools/linkedin_post_image.py` (1200x628, branded).
5. Present for human review
6. Save outputs to outputs/
7. Log execution
8. Every LinkedIn post should have a companion image. Use the linkedin_post_image.py tool to generate stat-based images.

## Content Funnel Rule

Post comment links go to website (blog, research, resources, scorecard, playbook) or newsletter only. Never to Calendly or offer page. Never include price.

## Execution

When invoked with companion_for='newsletter' or companion_for='blog', generate a teaser post that drives traffic to the newsletter/blog post instead of a standalone topic post.

After loading the files above, follow the routine in `agents/linkedin/routine.md` step by step. Do not skip steps. Do not proceed past Step 5 without human approval.
