# Phase 2 — Top nav to sidebar

The structural phase. Everything here happens in the app shell component plus the stylesheet; views are
not touched.

## Decide first: where do the utility controls go?

A top nav usually carries more than links — a locale switcher, a profile menu, notifications, search.
When the links move left, those have to land somewhere. Two idiomatic answers; **ask the user**:

**A. Sidebar footer.** Profile and locale pinned to the bottom of the sidebar. Gives the content column
the full viewport height, reads like Linear or Notion. Best when the utilities are few and static.

**B. Slim content header.** A 56–64px bar above the content column holding page title, search, and the
utilities on the right. Reads like Stripe or Vercel. Best when there is a search field, breadcrumbs, or
per-page actions.

Do not do both — utilities split across two regions is the thing that makes an app feel unfinished.

## Before

The shape nearly every top-nav app has, taken from this repo's `client/src/App.vue`:

```vue
<div class="app">
  <header class="top-nav">
    <div class="nav-container">
      <div class="logo">
        <h1>{{ t('nav.companyName') }}</h1>
        <span class="subtitle">{{ t('nav.subtitle') }}</span>
      </div>
      <nav class="nav-tabs">
        <router-link to="/" :class="{ active: $route.path === '/' }">
          {{ t('nav.overview') }}
        </router-link>
        <router-link to="/inventory" :class="{ active: $route.path === '/inventory' }">
          {{ t('nav.inventory') }}
        </router-link>
        <!-- ... -->
      </nav>
      <LanguageSwitcher />
      <ProfileMenu />
    </div>
  </header>
  <FilterBar />
  <main class="main-content">
    <router-view />
  </main>
</div>
```

Three things to notice before rewriting it:

1. `:class="{ active: $route.path === '/' }"` — hand-rolled active state, repeated per link. Router-link
   already does this; the manual version is what breaks on nested routes.
2. `FilterBar` is a sibling of `main`, spanning the full viewport. After the migration it must sit inside
   the content column or it will run behind the sidebar.
3. Labels come from `t()`. Every label in the new nav needs keys in **every** locale file.

## After

Drive the nav from an array rather than repeating markup per link. Six hand-written `router-link`s is
where drift starts.

```vue
<div class="app">
  <aside class="sidebar" :class="{ 'is-collapsed': collapsed }">
    <div class="sidebar-head">
      <h1 class="brand">{{ t('nav.companyName') }}</h1>
      <span class="brand-sub">{{ t('nav.subtitle') }}</span>
    </div>

    <nav class="sidebar-nav">
      <router-link
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        active-class="is-active"
        :exact-active-class="item.to === '/' ? 'is-active' : undefined"
      >
        <span class="nav-icon" v-html="item.icon" aria-hidden="true"></span>
        <span class="nav-label">{{ t(item.labelKey) }}</span>
      </router-link>
    </nav>

    <div class="sidebar-foot">
      <LanguageSwitcher />
      <ProfileMenu />
    </div>
  </aside>

  <div class="content">
    <FilterBar />
    <main class="main-content">
      <router-view />
    </main>
  </div>
</div>
```

With the nav table in `setup()`:

```javascript
const navItems = [
  { to: '/',          labelKey: 'nav.overview',       icon: ICON_OVERVIEW },
  { to: '/inventory', labelKey: 'nav.inventory',      icon: ICON_INVENTORY },
  { to: '/orders',    labelKey: 'nav.orders',         icon: ICON_ORDERS },
  { to: '/spending',  labelKey: 'nav.finance',        icon: ICON_SPENDING },
  { to: '/demand',    labelKey: 'nav.demandForecast', icon: ICON_DEMAND },
  { to: '/reports',   labelKey: 'nav.reports',        icon: ICON_REPORTS }
]
```

`v-html` on a trusted local constant is fine. If the project forbids `v-html` outright, inline a small
`<component :is>` icon map or six tiny SFCs instead — do not reach for an icon package.

Note `active-class` plus the conditional `exact-active-class`: the root route needs exact matching or it
stays highlighted on every page, which is the classic sidebar bug.

## Layout

```css
.app {
  display: grid;
  grid-template-columns: var(--sidebar-w) 1fr;
  min-height: 100vh;
}

.sidebar {
  position: sticky;
  top: 0;
  z-index: var(--z-sidebar);
  height: 100vh;
  display: flex;
  flex-direction: column;
  gap: var(--s-2);
  padding: var(--s-5) var(--s-3);
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  transition: width var(--transition);
}

.sidebar-head  { padding: 0 var(--s-3) var(--s-4); }
.sidebar-nav   { display: flex; flex-direction: column; gap: var(--s-1); }
.sidebar-foot  { margin-top: auto; display: flex; flex-direction: column; gap: var(--s-2); }

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--s-3);
  padding: var(--s-2) var(--s-3);
  border-radius: var(--radius-sm);
  color: var(--color-text-muted);
  font-size: var(--text-base);
  font-weight: 500;
  text-decoration: none;
  transition: background var(--transition), color var(--transition);
}

.nav-item:hover            { background: var(--color-surface-sunken); color: var(--color-text); }
.nav-item.is-active        { background: var(--color-accent-soft);    color: var(--color-accent); }
.nav-item:focus-visible    { outline: 2px solid var(--color-accent); outline-offset: 2px; }

.nav-icon      { display: grid; place-items: center; width: 20px; height: 20px; flex: 0 0 20px; }
.nav-icon svg  { width: 18px; height: 18px; }

.content       { display: flex; flex-direction: column; min-width: 0; }
.main-content  { flex: 1; width: 100%; max-width: var(--content-max); padding: var(--s-5) var(--s-6); }
```

`min-width: 0` on `.content` is not optional — without it a wide table inside a grid child refuses to
shrink and pushes the layout sideways. This is the single most common sidebar-migration bug.

## Re-anchoring the horizontal bar

A filter bar that was `position: sticky; top: 0` under a 70px nav now sits inside the content column.
It keeps sticking, but to the top of that column:

```css
.filters-bar {
  position: sticky;
  top: 0;
  z-index: var(--z-sticky);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}
```

Drop any `max-width` + `margin: 0 auto` centering it used to need — the content column now does that.

## Collapsed and responsive

```css
.sidebar.is-collapsed              { width: var(--sidebar-w-collapsed); padding-inline: var(--s-2); }
.sidebar.is-collapsed .nav-label,
.sidebar.is-collapsed .brand-sub   { display: none; }
.sidebar.is-collapsed .nav-item    { justify-content: center; }

@media (max-width: 1024px) {
  .app { grid-template-columns: var(--sidebar-w-collapsed) 1fr; }
  .nav-label, .brand-sub { display: none; }
  .nav-item { justify-content: center; }
}

@media (max-width: 768px) {
  .app { grid-template-columns: 1fr; }
  .sidebar {
    position: fixed;
    inset: 0 auto 0 0;
    width: var(--sidebar-w);
    transform: translateX(-100%);
  }
  .sidebar.is-open { transform: translateX(0); box-shadow: var(--shadow-lg); }
  .main-content { padding: var(--s-4); }
}

@media (prefers-reduced-motion: reduce) {
  .sidebar, .nav-item { transition: none; }
}
```

Below 768px the sidebar needs a trigger — a hamburger in the content header, or a floating button if the
app has no header. Keep the toggle state in the shell component; it is UI state, not app state, so a local
`ref` is right and a composable is overkill.

When collapsed, the label is gone and the icon alone carries the meaning: add `:title="t(item.labelKey)"`
and `:aria-label` so the nav stays usable and screen-reader-legible.

## Icons

Inline SVG, `fill="currentColor"` so `.nav-item`'s color cascades, 24px `viewBox`, no `width`/`height`
attributes (the CSS sizes them). Match whatever conventions existing SVGs in the codebase use — in this
repo, `components/FilterBar.vue`'s reset button is the precedent.

```javascript
const ICON_OVERVIEW = `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M3 13h8V3H3v10Zm0 8h8v-6H3v6Zm10 0h8V11h-8v10Zm0-18v6h8V3h-8Z"/></svg>`
const ICON_INVENTORY = `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 4h16v4H4V4Zm0 6h16v10H4V10Zm5 3v2h6v-2H9Z"/></svg>`
```

Keep them in a sibling module (`navIcons.js`) if the shell component is already large.

## i18n

Nav labels that came from `t()` must keep doing so, and any **new** label needs a key in every locale
file. In this repo that means both `locales/en.js` and `locales/ja.js`:

```javascript
// locales/en.js → nav
reports: 'Reports',
collapseNav: 'Collapse navigation',

// locales/ja.js → nav
reports: 'レポート',
collapseNav: 'ナビゲーションを折りたたむ',
```

Missing a locale is silent — `useI18n` falls back to English and nothing errors. If a label was already
hardcoded (this repo's `Reports` link), report it and offer to key it; that is a bug fix, not a restyle,
so let the user decide.

## Checklist

- [ ] Utility-control placement agreed with the user
- [ ] Nav driven by an array, not repeated markup
- [ ] `active-class` / `exact-active-class` replacing manual `$route.path` comparisons
- [ ] Root route uses exact matching
- [ ] `min-width: 0` on the content column
- [ ] Horizontal bar re-anchored, old centering removed
- [ ] Sidebar in the Phase 0 `z-index` ladder, below dropdowns and modals
- [ ] Icons inline, `currentColor`, no new dependency
- [ ] New labels keyed in every locale file
- [ ] Collapsed state has `title` and `aria-label`
- [ ] Three breakpoints plus `prefers-reduced-motion`
