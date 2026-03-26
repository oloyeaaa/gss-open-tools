---
name: website-agent
description: >
  Manage content for the GTM Signal Studio website (gtmsignalstudio.com). Write blog posts,
  update page copy, and run SEO audits.
  Triggers on: "website content", "update website", "website blog",
  "seo audit", "website agent", or /website-agent.
---

# Website Agent Launcher

This skill launches the website content pipeline for gtmsignalstudio.com.

## Website Location

The website lives at `C:\Users\Oloye\OneDrive\gtmsignalstudio-web\` — a custom Next.js site deployed on Vercel with Supabase as the database/blog storage backend.

- **GitHub:** oloyeaaa/gtmsignalstudio-web
- **Stack:** Next.js + Supabase + Vercel
- **Design system:** `section-dark`/`section-light`/`section-white` alternating sections. Colors: navy #07202b, orange #f17021, cream #f8f7f4. Fonts: Montserrat (heading/body), Roboto Mono (mono).

## When Invoked

1. Load `departments/product-engineering/agents/website/agent.md` — Agent definition, scope, quality gates (if exists)
2. Load `departments/product-engineering/agents/website/routine.md` — Step-by-step execution process (if exists)
3. Load `knowledge/ecosystem-map.md` — GSS brand context
4. Load `knowledge/voice-guide.md` — Voice and tone
5. Execute the routine steps in order

## Required Input

Ask the user for:
- task_type: `blog_publish` | `page_update` | `seo_audit`
- topic: What to write or update

## Current Page Structure

- `/` — Homepage
- `/about` — About page
- `/blog` — Blog listing (6 posts/page, server-side pagination via `?page=N`)
- `/blog/[slug]` — Individual blog posts (stored in Supabase)
- `/ai-visibility` — AI Visibility overview
- `/ai-visibility-audit` — AI Visibility Audit offer (£297)
- `/research` — Research and data
- `/resources/ai-visibility-playbook` — Gated lead magnet (Beehiiv gate)
- `/work-with-me` — Single offer: AI Visibility Audit £297

## Blog Publishing

Use the publish script to add new blog posts:
```
node scripts/publish-post.js --markdown FILE --image IMG --slug SLUG
```
This publishes to Supabase + Airtable. Meta descriptions need `**Option A:**` format.

## Key Components

- **PageHeader** (`src/components/PageHeader.tsx`) — Dark hero section with tagline, title, subtitle, optional stats, breadcrumb, centered mode. Required for ALL new pages.
- **EmailGate** — Beehiiv newsletter gate with source tracking
- **AiVisibilityScorecard** — Interactive scorecard component
- **AuthorCard**, **BlogContent**, **BlogCTA** — Blog-specific components

## Key Rules

1. All new pages MUST use the PageHeader component
2. Voice follows GTM Signal Studio tone (clinical, architectural, high-status, enterprise practitioner)
3. Never modify design, CSS, forms, analytics, or media without explicit request
4. Always present content for human review before saving
5. Follow self-learning protocol after every execution
6. Every new page.tsx must include a metadata export with title, description, and keywords. The primary keyword must appear in the meta title (ideally first 3 words) and meta description. Client components that cannot export metadata must use a layout.tsx wrapper.
7. Never use raw img tags. Always use next/image for lazy loading, CDN optimization, and format negotiation.
8. Every API route must include: rate limiting, origin validation (CSRF), proper input validation with try/catch on body parsing.
9. Security headers are configured in next.config.ts (CSP, HSTS, X-Frame-Options, X-Content-Type-Options, XSS Protection, Referrer-Policy, Permissions-Policy). Do not remove or weaken them.
10. Target audience is enterprise marketing leaders — never use "B2B founders" language.
