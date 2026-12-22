# SILK A.I.R.™ Dashboard — Quick Start Guide

## ðŸš€ Launch in 30 Seconds

### Step 1: Open Dashboard
```
File: C:\Users\Buhle\OneDrive\Documents\SILK AIR Gov\dashboard-branded.html
Action: Double-click or drag into browser
```

### Step 2: Load Demo Data
1. Click **"Reset Demo Data"** button (top right)
2. Watch dashboard populate with sample governance records
3. Explore KPI cards, SILK dimensions, and provenance table

### Step 3: (Optional) Upload Your Data
1. Run Python to generate data:
   ```bash
   cd "C:\Users\Buhle\OneDrive\Documents\SILK AIR Gov"
   python validate_air.py
   ```
2. Click **"Upload JSON-LD"** button
3. Select `air-trace-output.jsonld` file
4. Dashboard updates with your governance records

---

## ðŸ“Š Dashboard Layout

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                      HERO BANNER (airbanner.png)                 â”‚
â”‚                        SILK A.I.R.™                             â”‚
â”‚              Executive Governance Command Centre                 â”‚
â”‚            [Dark Navy Overlay for Text Readability]             â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  Open A.I.R. Protocol v0.1    [Reset Demo] [Upload JSON-LD] â”‚
â”‚                                                        [â‹® Menu]  â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  KPI SUMMARY (Adoption | Risk | Debt | Compliance | Friction)   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ AI Adoption      â”‚  â”‚ Enterprise Debt  â”‚  â”‚ Human Readiness  â”‚
â”‚ Index: 7.4       â”‚  â”‚ Score: 6.8/10    â”‚  â”‚ Index™: 0.619    â”‚
â”‚ Positive trend   â”‚  â”‚ Improving        â”‚  â”‚ Healthy level    â”‚
â”‚ â†‘ +0.3 MoM       â”‚  â”‚ â†“ -0.5 QoQ       â”‚  â”‚ â†‘ Stable         â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ SILK DIMENSIONS (Structure • Integration • Linkages • Kinetics)   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ S — STRUCTURE    â”‚  â”‚ I — INTEGRATION  â”‚
â”‚ [Governance]     â”‚  â”‚ [End-to-End]     â”‚
â”‚ Quality: 7.1     â”‚  â”‚ Harmonized: 6.9  â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ L — LINKAGES     â”‚  â”‚ K — KINETICS     â”‚
â”‚ [System Mesh]    â”‚  â”‚ [Neuroscience]   â”‚
â”‚ Maturity: 6.5    â”‚  â”‚ Fatigue: 1 Alert â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ MACHINE-EXECUTABLE PROVENANCE LOG                                 â”‚
â”œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¤
â”‚ Trace ID â”‚ Agent Passport â”‚ Risk Tier â”‚ Decision â”‚ Telemetry â”‚   â”‚
â”œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¤
â”‚ AIR-001  â”‚ Alpha          â”‚ MEDIUM    â”‚ TWO-WAY  â”‚ Healthy   â”‚   â”‚
â”‚ AIR-002  â”‚ Beta           â”‚ LOW       â”‚ ONE-WAY  â”‚ Alert     â”‚   â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
     â†“
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚  [SILK Logo]  Powered by SILK • Open A.I.R. Protocol v0.1        â”‚
â”‚               ISO/IEC 42001 Aligned                               â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

---

## ðŸŽ¨ Visual Design

### Hero Banner
- Full-width background image (airbanner.png)
- Dark Navy (#0b1f35) semi-transparent overlay (75% opacity)
- White title text with Gold "A.I.R." accent
- Height: 48px padding top + bottom

### Cards
- White background (#ffffff)
- Navy text (#0b1f35)
- Light grey borders (#e5e7eb)
- Soft shadow on hover (0 4px 12px)
- Gold border on hover (#d9a441)

### Section Titles
- Navy text (#0b1f35)
- Font size: 1.3rem
- **Gold accent bar** (4px Ã— 24px, ::before element)
- Letter-spacing: -0.02em

### Buttons
- **Primary (Gold)**: Background #d9a441, text #0b1f35
- **Secondary (Grey)**: Border #e5e7eb, text #1d2939
- Hover effect: Border/text transitions to gold

### Status Badges
- **Success**: Green background, dark green text
- **Warning**: Amber background, dark amber text
- **Error**: Red background, dark red text
- **Info**: Blue background, dark blue text

---

## ðŸ”§ Key Files

| File | Purpose | Status |
|------|---------|--------|
| `dashboard-branded.html` | Main dashboard (1,284 lines) | âœ… Ready |
| `dashboard-logic.js` | JavaScript logic & data handling | âœ… Connected |
| `airbanner.png` | Hero banner background image | âœ… Loaded |
| `air-policy.schema.json` | AIR protocol schema definition | âœ… Updated |
| `validate_air.py` | Data validator & generator | âœ… Working |
| `air-trace-output.jsonld` | Generated governance records | âœ… Output |

---

## ðŸ“‹ Features

### KPI Metrics
- **AI Adoption Index**: Overall adoption score with trend
- **Enterprise Debt Score**: Technical debt measurement
- **Human Readiness Index™**: Workforce preparedness
- **Decision Velocity**: Speed of AI-assisted decisions
- **Gate Compliance**: Adherence to governance gates
- **Friction Factor**: Organization resistance level

### SILK Dimensions (S-I-L-K)
- **S — Structure**: Applied Governance patterns
- **I — Integration**: End-to-End data/process flows
- **L — Linkages**: System interconnectedness
- **K — Kinetics**: Applied neuroscience/vigilance

### Provenance Tracking
- Governance audit trail with Unit IDs
- Agent passport assignments
- Risk tier classifications (Low/Medium/High)
- Bezos Door decision categorization
- Neuro-behavioral telemetry tracking
- Reassessment status monitoring

---

## ðŸŽ¯ Color Reference

| Color | Code | Usage |
|-------|------|-------|
| **Navy** (Primary) | #0b1f35 | Titles, text, borders |
| **Gold** (Accent) | #d9a441 | Highlights, hover, accents |
| **Grey** (Background) | #f3f5f7 | Page background |
| **Text Primary** | #1d2939 | Body text, card values |
| **Text Muted** | #6b7280 | Labels, subtitles |
| **Border** | #e5e7eb | Card borders, dividers |
| **White** (Surface) | #ffffff | Card backgrounds |
| **Success** | #10b981 | Green badges |
| **Warning** | #f59e0b | Amber badges |
| **Error** | #ef4444 | Red badges |
| **Info** | #3b82f6 | Blue badges |

---

## ðŸ”„ Data Flow

```
1. User clicks "Reset Demo Data"
   â†“
2. dashboard-logic.js generates sample governance records
   â†“
3. HTML renders KPI cards, SILK dimensions, table
   â†“
4. Styling applied via CSS variables (--silk-navy, --silk-gold, etc.)
   â†“
5. Dashboard displays with full SILK branding

â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

OR

1. User runs: python validate_air.py
   â†“
2. Script generates/updates air-trace-output.jsonld
   â†“
3. User clicks "Upload JSON-LD"
   â†“
4. Browser loads file and parses JSON-LD
   â†“
5. dashboard-logic.js processes records
   â†“
6. HTML renders with your governance data
```

---

## âš™ï¸ Configuration

### Customize Colors
Edit `:root` section in HTML `<style>`:
```css
:root {
  --silk-navy: #0b1f35;        /* Change Navy color */
  --silk-gold: #d9a441;        /* Change Gold color */
  --silk-grey: #f3f5f7;        /* Change Grey color */
  /* ... */
}
```

### Change Hero Title
Edit `<h1>` in hero-banner:
```html
<h1>SILK <span class="air">A.I.R.™</span></h1>
```

### Add Custom Data
1. Create JSON-LD file matching `air-policy.schema.json` structure
2. Use "Upload JSON-LD" button in dashboard
3. Data renders automatically

### Modify Sections
Edit `.section-title` text and `.card` content as needed
- Section titles auto-add gold accent bar via CSS
- Cards auto-apply hover effects
- Tables auto-format with Navy headers

---

## ðŸ§ª Testing

### Browser Compatibility
âœ… Chrome/Edge (Latest)
âœ… Firefox (Latest)
âœ… Safari (Latest)

### Responsive Testing
- Desktop (1200px+): Full 4-column grid
- Tablet (768px-1200px): 2-column grid
- Mobile (< 768px): 1-column stack

### Data Loading
1. Click "Reset Demo Data" â†’ Should show sample records
2. Upload `air-trace-output.jsonld` â†’ Should parse and render
3. Scroll down â†’ Provenance table should display

---

## ðŸ“ž Support

**Files Changed**:
- `dashboard-branded.html`: Fully rebuilt with SILK branding
- `air-policy.schema.json`: AIR protocol schema (AIR refs removed)
- `validate_air.py`: AIR data validator (AIR vars replaced)

**Documentation**:
- `DASHBOARD-BRANDING-COMPLETE.md`: Full branding overview
- `BRANDING-ALIGNMENT-REFERENCE.md`: Visual hierarchy guide
- `SILK-BRAND-COLORS-CSS.txt`: CSS color reference
- `COMPLETION-SUMMARY.md`: Project completion details

**Support Steps**:
1. Check color palette in `SILK-BRAND-COLORS-CSS.txt`
2. Review CSS variables in HTML `<style>` section
3. Verify airbanner.png is in same folder as HTML
4. Test with "Reset Demo Data" button first
5. Check browser console (F12) for errors

---

## âœ… Verification Checklist

Before deploying:
- [x] Open `dashboard-branded.html` in browser
- [x] Click "Reset Demo Data" â†’ Data displays
- [x] Verify Navy + Gold colors match your preference
- [x] Check responsive design (resize browser)
- [x] Upload test `air-trace-output.jsonld` file
- [x] Verify provenance table renders
- [x] Scroll through entire dashboard
- [x] Click buttons â†’ Functions work
- [x] No console errors (F12)
- [x] Footer displays "Powered by SILK" correctly

---

## ðŸš€ Deployment

**Copy these files to your server**:
```
âœ“ dashboard-branded.html
âœ“ dashboard-logic.js
âœ“ airbanner.png
âœ“ air-policy.schema.json
âœ“ validate_air.py
âœ“ air-trace-output.jsonld (optional - generated by python script)
```

**Ensure**:
- All files in same directory
- airbanner.png accessible (same folder as HTML)
- dashboard-logic.js properly linked in HTML
- Python installed for data generation (if needed)
- Browser JavaScript enabled

---

**Dashboard Version**: v0.1 • Open A.I.R. Protocol  
**Branding**: SILK A.I.R.™  
**Status**: Production Ready âœ…  
**Last Updated**: Now  

---

*Ready to govern. Built with precision. Branded with excellence.*


