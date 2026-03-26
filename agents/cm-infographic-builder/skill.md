---
name: infographic-builder
description: >
  Use when asked to create an infographic, branded image, or visual asset.
  Triggers on: "infographic about", "create an infographic", "visual for",
  "branded image", "generate an image", or /infographic.
  Generates AI images using fal.ai (Nano Banana model) and programmatically
  overlays the GSS logo. Output saved to outputs/ folder as PNG.
---

# Infographic Builder Skill

## Goal

Generate a branded infographic image using fal.ai's Nano Banana model, then programmatically composite the GSS logo onto the top-left corner. Output: 1:1 PNG saved to the outputs/ folder.

## Required Context

Before executing, load:
1. `brands/gss/brand_assets/brand-guidelines.md` — Colours, typography, visual rules
2. `brands/gss/brand_assets/gss-logo.png` — The logo file for overlay

## Step 1: Understand the Request

Clarify what the infographic should communicate:
1. What is the topic or concept?
2. What key message should be immediately visible?
3. What data points or text elements should appear?

If the user gives a topic only (e.g., "infographic about signal detection"), plan the visual concept yourself using the topic and GTM Signal Studio domain knowledge.

## Step 2: Plan the Visual

Before generating any image, define:

1. **Primary message:** The one thing a viewer sees first (large text or visual)
2. **Supporting elements:** 3-5 secondary points or data
3. **Layout type:** Vertical stack, grid, radial, comparison, flow
4. **Text elements:** List every word that should appear in the image

Visual rules:
- Dark background (#07202b) with subtle noise/grain texture
- Orange accents (#f17021) for emphasis elements
- White text (#ffffff) for readability
- High contrast, minimal design
- No decorative flourishes
- No stock photo aesthetic
- Clean, architectural feel

## Step 3: Construct the fal.ai Prompt

Build the image generation prompt following this structure:

```
[LAYOUT DESCRIPTION]. [BACKGROUND: Dark navy #07202b with subtle noise texture].
[PRIMARY ELEMENT: Large text or visual in white or orange].
[SECONDARY ELEMENTS: Supporting text or data points].
[STYLE: Clinical, architectural, minimal, high contrast, professional].
[CONSTRAINTS: No gradients except brand gradient, no drop shadows, no 3D effects,
no stock photo aesthetic, no decorative elements].
[FORMAT: Square 1:1 aspect ratio, 1024x1024px].
```

Example prompt:
```
Educational infographic about email deliverability on dark navy background (#07202b)
with subtle noise grain texture. Large bold white text "DOMAIN BURN" centered at top.
Below: 5 horizontal sections each with an orange (#f17021) number icon and white text
describing a stage of domain reputation degradation. Clean divider lines between sections.
Minimal, architectural design. High whitespace. No decorative elements. No gradients.
No 3D effects. Square 1:1 aspect ratio.
```

### Prompt Rules

Always include in every prompt:
- Background colour: `dark navy #07202b`
- Text colour: `white` or `orange #f17021`
- Style keywords: `clinical, architectural, minimal, high contrast`
- Anti-patterns: `no gradients, no drop shadows, no stock photos, no decorative elements`
- Aspect ratio: `square 1:1`
- Texture: `subtle noise grain texture`

## Step 4: Generate the Image

Make the API call to fal.ai using the Nano Banana model.

API reference (hardcoded to avoid web searches):

```
Endpoint: https://fal.run/fal-ai/nano-banana
Method: POST
Headers:
  Authorization: Key {FAL_API_KEY}
  Content-Type: application/json
Body:
  {
    "prompt": "[your constructed prompt]",
    "image_size": "square",
    "num_images": 1
  }
```

The API key is stored in config/.env as FAL_API_KEY.

Use the script-writer skill or run `tools/generate_infographic.py` if it exists.

If the tool does not exist yet, create it using the script-writer skill with these specs:
- Input: prompt string
- Process: POST to fal.ai API
- Output: Save image to specified output path
- Error handling: API errors, auth failures, rate limits

## Step 5: Overlay the Logo

After the image is generated, programmatically composite the GSS logo.

Use `scripts/overlay_logo.py` (bundled with this skill).

Logo placement rules:
- Position: Top-left corner
- Padding: 40px from top edge, 40px from left edge
- Size: 80px diameter (the logo is circular)
- Opacity: 100% (fully opaque)
- The logo has its own dark background circle — it should overlay cleanly
- No additional background or border around the logo

If `scripts/overlay_logo.py` does not exist, create it:

```python
"""
Tool: overlay_logo
Purpose: Composite GSS logo onto generated infographic
Inputs: base_image_path, logo_path, output_path
Outputs: PNG with logo overlaid
Dependencies: Pillow
"""

from PIL import Image
import sys


def overlay_logo(
    base_image_path: str,
    logo_path: str,
    output_path: str,
    logo_size: int = 80,
    padding_top: int = 40,
    padding_left: int = 40
) -> dict:
    try:
        base = Image.open(base_image_path).convert("RGBA")
        logo = Image.open(logo_path).convert("RGBA")

        # Resize logo
        logo = logo.resize((logo_size, logo_size), Image.LANCZOS)

        # Create composite
        position = (padding_left, padding_top)
        base.paste(logo, position, logo)

        # Save
        base.save(output_path, "PNG")
        print(f"[TOOL: overlay_logo] Saved to {output_path}")

        return {"success": True, "data": output_path, "error": None}

    except Exception as e:
        print(f"[TOOL: overlay_logo] Error: {str(e)}")
        return {"success": False, "data": None, "error": str(e)}


if __name__ == "__main__":
    if len(sys.argv) >= 4:
        result = overlay_logo(sys.argv[1], sys.argv[2], sys.argv[3])
        print(result)
    else:
        print("Usage: python overlay_logo.py <base_image> <logo> <output>")
```

## Step 6: Save Output

Save the final composited image to the outputs/ folder.

Naming convention: `gss-infographic-[topic-slug]-[date].png`

Example: `gss-infographic-domain-burn-2026-03-02.png`

## Step 7: Quality Gates

**Gate 1 — Brand Check:**
- [ ] Dark navy background (#07202b) used
- [ ] Orange (#f17021) used for accents only (not dominant)
- [ ] White text readable against background
- [ ] No forbidden visual elements (glossy, 3D, stock photo, drop shadows)

**Gate 2 — Logo Check:**
- [ ] GSS logo visible in top-left corner
- [ ] Logo is 80px, 40px from edges
- [ ] Logo is not distorted or cropped
- [ ] Logo overlays cleanly (no white box behind it)

**Gate 3 — Content Check:**
- [ ] Primary message is immediately readable
- [ ] Text in the image is accurate (check every word)
- [ ] Layout is clean and uncluttered
- [ ] Aspect ratio is 1:1

**Gate 4 — File Check:**
- [ ] Saved as PNG
- [ ] Saved to outputs/ folder
- [ ] File naming follows convention

## Step 8: Output

```markdown
## Infographic: [Topic]

**File:** outputs/gss-infographic-[slug]-[date].png
**Dimensions:** 1024x1024px
**Logo:** Overlaid, top-left

**Prompt used:**
[The exact prompt sent to fal.ai]

**Quality gates:** All passed.
```

## Rules

1. Always 1:1 aspect ratio. No exceptions.
2. Logo always top-left. 80px. 40px padding. Always.
3. Programmatic overlay — never rely on the AI model to generate the logo.
4. If text in the generated image is illegible or misspelled, regenerate.
5. Save to outputs/ folder with proper naming convention.
6. Never use glossy, 3D, gradient (except brand gradient), or decorative styles.

## Self-Improvement

After each run:
- If fal.ai API endpoints change, update the hardcoded reference in Step 4
- If certain prompt patterns produce better results, log them as templates
- If logo overlay has positioning issues on certain images, adjust defaults
- Log improvements in `knowledge/learnings/`
