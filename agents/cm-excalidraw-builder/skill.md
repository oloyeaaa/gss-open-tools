---
name: excalidraw-builder
description: >
  Use when asked to create a diagram, visual, flowchart, system map, or any
  Excalidraw output. Triggers on: "excalidraw", "diagram of", "draw this",
  "visualise this", "flowchart", "system diagram", "map this out", or /excalidraw.
  Generates valid Excalidraw JSON files for import at excalidraw.com.
  Use for YouTube visuals, blog diagrams, LinkedIn content, internal docs.
---

# Excalidraw Diagram Creator

Generate `.excalidraw` JSON files that **argue visually**, not just display information.

**Setup:** If the user asks you to set up this skill (renderer, dependencies, etc.), see the First-Time Setup section at the bottom of this file.

## Customization

**All colors and brand-specific styles live in one file:** `references/color-palette.md`. Read it before generating any diagram and use it as the single source of truth for all color choices — shape fills, strokes, text colors, evidence artifact backgrounds, everything.

---

## Core Philosophy

**Diagrams should ARGUE, not DISPLAY.**

A diagram isn't formatted text. It's a visual argument that shows relationships, causality, and flow that words alone can't express. The shape should BE the meaning.

**The Isomorphism Test**: If you removed all text, would the structure alone communicate the concept? If not, redesign.

**The Education Test**: Could someone learn something concrete from this diagram, or does it just label boxes? A good diagram teaches — it shows actual formats, real event names, concrete examples.

---

## Depth Assessment (Do This First)

Before designing, determine what level of detail this diagram needs:

### Simple/Conceptual Diagrams
Use abstract shapes when:
- Explaining a mental model or philosophy
- The audience doesn't need technical specifics
- The concept IS the abstraction (e.g., "separation of concerns")

### Comprehensive/Technical Diagrams
Use concrete examples when:
- Diagramming a real system, protocol, or architecture
- The diagram will be used to teach or explain (e.g., YouTube video)
- The audience needs to understand what things actually look like
- You're showing how multiple technologies integrate

**For technical diagrams, you MUST include evidence artifacts** (see below).

---

## Research Mandate (For Technical Diagrams)

**Before drawing anything technical, research the actual specifications.**

If you're diagramming a protocol, API, or framework:
1. Look up the actual JSON/data formats
2. Find the real event names, method names, or API endpoints
3. Understand how the pieces actually connect
4. Use real terminology, not generic placeholders

Bad: "Protocol" → "Frontend"
Good: "AG-UI streams events (RUN_STARTED, STATE_DELTA, A2UI_UPDATE)" → "CopilotKit renders via createA2UIMessageRenderer()"

---

## Evidence Artifacts

Evidence artifacts are concrete examples that prove your diagram is accurate and help viewers learn. Include them in technical diagrams.

**Types of evidence artifacts** (choose what's relevant):

| Artifact Type | When to Use | How to Render |
|---------------|-------------|---------------|
| **Code snippets** | APIs, integrations, implementation details | Dark rectangle + syntax-colored text (see color palette) |
| **Data/JSON examples** | Data formats, schemas, payloads | Dark rectangle + colored text (see color palette) |
| **Event/step sequences** | Protocols, workflows, lifecycles | Timeline pattern (line + dots + labels) |
| **UI mockups** | Showing actual output/results | Nested rectangles mimicking real UI |
| **Real input content** | Showing what goes IN to a system | Rectangle with sample content visible |
| **API/method names** | Real function calls, endpoints | Use actual names from docs, not placeholders |

---

## Multi-Zoom Architecture

Comprehensive diagrams operate at multiple zoom levels simultaneously.

### Level 1: Summary Flow
A simplified overview showing the full pipeline or process at a glance. Often placed at the top or bottom.

### Level 2: Section Boundaries
Labeled regions that group related components. These create visual "rooms" that help viewers understand what belongs together.

### Level 3: Detail Inside Sections
Evidence artifacts, code snippets, and concrete examples within each section. This is where the educational value lives.

**For comprehensive diagrams, aim to include all three levels.**

---

## Platform-Specific Sizing

Adjust based on where the diagram will be used:

**YouTube thumbnails/visuals:**
- Larger text (fontSize: 28-36)
- Fewer elements (max 6-8)
- High contrast — orange on dark or white on dark
- Consider 16:9 framing (~1920x1080 coordinate space)

**Blog posts:**
- Medium text (fontSize: 20-24)
- Standard complexity (up to 12 elements)
- Include labels and annotations

**LinkedIn posts:**
- Square framing (elements within ~1080x1080)
- Large text for mobile readability (fontSize: 24-32)
- Maximum 6-8 elements
- Very high contrast

**Internal documentation:**
- Standard text (fontSize: 16-20)
- Can be more complex (up to 15-20 elements)
- Functional over aesthetic

---

## Container vs. Free-Floating Text

**Not every piece of text needs a shape around it.** Default to free-floating text. Add containers only when they serve a purpose.

| Use a Container When... | Use Free-Floating Text When... |
|------------------------|-------------------------------|
| It's the focal point of a section | It's a label or description |
| It needs visual grouping | It's supporting detail or metadata |
| Arrows need to connect to it | It describes something nearby |
| The shape itself carries meaning | Typography alone creates sufficient hierarchy |
| It represents a distinct "thing" | It's a section title, subtitle, or annotation |

**The container test**: For each boxed element, ask "Would this work as free-floating text?" If yes, remove the container.

---

## Design Process (Do This BEFORE Generating JSON)

### Step 0: Assess Depth Required
- **Simple/Conceptual**: Abstract shapes, labels, relationships
- **Comprehensive/Technical**: Concrete examples, code snippets, real data

**If comprehensive**: Do research first.

### Step 1: Understand Deeply
For each concept, ask:
- What does this concept **DO**?
- What relationships exist between concepts?
- What's the core transformation or flow?
- **What would someone need to SEE to understand this?**

### Step 2: Map Concepts to Patterns
| If the concept... | Use this pattern |
|-------------------|------------------|
| Spawns multiple outputs | **Fan-out** (radial arrows from center) |
| Combines inputs into one | **Convergence** (funnel, arrows merging) |
| Has hierarchy/nesting | **Tree** (lines + free-floating text) |
| Is a sequence of steps | **Timeline** (line + dots + labels) |
| Loops or improves continuously | **Spiral/Cycle** (arrow returning to start) |
| Is an abstract state or context | **Cloud** (overlapping ellipses) |
| Transforms input to output | **Assembly line** (before → process → after) |
| Compares two things | **Side-by-side** (parallel with contrast) |
| Separates into phases | **Gap/Break** (visual separation) |

### Step 3: Ensure Variety
Each major concept must use a different visual pattern. No uniform cards or grids.

### Step 4: Sketch the Flow
Before JSON, mentally trace how the eye moves through the diagram.

### Step 5: Generate JSON
Only now create the Excalidraw elements. **See below for large diagrams.**

### Step 6: Render and Validate (MANDATORY)
After generating the JSON, you MUST run the render-view-fix loop. See the Render and Validate section below.

---

## Large / Comprehensive Diagram Strategy

**For comprehensive or technical diagrams, you MUST build the JSON one section at a time.** Do NOT attempt to generate the entire file in a single pass.

### The Section-by-Section Workflow

**Phase 1: Build each section**
1. Create the base file with the JSON wrapper and the first section of elements.
2. Add one section per edit. Each section gets its own dedicated pass.
3. Use descriptive string IDs (e.g., `"trigger_rect"`, `"arrow_fan_left"`).
4. Namespace seeds by section (section 1 uses 100xxx, section 2 uses 200xxx).
5. Update cross-section bindings as you go.

**Phase 2: Review the whole**
After all sections are in place, check:
- Are cross-section arrows bound correctly on both ends?
- Is the overall spacing balanced?
- Do IDs and bindings all reference elements that actually exist?

**Phase 3: Render and validate**
Run the render-view-fix loop.

---

## Visual Pattern Library

### Fan-Out (One-to-Many)
Central element with arrows radiating to multiple targets.
```
        *
       /
  [] --*
       \
        *
```

### Convergence (Many-to-One)
Multiple inputs merging to single output.

### Tree (Hierarchy)
Parent-child branching with lines + free-floating text (no boxes needed).

### Spiral/Cycle (Continuous Loop)
Elements in sequence with arrow returning to start.

### Cloud (Abstract State)
Overlapping ellipses with varied sizes.

### Assembly Line (Transformation)
Input → Process Box → Output with clear before/after.

### Side-by-Side (Comparison)
Two parallel structures with visual contrast.

### Gap/Break (Separation)
Visual whitespace or barrier between sections.

### Lines as Structure
Use lines (type: `line`, not arrows) as structural elements:
- **Timelines**: Line with small dots at intervals, free-floating labels
- **Tree structures**: Trunk line + branch lines + text labels
- **Dividers**: Thin dashed lines
- **Flow spines**: Central line that elements relate to

---

## Shape Meaning

| Concept Type | Shape | Why |
|--------------|-------|-----|
| Labels, descriptions | **none** (free-floating text) | Typography creates hierarchy |
| Markers on a timeline | small `ellipse` (10-20px) | Visual anchor |
| Start, trigger, input | `ellipse` | Soft, origin-like |
| End, output, result | `ellipse` | Completion, destination |
| Decision, condition | `diamond` | Classic decision symbol |
| Process, action, step | `rectangle` | Contained action |
| Abstract state, context | overlapping `ellipse` | Fuzzy, cloud-like |
| Hierarchy node | lines + text (no boxes) | Structure through lines |

**Rule**: Default to no container. Aim for <30% of text elements inside containers.

---

## Color as Meaning

Every color choice comes from `references/color-palette.md`. Do not invent new colors.

---

## Modern Aesthetics

- `roughness: 0` — Clean, crisp edges (default for professional use)
- `strokeWidth: 2` — Standard for shapes and arrows
- `opacity: 100` — Always, for all elements
- Font family: `3` (monospace/code) for all text

---

## JSON Structure

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "gss-excalidraw-builder",
  "elements": [],
  "appState": {
    "viewBackgroundColor": "transparent",
    "gridSize": null
  },
  "files": {}
}
```

## Element Templates

See `references/element-templates.md` for copy-paste JSON templates. Pull colors from `references/color-palette.md`.

---

## Render and Validate (MANDATORY)

You cannot judge a diagram from JSON alone. After generating the JSON, you MUST render it to PNG, view the image, and fix what you see.

### How to Render

```bash
cd .claude/skills/cm-excalidraw-builder/references && uv run python render_excalidraw.py <path-to-file.excalidraw>
```

This outputs a PNG next to the `.excalidraw` file. Then use the **Read tool** on the PNG to view it.

### The Loop

1. **Render and View** — Run the render script, then Read the PNG.
2. **Audit against your vision** — Does the visual structure match the plan? Is hierarchy correct? Are evidence artifacts readable?
3. **Check for defects** — Text overflow, overlapping elements, misrouted arrows, uneven spacing, unreadable text.
4. **Fix** — Edit the JSON. Widen containers, adjust coordinates, add arrow waypoints.
5. **Re-render** — Run again and view.
6. **Repeat** — Keep cycling until it passes both vision and defect checks. Typically 2-4 iterations.

### When to Stop

- Rendered diagram matches the conceptual design
- No text is clipped, overlapping, or unreadable
- Arrows route cleanly
- Spacing is consistent and composition is balanced

### First-Time Setup

```bash
cd .claude/skills/cm-excalidraw-builder/references
uv sync
uv run playwright install chromium
```

---

## Quality Checklist

### Depth and Evidence (Technical Diagrams)
1. Research done: actual specs, formats, event names looked up
2. Evidence artifacts: code snippets, JSON examples, or real data included
3. Multi-zoom: summary + sections + detail
4. Concrete over abstract: real content, not just labeled boxes

### Conceptual
5. Isomorphism: visual structure mirrors concept behavior
6. Argument: diagram SHOWS something text alone couldn't
7. Variety: each concept uses a different visual pattern
8. No uniform containers

### Container Discipline
9. Minimal containers: <30% of text in boxes
10. Lines as structure where appropriate
11. Typography hierarchy via font size and color

### Structural
12. Every relationship has an arrow or line
13. Clear visual flow path
14. Important elements are larger/more isolated

### Technical
15. `text` contains only readable words
16. `fontFamily: 3`
17. `roughness: 0`
18. `opacity: 100`

### Visual Validation
19. Rendered to PNG and visually inspected
20. No text overflow or overlap
21. Arrows land correctly
22. Balanced composition

---

## Rules

1. Roughness is always 0. Clean architectural lines.
2. Font family is always 3 (code/monospace).
3. Background is always transparent.
4. Text must be accurate. Double-check every label.
5. Maximum 12-15 elements per diagram. If more, suggest splitting.
6. Every element must serve a purpose. No decorative elements.

## Self-Improvement

After each run:
- If JSON fails to import, log the error and fix the template
- If user moves elements after import, note the better positions
- If certain diagram types are requested frequently, create sub-templates
- Log improvements in `knowledge/learnings/`
