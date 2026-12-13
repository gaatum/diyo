# Visual design: "Clay, not flame"

The visual system for every Diyo screen. `docs/DESIGN.md` covers the architecture; this file covers how Diyo looks and why. If `app/static/style.css` and this file disagree, this file wins: fix the CSS, or change this file on purpose and note it in the changelog.

## Context

- **What it is:** a small web app for a sensitive public service, used mostly on phones, often on slow connections.
- **Who uses it:** families searching for someone after the 2026 Rasuwa flood, many of them grieving, some reading Nepali, Tamil or Telugu before English. Also volunteers checking photographed lists on a phone.
- **The one outcome:** a family finds a possible match and knows where to go and confirm it in person.
- **Adjectives:** calm, trustworthy, warm, dignified, plain-spoken.
- **Essence (3 words):** clay, paper, lamplight.
- **What it must never feel like:** festive, flashy, "techy", or cheap. Diwali red-and-gold is the obvious diya palette, and it is wrong here. The users are not celebrating.

How each adjective becomes a visual choice:

| Adjective | Visual choice |
|---|---|
| Calm | Low-chroma paper and soot neutrals cover 90% of every screen. Nothing animates except a short fade. |
| Trustworthy | Borders, not shadows. One column. Labels above fields. No decoration that doesn't carry information. |
| Warm | Every neutral is tinted toward clay (hue 50 to 80), never a cold grey. |
| Dignified | A serif display face with Indic roots for titles and for people's names as written. |
| Plain-spoken | Strength of a match is always written in words, with color only as a second signal. |

## Aesthetic

- **Direction:** Clay, not flame. The colors come from the diya's fired clay, the soot it leaves, ochre pigment and handmade lokta paper. Its festival flame is not the source.
- **Defining rule:** gold means light, and light means hope. Lamp gold appears only where a possible match is shown, plus the small flame in the logo and the one large lamp in the landing hero, whose light is the brand's single glow.
- **Signature move: "the lamp is lit only for a match."** A possible-match card has a gold rule along its top edge and a small flame beside its band label. A strong match also gets a warm glow-tinted background. Nothing else on the site is gold, so a match is the only warm light on the page. The flame never flickers or animates: grief is not the moment for effects.
- **Second detail: the slip.** The revealed one-row crop sits in a frame with dashed top and bottom edges, like a strip cut from the posted list. It is a reminder that the record came from a real sheet of paper.
- **Brand mark:** a simple clay diya: a terracotta bowl with a small gold flame (`app/static/favicon.svg`, and inline in each page header).

## Typography

Both families cover all four scripts the app shows (Latin, Devanagari, Tamil, Telugu), so a name written "செல்வம்" or "सीता श्रेष्ठ" gets the same care as "Sita Shrestha". That cross-script consistency is the product's core idea, made visible.

- **Display: Tiro** (Tiro Devanagari Hindi for Latin and Devanagari, Tiro Tamil, Tiro Telugu), by Tiro Typeworks, SIL OFL 1.1. Weight 400 only. Used for page titles, the brand, and listed names in the reveal.
- **Body and UI: Anek** (Anek Latin, Anek Devanagari, Anek Tamil, Anek Telugu), by Ek Type, SIL OFL 1.1, variable weight 100 to 800. Used at 400, 500 and 650.
- **Self-hosted** in `app/static/fonts/` (woff2, with OFL texts). Not loaded from the Google Fonts CDN: a privacy-first tool should not send every visitor's address to a third party. Each script is a separate `@font-face` with a `unicode-range`, so a phone downloads Telugu glyphs only when a page shows Telugu text.
- **Fallbacks:** Noto Sans (and its Devanagari, Tamil, Telugu versions), Nirmala UI, then system sans.
- **Scale:** ratio 1.2 (minor third), base 17px (1.0625rem).

| Step | Size | Line height | Face | Use |
|---|---|---|---|---|
| hero | clamp(2.3rem, 4.8vw, 3.7rem) | 1.06 | Tiro | Landing title only |
| section | clamp(1.8rem, 3vw, 2.4rem) | 1.15 | Tiro | Landing section titles |
| figure | clamp(2.2rem, 4vw, 3.2rem) | 1.05 | Tiro | The three figures in "After the headlines" |
| h1 | 1.84rem (29px) | 1.2 | Tiro | Page titles |
| h2 | 1.53rem (24px) | 1.25 | Tiro | Sections, result count |
| h3 | 1.28rem (20px) | 1.3 | Anek 650 | Card titles ("Confidence 86%") |
| body | 1.0625rem (17px) | 1.6 | Anek 400 | Text, inputs |
| small | 0.9rem (15px) | 1.5 | Anek 400 | Hints, meta |

- **Measure:** at most about 68 characters per line (`max-width: 42rem` column).
- **Numbers:** `font-variant-numeric: tabular-nums` on confidence figures, counts and the progress text.

## Color

- **Strategy:** a warm neutral base from clay and paper, one brand color (terracotta) for actions, and one reserved light color (lamp gold) for matches. Out of the usual teal/blue/indigo "service app" band, and kept apart from the festive red/orange/gold of Diwali by low chroma and strict rationing.
- **Distribution:** about 85 neutral / 10 terracotta / 5 gold. Gold is scarce on purpose.
- **Palette** (OKLCH, with the sRGB hex it renders as):

| Token | Role | OKLCH | Hex |
|---|---|---|---|
| `--bg` | Page, lokta paper | `oklch(0.955 0.012 78)` | `#f5efe7` |
| `--surface` | Cards, inputs | `oklch(0.99 0.004 80)` | `#fdfbf9` |
| `--sunk` | Tracks, wells, demo strip | `oklch(0.925 0.016 75)` | `#ede5db` |
| `--fg` | Text, soot | `oklch(0.24 0.012 50)` | `#241e1a` |
| `--muted` | Secondary text | `oklch(0.50 0.02 55)` | `#6d6059` |
| `--border` | Card and divider lines | `oklch(0.86 0.015 70)` | `#d8cfc7` |
| `--border-strong` | Input boundaries | `oklch(0.62 0.02 60)` | `#90847a` |
| `--clay` | Brand: primary buttons, links, current nav | `oklch(0.50 0.12 40)` | `#9a4729` |
| `--clay-hover` | Hover and pressed clay | `oklch(0.43 0.11 40)` | `#80361b` |
| `--ochre` | Meters and progress fill only (never text) | `oklch(0.60 0.11 75)` | `#a67628` |
| `--gold` | Lamp light: match rule, flame, focus ring | `oklch(0.82 0.14 85)` | `#eebc4a` |
| `--glow` | Strong-match background tint | `oklch(0.96 0.032 88)` | `#fbf1da` |
| `--gold-ink` | Text on glow (band labels, "new") | `oklch(0.45 0.09 75)` | `#724d0b` |
| `--soot` | Header band | `oklch(0.22 0.01 50)` | `#1f1916` |
| `--on-soot` | Text on the header | `oklch(0.93 0.012 78)` | `#ece7df` |
| `--on-soot-muted` | Nav links on the header | `oklch(0.76 0.015 70)` | `#b7b0a7` |
| `--sand` | Alternating landing band ("How it works") | `oklch(0.915 0.024 68)` | `#eee0d2` |
| `--on-clay` / `--on-clay-muted` | Text on the terracotta band | `oklch(0.97 0.01 75)` / `oklch(0.91 0.025 60)` | `#f9f4ee` / `#eeded1` |
| `--error` / `--error-bg` | Errors (crimson, apart from clay) | `oklch(0.45 0.16 20)` / `oklch(0.96 0.02 20)` | `#9a1c2e` / `#ffedec` |
| `--success` / `--success-bg` | "Saved", "Checked" | `oklch(0.48 0.09 150)` / `oklch(0.96 0.025 150)` | `#346c42` / `#e7f7e9` |

- **Rules:**
  - Gold is never used for buttons, links, headings or decoration. If a screen has no match on it, it has no gold except the logo flame and the focus ring.
  - The child-protection notice is neutral (soot border on surface), never error red. It is a safeguard, not a failure.
  - Paper areas carry a fine grain (an inline SVG `feTurbulence` tile, `--grain`, about 7% alpha), so the paper reads as paper and not flat fill.
  - Landing: a soot hero, then one sheet of paper with rounded top corners laid over it. The facts sit in a rounded soot panel inside the paper, where the three figures are the only gold text on the site outside a match (they are the reason the lamp is lit). Privacy and related work are two surface cards.
  - The demo banner uses `--sunk` with a dashed rule, not yellow. It must stay readable and present on every page.
  - Errors always say what went wrong in text. Color is never the only signal.
- **Dark mode:** out of scope for this build.

## Spacing, radius, shadow

- **Spacing:** 4px base. Steps: 4, 8, 12, 16, 24, 32, 48 (`--s1` to `--s7`). Tight inside a group (label to field 4px, field to field 16px), loose between sections (32 to 48px).
- **Radius:** two values only. `--r: 6px` for cards, inputs, buttons and images. `--r-pill: 999px` for badges and band labels only.
- **Shadow:** none. Surfaces are separated by a 1px `--border` line and the paper/surface step. The sticky volunteer progress bar also uses a border, not a shadow.

## Layout and composition

- **Shell:** content width `--wide: 72rem`; reading text stays within `--col: 42rem`. Header and footer are full-bleed soot bands whose content aligns with the shell.
- **Landing (`index.html`): search first.** The hero is centred: the large lamp with its glow, the title, one lead line, and a single search bar (name, age, sex, Search button) that opens `search.html` with those values and runs the search straight away. Below it: How it works as a path of three numbered nodes joined by a dashed line, the last node lit with the flame; After the headlines in a soot panel; privacy and related work as two cards; a closing button.
- **Search (`search.html`):** the same soot band as the hero at the top, holding the title and the search bar (name, age, sex, place, button in one row from 960px, two columns below). Results sit in one 50rem column on paper underneath.
- **Other app screens split at 960px and wider:** watch (who is being watched left, alerts right); volunteer (once a list is read: photo and steps left, sticky and scrollable, row cards right; before that one 46rem column, with each step headed by a numbered node like the landing path); about (sticky contents list left, reading column right). Below 960px every screen is one column.
- **Phones (640px and narrower):** the main nav becomes a fixed tab bar at the bottom (Search, My watches, Volunteer, About), each with a 1.7px line icon and its label, the current tab marked by a gold top edge.
- **Signature layout move:** evening above, paper below. The hero and header are soot like dusk, the working pages are paper, and possible matches are the only lit things on that paper.
- **Density:** airy for families (one task per screen); balanced for the volunteer review (many rows, but each row is one card).
- **Responsive:** mobile first. Works at 360px. Two-column field rows collapse to one below 480px; landing grids collapse below 860px, with the lamp moving above the title at 120px wide.

## Components and states

- **Buttons, ranked by importance, not by meaning:**
  - Primary: filled `--clay`, `--surface` text. Hover and active `--clay-hover`. At most one per card.
  - Secondary: `--surface` fill, 1.5px `--clay` border, clay text. Hover fills `--sunk`.
  - Danger (volunteer "Delete row"): secondary shape in `--error`.
  - Disabled: 50% opacity, `not-allowed` cursor, no hover change.
  - Loading: the button is disabled and a text status sits beside it ("Searching..."). No spinner inside buttons. The volunteer reading step keeps its single spinner, ochre on sunk.
  - Every button and input is at least 48px tall.
- **Inputs:** visible label above, hint inline after the label in muted text. 1.5px `--border-strong` boundary, `--surface` fill. Errors appear in a `.msg.error` block under the form and keep what was typed.
- **Focus ring:** 3px `--fg` outline with a 2px offset and a 2px `--gold` band filling the gap, on every focusable element; on soot areas the outline is `--on-soot`. Gold alone is about 1.6:1 on paper, so the outline carries the contrast and the gold keeps it reading as light. The landing search bar shows one gold ring around the whole bar instead of around each field.
- **Match card (`.card.match`):** surface card, 14px radius, with a 4px gold top rule. Its head is a confidence ring (a conic ochre arc on sunk, gold on a strong match, the number in Tiro) beside the band pill and the kind of list. "Confidence N%" stays as a visually hidden heading for screen readers, and the ring is a `role=meter`. Band pill has a small flame before the text; a strong match uses the `--glow` background and a soot pill with gold text and flame. The reasons are a list with small tick discs, and the "see where" button spans the card.
- **Reveal (`.reveal`):** "Answer accepted" line, a definition list, the listed name in Tiro at h2 size, and the row crop in the slip frame (dashed top and bottom border, `--sunk` padding).
- **Messages (`.msg`):** info uses a `--sunk` background; ok and error use the success and error pairs. All of them are text first.
- **Badge (`.badge`, "2 new"):** gold pill with `--fg` text. It counts as match light, so gold is correct here.
- **Empty states:** a plain sentence on what will happen next ("When a volunteer posts a new list..."), never a sad illustration. The search results area uses a dashed box with the "one line found" drawing.
- **Volunteer row card:** surface card. Unclear fields use `--sunk` with a dashed `--ochre` border and the text "unclear, please check". Checked rows get a `--success` border and a `--success-bg` tint.

## Motion

Quick, once, and only where it says something. The only loops are two slow, faint ones in the landing hero (below); nothing else loops.

| What | How | Time |
|---|---|---|
| Hover and press colors | color, background, border | 150ms |
| Landing sections entering view | opacity and 8px rise, once (`site.js` IntersectionObserver), 60ms stagger | 250ms |
| The hero lamp's light | fades up once on load, then breathes (opacity 1 to 0.45, scale 1 to 1.14) | 500ms, then 3.2s each way |
| Pointer light (landing hero and header) | a small flame drawn on a canvas follows a mouse over the dark top of the page. Its base is pulled to the pointer by a damped spring, so it trails, overshoots slightly and leans when moved. Soft particles leave the base, rise, drift, cool from yellow to red and fade, over a wide, faint warm glow that flickers only gently, so the light stays soft rather than bright. Hidden over the search box, on touch screens and with reduced motion; the loop stops when the flame has faded | about 1s fade in and out |
| Match cards | fade and 6px rise, 60ms stagger | 200ms |
| Confidence meter | fills from the left (`transform: scaleX`) | 300ms |
| The revealed row crop | unrolls like a paper slip (`clip-path`) | 300ms |

- Easing: `cubic-bezier(0.2, 0, 0, 1)` (ease-out) throughout.
- Content is never hidden without JS: the hidden-until-revealed state only applies once `site.js` has added `js-reveal` to `<html>`.
- `prefers-reduced-motion: reduce` turns all of it off, including smooth scrolling.
- The flame itself never flickers or moves. It sits on the wick, in front of the bowl's rim.

## Iconography

- No icon library. Pictorial marks: the diya logo and the small flame on match bands (bowl and teardrop shapes, `favicon.svg`), the large hero lamp, the lit node at the end of the How it works path, and the four line icons of the phone tab bar.
- Line drawings: inline SVG on a 48px grid, `stroke-width: 1.5`, round caps and joins, `--fg` stroke with one `--clay` accent; gold only for a flame that marks a match. No people.

## Imagery

- The only images are the volunteers' photos of lists and the one-row crops. They are shown as they are: no filters, rounded only by `--r`.
- No stock photos, no illustrations of people, no news photos of real victims anywhere in the app.

## Accessibility

- **Contrast (checked with a script from the OKLCH values above):** fg on bg 14.5:1, muted on bg 5.3:1, clay on bg 5.6:1, surface on clay 6.2:1, gold-ink on glow 6.7:1, on-soot on soot 14.1:1, on-soot-muted on soot 8.1:1, error on error-bg 7.2:1, success on success-bg 5.6:1, input border on surface 3.6:1, ochre meter on sunk 3.2:1, gold focus ring on soot 9.9:1, fg on sand 12.8:1, muted on sand 4.7:1, clay on sand 4.9:1, on-clay on clay 5.8:1, on-clay-muted on clay 4.8:1.
- Keyboard: every action is reachable by Tab; the focus ring is always visible.
- Targets: 48px minimum.
- Color independence: band words, "Confidence N%", "new" text and error text always carry the meaning.
- `lang` and `dir="auto"` on name fields stay as they are, so screen readers and the browser pick the right script handling.

## Tokens (source of truth)

```css
:root {
  --font-display: "Diyo Display", "Noto Serif", "Noto Serif Devanagari", Georgia, serif;
  --font-body: "Diyo Sans", "Noto Sans", "Noto Sans Devanagari", "Noto Sans Tamil", "Noto Sans Telugu", "Nirmala UI", system-ui, sans-serif;

  --fs-display: 2.2rem; --fs-h1: 1.84rem; --fs-h2: 1.53rem; --fs-h3: 1.28rem;
  --fs-body: 1.0625rem; --fs-small: 0.9rem;

  --bg: oklch(0.955 0.012 78);      --surface: oklch(0.99 0.004 80);
  --sunk: oklch(0.925 0.016 75);    --fg: oklch(0.24 0.012 50);
  --muted: oklch(0.50 0.02 55);     --border: oklch(0.86 0.015 70);
  --border-strong: oklch(0.62 0.02 60);
  --clay: oklch(0.50 0.12 40);      --clay-hover: oklch(0.43 0.11 40);
  --ochre: oklch(0.60 0.11 75);
  --gold: oklch(0.82 0.14 85);      --glow: oklch(0.96 0.032 88);
  --gold-ink: oklch(0.45 0.09 75);
  --soot: oklch(0.22 0.01 50);      --on-soot: oklch(0.93 0.012 78);
  --on-soot-muted: oklch(0.76 0.015 70);
  --sand: oklch(0.915 0.024 68);    --on-clay: oklch(0.97 0.01 75);
  --on-clay-muted: oklch(0.91 0.025 60);
  --error: oklch(0.45 0.16 20);     --error-bg: oklch(0.96 0.02 20);
  --success: oklch(0.48 0.09 150);  --success-bg: oklch(0.96 0.025 150);

  --s1: 4px; --s2: 8px; --s3: 12px; --s4: 16px; --s5: 24px; --s6: 32px; --s7: 48px;
  --r: 6px; --r-pill: 999px;
  --t-fast: 150ms; --t-normal: 200ms; --ease: cubic-bezier(0.2, 0, 0, 1);
  --col: 42rem; --wide: 72rem;
  --grain: url("data:image/svg+xml,...feTurbulence..."); /* full value in style.css */
}
```

Adapter: plain CSS custom properties in `app/static/style.css` (no build step, matching the rest of the front end).

## Slop audit

- Round 2, 2026-12-12: pass after 4 fixes. Checked landing, search, watch, volunteer and about at desktop width and 360px; no horizontal scroll; the hero button is above the fold at 360x700. Fixed: (1) the hero glow showed rectangular edges, now a centred circle fading to nothing; (2) the closing divider ran wider than the text column; (3) spacing under the watch page's notifications button; (4) on phones the glow was cut by the top of the hero, now smaller with more top padding.
- Round 1, 2026-12-12: pass after 4 fixes, checked in the running app.
- No Inter/Roboto/system face as primary; no indigo or purple; no gradients, glassmorphism, glows on buttons or drop shadows; no hero plus feature cards; no stock or AI imagery; radius 6px; color never the only signal; focus visible; reduced motion respected.
- Checked: search in Tamil, publishing sample list L05, the watch alert, the reveal with the slip frame, the child-protection notice. Desktop width and 360px; no horizontal scroll at 360px. Fonts load per script (the Tamil face only downloads when Tamil text is on the page).
- Fixed during the check: (1) the flame vanished on the gold strong-band pill, so the strong pill became soot with gold text; (2) the glow tint was too yellow, so it was lowered from chroma 0.05 to 0.032; (3) the empty question area on children's records drew a stray divider, now hidden; (4) the nav wrapped to two lines at 360px, now tighter below 480px.

## Changelog

- 2026-12-13: About split in two. `about.html` is now "How to use Diyo" (a two-minute demo walkthrough, steps for families and volunteers, protections, demo notes, limits). New `research.html` presents the research: a soot hero with four share-of-a-whole rings (gold arc, counts up on view), a line chart of the moving missing count with hover tooltips and a table view, a segmented bar of who was missing, the six places lists were kept, causes, a table of earlier tools, a timeline of earlier disasters, a "Beyond Nepal" section (seven other settings with the same list problem, filterable by which part of Diyo applies) and all 50 sources. Chart categorical palette, validated with the dataviz checker on the surface color (all checks pass): clay `#9a4729`, ochre `#b98a2e`, river blue `#256da0`. Single shares use rings rather than pies, at the user's request for circular charts. Research joined the main nav after About; the phone tab bar has five tabs. Second section is an interactive "One man, five records": five made-up records of one person (duplicate forms, Bibek/Vivek, a Devanagari hospital entry) that a button joins, drawing ochre threads to a gold-bordered result whose reasons light up the records they link. Rings show the remainder ("2,991 not yet verified") on hover or focus; bar parts and legend rows single each other out with a tooltip.
- 2026-12-13: The hero flame now sits in front of the bowl's rim (it read as behind it). The hero lamp's light breathes slowly, and a small pulsing light follows the mouse over the dark top of the landing page, at the user's request; both are off with reduced motion.
- 2026-12-13 (round 3): Search-first redesign. The landing hero is now a centred lamp, title and one search bar that runs the search on `search.html`; How it works became a path ending in the flame; the facts moved into a soot panel and privacy and related work into cards on one paper sheet laid over the hero. The search page moved its form into a soot band at the top with results in one column below. Match cards got a confidence ring and ticked reasons. Phones got a bottom tab bar. The focus ring got a dark outline for contrast on paper.
- 2026-12-12 (round 2): A short landing page with the "Lamplit evening" hero and a button straight to the app; search moved to `search.html`. Split layouts on wide screens for search, watch, volunteer and about, because one narrow column left laptops mostly empty. Paper grain, sand and terracotta bands, and quick one-time motion. Gold rule extended to the hero lamp only.
- 2026-12-12: First version. "Clay, not flame" chosen over the festive red/orange/gold diya palette, a notice-board look and a cool slate look, because it keeps the diya meaning without reading as a celebration.
