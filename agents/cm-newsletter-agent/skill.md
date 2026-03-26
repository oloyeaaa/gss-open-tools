---
name: newsletter-agent
description: >
  Run the full newsletter pipeline: research, write, generate header image,
  format for Beehiiv, and save outputs locally. Triggers on: "run newsletter",
  "publish newsletter", "newsletter pipeline", "newsletter agent",
  "this week's newsletter", or /newsletter-agent.
  Orchestrates newsletter-creator and infographic-builder skills with Perplexity
  research and Beehiiv HTML formatting.
---

# Newsletter Agent Launcher

## Goal

Launch the full newsletter production pipeline by loading and executing the newsletter-agent and newsletter-routine.

## Required Context

Load these files in order:
1. `agents/newsletter/agent.md` — Agent definition (scope, process, quality gates)
2. `agents/newsletter/routine.md` — Step-by-step execution process
3. `config/settings.json` — Current issue number and configuration

## Instructions

When this skill is triggered:

1. Read `agents/newsletter/agent.md` for the full agent definition
2. Read `agents/newsletter/routine.md` for the step-by-step process
3. Follow the routine steps exactly as defined:
   - Step 1: Validate inputs (topic required, load issue number)
   - Step 2: Research via `departments/research-intelligence/tools/perplexity_research.py` (Perplexity Sonar API)
   - Step 3: Write newsletter via newsletter-creator skill
   - Step 4: Generate header image via infographic-builder skill
   - Step 5: Generate newsletter thumbnail (1200x400, branded, Pillow)
   - Step 5b: Generate companion LinkedIn post (teaser, under 1,300 chars, drives to newsletter)
   - Step 6: Format to HTML via `agents/newsletter/tools/markdown_to_html.py`
   - Step 7: Present draft for human review
   - Step 8: Save outputs to `outputs/`
   - Step 9: Upload to Google Drive via `departments/product-engineering/tools/google_drive_upload.py`
   - Step 10: Log execution

Do NOT duplicate the agent or routine logic in this file. This is a launcher only.

## Content Funnel Rule

Newsletter CTAs link to website resources (scorecard, playbook, research). Occasionally to /ai-visibility-audit. Never to Calendly directly. No price in CTAs.

## Rules

1. Always load the agent and routine files before executing
2. Never skip the human review step (Step 6)
3. If any API key is missing, inform the user which key is needed and where to set it (config/.env)
4. If the Perplexity API fails, ask the user to provide research manually — do not block the entire pipeline
5. If image generation fails, proceed without the header image — log the failure
6. Save all outputs before logging execution
7. Increment the issue number in config/settings.json after successful completion
8. Every newsletter must have a header image. Companion LinkedIn articles must have a featured image.
