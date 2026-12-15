---
name: vue-saas-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface — replace a top navigation bar with a vertical left sidebar, introduce CSS design tokens, and apply a consistent spacing, radius and elevation scale. Use when asked to modernize, restyle, or polish a Vue 3 frontend, convert a top nav to a sidebar, or make an app look like a professional SaaS product.
---

# Vue 3 SaaS Redesign

Turns a Vue 3 app with a top navigation bar into a modern SaaS-style interface: vertical left sidebar,
tokenized color and spacing, consistent radii and elevation, and a responsive shell.

This is a **restyle, not a rewrite**. Markup semantics and every line of Vue logic survive the change.
If a redesign alters reactivity, it has failed.

## Workflow

Five phases, run in order. Do not start Phase 1 until the user has seen the Phase 0 findings and agreed
to the derived palette — the audit frequently reveals that what looks like "inconsistent design" is one
component disagreeing with twenty, which changes the plan.

### Phase 0 — Audit (read-only)

Profile the app before touching it. Read `references/audit.md` and run the commands there.

First locate three things:

| What | How to find it |
|---|---|
| App shell | The component holding the nav and `<router-view>` — usually `src/App.vue` |
| Router config | `createRouter({ routes })` — in `main.js`, `router.js`, or `router/index.js` |
| Global styles | The one `<style>` block **without** `scoped`, or a CSS file imported from the entry module |

Then report a findings table: token count, hardcoded color frequency, radius histogram, spacing spread,
media-query count, and the `z-index` ladder. Keep it to one screen. End with the proposed token palette
derived from the most frequent existing values, and ask the user to confirm it.

### Phase 1 — Token layer

Read `references/token-system.md`.

**Derive tokens from the palette that is already there.** Take the most frequent hex values and give them
names; do not impose a new color scheme unless the user asked for one. Done correctly, Phase 1 is visually
a no-op — the page looks identical and only the stylesheet has changed. That is the property that makes
the rest of the work safe to review.

Add the `:root` block at the top of the app's existing global style block. Do not create a new CSS file or
wire anything into the build unless the project already splits styles that way.

### Phase 2 — Shell migration

The structural change. Read `references/sidebar-shell.md` for the before/after markup and layout CSS.

Shape of it:
- The shell becomes a two-column grid: `grid-template-columns: var(--sidebar-w) 1fr`.
- Brand/logo moves to the sidebar head. Nav links become a vertical stack, each with an inline SVG icon.
- Utility controls (locale switcher, profile menu, notifications) go either in a sidebar footer or a slim
  header on the content column. **Ask which** — it changes the feel of the product, and both are idiomatic.
- Replace hand-rolled active-link logic such as `:class="{ active: $route.path === '/' }"` with
  router-link's own `exact-active-class` and `router-link-active`.
- Re-anchor any horizontal secondary bar (filter bar, toolbar) to the content column so it no longer spans
  the viewport behind the sidebar.
- Slot the sidebar into the `z-index` ladder recorded in Phase 0 — below dropdowns and modals, at or near
  whatever the old top nav used.

### Phase 3 — Sweep

Replace literal values with tokens across views and components, one file per edit.

The rule that keeps this reviewable: **a sweep edit changes values only — never selectors, never markup.**
If a file needs structural work, note it and do it as a separate, labelled edit.

Work in order of size (largest stylesheet first); the big files establish the patterns the small ones follow.

### Phase 4 — Polish

- Spacing on the 4px scale; no stray `0.813rem`-style one-offs.
- One radius token per element class — cards agree with cards, inputs agree with inputs.
- `:focus-visible` rings on every interactive element, using the accent token.
- `@media (prefers-reduced-motion: reduce)` to neutralize transitions.
- Breakpoints: collapse the sidebar to icon-only below 1024px, overlay it with a toggle below 768px.

## Hard rules

- **Preserve behaviour.** Never touch `v-model` bindings, `computed`, `watch`, props, emits, or `:key`
  values. Styling work has no business in the script block.
- **Respect i18n.** If nav labels come from a translation function, new labels need keys in *every* locale
  file, not just the default one — otherwise other locales silently fall back. Report pre-existing
  hardcoded labels as a finding; do not copy that pattern into the new nav.
- **Icons are inline SVG.** No emoji in a business UI, and no new icon dependency. Look for an existing
  inline SVG in the codebase and match its conventions (`viewBox`, `fill="currentColor"`, stroke width).
- **Delegate `.vue` edits when the project says to.** Check `CLAUDE.md` and `.claude/agents/` for a frontend
  specialist agent. If one exists, hand it the work. Match the component style of the file you are editing
  — if the app uses `export default { setup() }`, do not convert it to `<script setup>` as a side effect,
  even if the agent's own template prefers that.
- **Never add a webfont silently.** If the stylesheet names a font the app never loads, report it and ask.
  It is a network dependency and a visual change beyond the brief.
- **Frontend only.** No API, data, or build-config changes. If the redesign seems to need one, stop and say so.
- **No new dependencies.** No Tailwind, no component library, no icon package.

## Verification

Do not report the redesign as done without running this.

1. Start the dev server and confirm it compiles with no new warnings.
2. With Playwright MCP, visit **every** route in the router config. Screenshot each one.
3. Check `browser_console_messages` on each route. Compare against the pre-existing error baseline captured
   in Phase 0 — new errors are regressions, old ones are not yours.
4. Exercise the interactive surface: every nav link, every filter or toolbar control, and at least one
   modal or overlay per view. Confirm modals still stack above the sidebar.
5. `browser_resize` to 1280, 1024 and 768 — confirm the sidebar collapses, then overlays.
6. Re-run the Phase 0 audit commands. Hardcoded color count should approach zero and the radius histogram
   should collapse to the token set. Show the before/after numbers.
7. Run the project's test suite. A frontend restyle must leave backend tests untouched; if any changed,
   something crossed a boundary it shouldn't have.

## Worked example — this repository

Run against `client/` in this repo, Phase 0 reports:

| Signal | Value |
|---|---|
| CSS custom properties | 0 |
| Hardcoded hex colors | 464 occurrences — 59× `#64748b`, 58× `#e2e8f0`, 51× `#0f172a` |
| `border-radius` values | 7 competing (2, 3, 4, 6, 8, 10, 12px) |
| Media queries | 0 |
| Global style block | `client/src/App.vue`, 323 lines, unscoped |
| Nav | 70px sticky top bar, `z-index: 100` |
| `z-index` ladder | modals 2000, dropdowns 1000, nav 100, filter bar 90, sticky headers 1–10 |
| Font | `Inter` named first in `body`, never loaded — falls back to system UI |

Specifics for this app: the unscoped block in `App.vue` is already a de facto design system
(`.card`, `.stat-card`, `.badge`, `.page-header`, bare `table`), so tokens belong under it rather than in a
new file. Nav labels are `t('nav.*')` keys needing additions to both `locales/en.js` and `locales/ja.js`,
and the `Reports` link is already a hardcoded string. `components/FilterBar.vue` holds the inline-SVG
precedent and is the horizontal bar that must be re-anchored. `CLAUDE.md` mandates the `vue-expert` agent
for `.vue` work. `TasksModal.vue` sits at `z-index: 1000`, colliding with the dropdown tier — report it,
don't quietly fix it.
