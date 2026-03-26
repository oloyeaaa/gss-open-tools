---
name: youtube-agent
description: >
  Run the full YouTube video production pipeline: research (if needed), write script,
  generate Excalidraw diagram, generate thumbnail, write metadata, and save outputs locally.
  Triggers on: "run youtube", "youtube pipeline", "youtube agent", "create a youtube video",
  "youtube script", or /youtube-agent. Orchestrates youtube-scriptwriter, excalidraw-builder,
  and infographic-builder skills with optional Perplexity research.
---

# YouTube Agent — Pipeline Launcher

## What This Skill Does

This skill launches the full YouTube video production pipeline. It is the orchestrator — it does not write the script itself.

## When This Skill Fires

- User says: "run youtube", "youtube pipeline", "youtube agent", "create a youtube video", "youtube script"
- User invokes: /youtube-agent
- Signal registry routes: youtube-publish signal

## What It Loads

1. `agents/youtube/agent.md` — Agent scope, process, quality gates
2. `agents/youtube/routine.md` — Step-by-step execution with tools and error handling
3. `.claude/skills/cm-youtube-scriptwriter/skill.md` — Script writing expertise
4. `.claude/skills/cm-infographic-builder/skill.md` — Thumbnail generation
5. `.claude/skills/cm-excalidraw-builder/skill.md` — Diagram generation (16:9 walkthrough)
6. `knowledge/voice-guide.md` — Voice standards
7. `knowledge/signal-types.md` — Topic classification
8. `knowledge/self-learning-protocol.md` — Post-execution learning rules

## Pipeline Summary

1. Validate inputs (topic required, classify input mode)
2. Research via Perplexity (conditional — skip for repurposed blog posts)
3. Write script via youtube-scriptwriter skill (hook, body, diagram brief, metadata)
4. Generate Excalidraw diagram (16:9, 1920x1080) + thumbnail (1280x720 via fal.ai)
5. Write YouTube metadata (title, description with timestamps, tags)
6. Present for human review
7. Save outputs to `departments/content-media/youtube/YYYY-MM-DD-slug/` + update index + log execution

## Execution

After loading the files above, follow the routine in `agents/youtube/routine.md` step by step. Do not skip steps. Do not proceed past Step 6 without human approval.
