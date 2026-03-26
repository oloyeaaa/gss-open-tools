---
skill-name: linkedin-signal-report-pdf
version: 1.0.0
description: Generate a professional PDF report from the most recent LinkedIn signal scan (single or batch). Produces a branded, client-ready PDF with signal scores, outreach messages, and prioritization dashboard.
user-invocable: true
trigger: /linkedin-signal-report-pdf
---

# LinkedIn Signal Report PDF Generator

Generate a professional PDF from the most recent LinkedIn signal scan.

## Step 1: Find the Latest Report

Search in `outputs/` for files matching:
- `linkedin-signal-*.md` (single scan)
- `linkedin-signals-batch-*.md` (batch scan)

Use the most recent one. If none exist, tell the user to run `/linkedin-signal` or `/linkedin-signals-batch` first.

## Step 2: Detect Report Type

- **Single scan:** One target with 6 signal categories and one outreach message
- **Batch scan:** Multiple targets with priority dashboard and top 3 messages

## Step 3: Generate PDF

Use Python with `reportlab`. Install if needed: `pip install reportlab`

### For Single Scan Reports:

**Page 1: Cover**
- Title: "LinkedIn Signal Report"
- Target name and company (large)
- Outreach Readiness Score with color indicator
- Readiness level badge (Fire/Hot/Warm/Cool/Cold)
- Scan date

**Page 2: Signal Breakdown**
- 6-row signal table with category, status (Hot/Warm/Cold), and summary
- Color coding: Hot = green, Warm = yellow, Cold = gray
- Strongest signal highlighted

**Page 3: Recommended Outreach**
- The generated message in a styled box
- Signal it's based on
- Timing recommendation
- Follow-up suggestions (touch 2 and 3 timing)

### For Batch Scan Reports:

**Page 1: Cover**
- Title: "LinkedIn Signal Batch Report"
- Number of targets scanned
- Date
- Summary: X in Tier 1, X in Tier 2, X in Tier 3, X in Tier 4

**Page 2: Priority Dashboard**
- Full ranked table: Name, Company, Score, Readiness Level, Strongest Signal
- Color-coded rows by tier

**Page 3-4: Top 3 Outreach Messages**
- Each message with:
  - Target name and company
  - Score and readiness level
  - Signal referenced
  - Generated message
  - Timing recommendation

**Page 5: Individual Signal Breakdowns**
- Condensed signal summary per target (table format)

### Design Specs
- **Font:** Helvetica
- **Primary color:** #1a1a2e (dark navy)
- **Accent color:** #e67e22 (Signal Orange)
- **Score colors:** Fire/Hot = #27ae60, Warm = #f39c12, Cool = #3498db, Cold = #95a5a6
- **Page size:** Letter
- **Margins:** 1 inch
- **Header:** Target name(s) + "LinkedIn Signal Report"
- **Footer:** Page numbers + scan date

## Step 4: Save and Report

Save to: `outputs/linkedin-signal-[name-or-batch]-[date].pdf`

Display:
```
PDF report generated successfully!
Saved to: outputs/linkedin-signal-[name]-[date].pdf

Report includes:
- Signal scan across 6 categories
- Outreach readiness score
- Personalized outreach message(s)
- Timing recommendations

Ready to use.
```
