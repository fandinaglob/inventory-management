# Phase 0 — Audit commands

Read-only. Run from the client/frontend source root (the directory holding `App.vue`, `views/`,
`components/`). Every command below is safe to run on a dirty working tree.

## 1. Locate the shell and the global styles

```bash
# The app shell: the component that renders the nav and the router outlet
grep -rln 'router-view' --include='*.vue' .

# Global styles: the one <style> block without `scoped`
for f in $(find . -name '*.vue'); do
  grep -q '<style' "$f" && ! grep -q 'style scoped' "$f" && echo "GLOBAL: $f"
done

# Styles imported outside components
grep -rn -E "import .*\.(css|scss|sass|less)" --include='*.js' --include='*.ts' .

# Route table
grep -rn -A30 'createRouter' --include='*.js' --include='*.ts' . | grep -E "path:|component:"
```

## 2. Stylesheet size per file

Tells you the sweep order. Largest first — big files set the patterns.

```bash
for f in $(find . -name '*.vue' | sort); do
  n=$(awk '/<style/,0' "$f" | wc -l)
  s=$(grep -c 'style scoped' "$f")
  printf '%-46s style_lines=%4d scoped=%s\n' "$f" "$n" "$s"
done
```

## 3. Token coverage

```bash
# Custom properties already defined. Zero means starting from scratch.
grep -rn -- '--[a-z-]*:' . | wc -l

# Custom properties consumed
grep -roh 'var(--[a-z-]*)' . | sort | uniq -c | sort -rn
```

## 4. Color inventory

The headline number. Each occurrence is a value that should become a token.

```bash
# Total hardcoded hex colors
grep -roh '#[0-9a-fA-F]\{3,8\}\b' . | wc -l

# Frequency table — the top entries become the named tokens
grep -roh '#[0-9a-fA-F]\{3,8\}\b' . | tr 'A-F' 'a-f' | sort | uniq -c | sort -rn | head -30

# Non-hex colors hiding in the same stylesheets
grep -roh -E '(rgba?|hsla?)\([^)]*\)' . | sort | uniq -c | sort -rn | head -20
```

Read the frequency table as a design system under glass: a value appearing 50+ times is a real token,
a value appearing once or twice is usually drift. Map the long tail onto the nearest frequent value
rather than minting a token for it.

## 5. Spacing, radius, elevation

```bash
# Spacing value spread — look for near-duplicates (0.813rem next to 0.875rem)
grep -roh -E '(padding|margin|gap): *[^;]*;' . | sed -E 's/.*: *//; s/;//' | sort | uniq -c | sort -rn | head -25

# Radius histogram — this collapses to 3 tokens
grep -roh -E 'border-radius: *[^;]*;' . | sed -E 's/.*: *//; s/;//' | sort | uniq -c | sort -rn

# Shadows — usually 3 real elevations wearing 8 different values
grep -roh -E 'box-shadow: *[^;]*;' . | sed -E 's/.*: *//; s/;//' | sort | uniq -c | sort -rn

# Font sizes
grep -roh -E 'font-size: *[^;]*;' . | sed -E 's/.*: *//; s/;//' | sort | uniq -c | sort -rn
```

## 6. Layout and stacking

Both matter for Phase 2 — the sidebar has to coexist with whatever is already pinned.

```bash
# The z-index ladder. Record every tier before you insert a new one.
grep -rn 'z-index' . | sed 's/^\.\///'

# What is already pinned to the viewport
grep -rn -E 'position: *(fixed|sticky)' . | sed 's/^\.\///'

# Responsive coverage. Zero means the app has never been tested narrow.
grep -rn '@media' . | wc -l

# Width constraints the sidebar will have to live inside
grep -rn -E 'max-width: *[0-9]+' . | sed 's/^\.\///'
```

## 7. Fonts

```bash
# Families requested in CSS
grep -roh -E "font-family: *[^;]*;" . | sed -E 's/.*: *//; s/;//' | sort -u

# Fonts actually loaded — check the HTML entry and any @font-face / @import
grep -rn -E 'fonts\.googleapis|@font-face|@import' . ../index.html 2>/dev/null
```

A family named in `font-family` with no matching load is a silent fallback. Report it; do not fix it
without asking.

## 8. Error baseline

Capture this **before** editing, or you cannot tell your regressions from the app's existing bugs.

Start the dev server, then with Playwright MCP visit each route and record `browser_console_messages`.
Save the list. Phase 4 verification compares against it.

## Reporting

Condense to one table. The user needs the shape of the problem, not the raw output:

```
| Signal                | Current        |
|-----------------------|----------------|
| CSS custom properties | 0              |
| Hardcoded hex colors  | 464 (59× #64748b, 58× #e2e8f0, 51× #0f172a) |
| border-radius values  | 7 competing    |
| Media queries         | 0              |
| z-index ladder        | 2000 / 1000 / 100 / 90 / 1-10 |
```

Follow it with the proposed token palette and stop for confirmation.
