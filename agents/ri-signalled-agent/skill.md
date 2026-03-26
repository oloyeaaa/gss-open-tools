---
name: signalled-agent
description: >
  Run the SignalLed lead qualification pipeline: fetch signals from Signalbase API,
  research via Exa, qualify against ICP, enrich emails via Hunter.io, push to Airtable.
  Triggers on: "run signalled", "signalled pipeline", "signalled agent",
  "run funding signals", "find leads", "find hiring signals", or /signalled-agent.
  Wraps the existing TypeScript workflow and feeds content-worthy findings back
  into the GSS content ecosystem.
---

> **DEPRECATED (2026-03-25):** This skill depends on Signalbase, Exa, and Hunter.io (all cancelled or free-tier only). The old ICP (B2B service companies with hiring/funding signals) is archived. Use manual Google Maps prospecting for ICP 2 or LinkedIn research for ICP 1 instead. See departments/sales-outreach/templates/daily-outreach-playbook.md.

# SignalLed Agent Launcher

This skill launches the full SignalLed pipeline. It does not write content — it orchestrates lead qualification and deposits findings for content agents.

## When Invoked

1. Load `departments/research-intelligence/agents/signalled/agent.md` — Agent definition, scope, quality gates
2. Load `departments/research-intelligence/agents/signalled/routine.md` — Step-by-step execution process
3. Load `knowledge/ecosystem-map.md` — GSS brand context
4. Load `knowledge/self-learning-protocol.md` — Post-execution improvement rules
5. Execute the routine steps in order
6. Log execution and improvements

## Required Input

Ask the user for signal_type if not provided:
- `funding` — UK Series A/B companies (last 14 days)
- `hiring` — Companies hiring SDRs/VP Sales
- `new-founder` — Not yet implemented

## Key Rules

1. Never modify the TypeScript source code — only orchestrate it
2. Always present results for human review before marking complete
3. Always check for content-worthy patterns and log them
4. If the pipeline fails, diagnose the error (API keys, node_modules, network)
5. Follow self-learning protocol after every execution
