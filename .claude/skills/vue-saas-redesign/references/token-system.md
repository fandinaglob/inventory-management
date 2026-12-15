# Phase 1 — Token layer

Goal: name the values the app already uses, so Phase 3 can replace 400+ literals with ~30 tokens
without changing a single rendered pixel.

## The rule that makes this safe

**Phase 1 is a visual no-op.** You are defining variables and, at most, pointing existing declarations at
them. If the page looks different after Phase 1, you have smuggled a redesign into the plumbing step and
Phase 3 is no longer reviewable. Take screenshots before and after; they should be identical.

Pick token values from the audit's frequency table. A hex appearing 50 times is a token. A hex appearing
twice is drift — map it to the nearest frequent neighbour rather than minting `--color-border-alt-2`.

## Where it goes

Top of the app's existing unscoped `<style>` block, above the reset. No new file, no build wiring, unless
the project already splits styles that way.

Scoped blocks inherit custom properties from `:root` normally — inheritance is not scoped, so every
component picks these up with no import.

## The token set

```css
:root {
  /* ---- surface ---- */
  --color-bg: #f8fafc;             /* app background */
  --color-surface: #ffffff;        /* cards, nav, modals */
  --color-surface-sunken: #f1f5f9; /* table headers, hover rows, wells */

  /* ---- border ---- */
  --color-border: #e2e8f0;         /* default hairline */
  --color-border-strong: #cbd5e1;  /* hover, emphasis */

  /* ---- text ---- */
  --color-text: #0f172a;           /* headings, primary values */
  --color-text-body: #334155;      /* body copy, table cells */
  --color-text-muted: #64748b;     /* labels, captions, secondary */
  --color-text-subtle: #94a3b8;    /* placeholders, disabled */

  /* ---- accent ---- */
  --color-accent: #2563eb;
  --color-accent-hover: #1d4ed8;
  --color-accent-soft: #eff6ff;    /* tinted background for active nav, info badges */

  /* ---- status: each needs a fill, a text tone, and a soft background ---- */
  --color-success: #059669;
  --color-success-soft: #d1fae5;
  --color-success-text: #065f46;
  --color-warning: #ea580c;
  --color-warning-soft: #fed7aa;
  --color-warning-text: #92400e;
  --color-danger: #dc2626;
  --color-danger-soft: #fecaca;
  --color-danger-text: #991b1b;
  --color-info: #2563eb;
  --color-info-soft: #dbeafe;
  --color-info-text: #1e40af;

  /* ---- spacing: 4px base ---- */
  --s-1: 0.25rem;   /*  4px */
  --s-2: 0.5rem;    /*  8px */
  --s-3: 0.75rem;   /* 12px */
  --s-4: 1rem;      /* 16px */
  --s-5: 1.5rem;    /* 24px */
  --s-6: 2rem;      /* 32px */
  --s-7: 3rem;      /* 48px */
  --s-8: 4rem;      /* 64px */

  /* ---- radius: three steps, no more ---- */
  --radius-sm: 6px;    /* badges, inputs, buttons */
  --radius-md: 10px;   /* cards, panels */
  --radius-lg: 16px;   /* modals, sheets */
  --radius-full: 9999px;

  /* ---- elevation ---- */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 16px 40px rgba(15, 23, 42, 0.16);

  /* ---- type ---- */
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 0.9375rem;
  --text-lg: 1.125rem;
  --text-xl: 1.375rem;
  --text-2xl: 1.875rem;
  --text-3xl: 2.25rem;

  /* ---- motion ---- */
  --transition: 150ms ease;

  /* ---- shell ---- */
  --sidebar-w: 240px;
  --sidebar-w-collapsed: 64px;
  --content-max: 1600px;

  /* ---- stacking: set from the ladder found in Phase 0 ---- */
  --z-sidebar: 100;
  --z-sticky: 90;
  --z-dropdown: 1000;
  --z-modal: 2000;
}
```

Trim it. Tokens nothing consumes are noise — if the app has no warning state, drop the warning trio.

## Migration mapping

Build this table during Phase 1 and follow it mechanically in Phase 3. One row per literal found in the
audit. The mapping below is the one derived from this repository:

| Literal | Occurrences | Token |
|---|---|---|
| `#64748b` | 59 | `--color-text-muted` |
| `#e2e8f0` | 58 | `--color-border` |
| `#0f172a` | 51 | `--color-text` |
| `#3b82f6`, `#2563eb` | 43 | `--color-accent` (collapse the pair) |
| `#f1f5f9` | 20 | `--color-surface-sunken` |
| `#f8fafc` | 19 | `--color-bg` |
| `#ef4444`, `#dc2626` | 30 | `--color-danger` |
| `#cbd5e1` | 13 | `--color-border-strong` |
| `#10b981`, `#059669` | 20 | `--color-success` |
| `#475569`, `#334155` | 18 | `--color-text-body` |
| `#94a3b8` | 10 | `--color-text-subtle` |
| `#667eea` | 6 | drift — map to `--color-accent`, flag to the user |

Two judgement calls worth copying:

- **`#3b82f6` vs `#2563eb`** — two blues doing one job. Collapsing them is a deliberate, visible change.
  Say so; don't bury it in a sweep.
- **`#667eea`** — a periwinkle from a different palette entirely, usually a pasted gradient. Flag it rather
  than normalizing it silently; the user may have put it there on purpose.

## Radius collapse

Seven values become three. State the mapping before applying it:

| Found | Maps to |
|---|---|
| 2px, 3px, 4px, 6px | `--radius-sm` |
| 8px, 10px | `--radius-md` |
| 12px | `--radius-lg` |
| 50%, 9999px | `--radius-full` |

This one *is* visible — it is the single highest-leverage change for "polished" versus "assembled",
because inconsistent corners read as sloppiness even when nobody can name why.

## Verifying the no-op

```bash
# After Phase 1, before Phase 3: no literal should have moved yet
git diff --stat

# Count should be unchanged — you added definitions, not replacements
grep -roh '#[0-9a-fA-F]\{3,8\}\b' . | wc -l
```

Screenshot each route before and after. Identical output is the pass condition.
