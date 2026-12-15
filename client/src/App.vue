<template>
  <div class="app" :class="{ 'is-sidebar-collapsed': sidebarCollapsed }">
    <header class="topbar">
      <div class="topbar-brand">
        <button
          class="sidebar-toggle"
          type="button"
          :aria-label="t('nav.toggleNav')"
          :aria-expanded="sidebarOpen"
          @click="sidebarOpen = !sidebarOpen"
        >
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
            <path d="M3 6h18v2H3V6zm0 5h18v2H3v-2zm0 5h18v2H3v-2z" />
          </svg>
        </button>
        <h1>{{ t('nav.companyName') }}</h1>
        <span class="subtitle">{{ t('nav.subtitle') }}</span>
      </div>
      <div class="topbar-actions">
        <LanguageSwitcher />
        <ProfileMenu
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
      </div>
    </header>

    <aside class="sidebar" :class="{ 'is-open': sidebarOpen }">
      <nav class="sidebar-nav">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :class="{ 'is-active': item.to === '/' ? $route.path === '/' : $route.path.startsWith(item.to) }"
          :title="t(item.labelKey)"
          @click="sidebarOpen = false"
        >
          <span class="nav-icon" v-html="item.icon" aria-hidden="true"></span>
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </nav>
      <div class="sidebar-foot">
        <button
          class="sidebar-collapse-btn"
          type="button"
          :aria-label="sidebarCollapsed ? t('nav.expandNav') : t('nav.collapseNav')"
          :aria-expanded="!sidebarCollapsed"
          :title="sidebarCollapsed ? t('nav.expandNav') : t('nav.collapseNav')"
          @click="toggleSidebarCollapsed"
        >
          <span class="nav-icon" v-html="chevronIcon" aria-hidden="true"></span>
          <span class="nav-label">{{ sidebarCollapsed ? t('nav.expandNav') : t('nav.collapseNav') }}</span>
        </button>
      </div>
    </aside>

    <div class="content">
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'
import {
  ICON_OVERVIEW,
  ICON_INVENTORY,
  ICON_ORDERS,
  ICON_SPENDING,
  ICON_DEMAND,
  ICON_REPORTS,
  ICON_CHEVRON_LEFT
} from './navIcons'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const sidebarOpen = ref(false)

    const SIDEBAR_COLLAPSED_KEY = 'app-sidebar-collapsed'
    const readSidebarCollapsed = () => {
      try {
        return localStorage.getItem(SIDEBAR_COLLAPSED_KEY) === 'true'
      } catch (err) {
        return false
      }
    }
    const sidebarCollapsed = ref(readSidebarCollapsed())
    const toggleSidebarCollapsed = () => {
      sidebarCollapsed.value = !sidebarCollapsed.value
      try {
        localStorage.setItem(SIDEBAR_COLLAPSED_KEY, String(sidebarCollapsed.value))
      } catch (err) {
        // storage unavailable (privacy mode); keep in-memory state only
      }
    }
    const chevronIcon = ICON_CHEVRON_LEFT

    const navItems = [
      { to: '/',          labelKey: 'nav.overview',       icon: ICON_OVERVIEW },
      { to: '/inventory', labelKey: 'nav.inventory',      icon: ICON_INVENTORY },
      { to: '/orders',    labelKey: 'nav.orders',         icon: ICON_ORDERS },
      { to: '/spending',  labelKey: 'nav.finance',        icon: ICON_SPENDING },
      { to: '/demand',    labelKey: 'nav.demandForecast', icon: ICON_DEMAND },
      { to: '/reports',   labelKey: 'nav.reports',        icon: ICON_REPORTS }
    ]
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      showProfileDetails,
      showTasks,
      sidebarOpen,
      sidebarCollapsed,
      toggleSidebarCollapsed,
      chevronIcon,
      navItems,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
@font-face {
  font-family: 'Inter';
  font-style: normal;
  font-display: swap;
  font-weight: 100 900;
  src: url('/fonts/inter-latin-wght-normal.woff2') format('woff2-variations');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC,
    U+0304, U+0308, U+0329, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212,
    U+2215, U+FEFF, U+FFFD;
}

:root {
  /* surface */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-surface-sunken: #f1f5f9;

  /* border */
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;

  /* text */
  --color-text: #0f172a;
  --color-text-body: #334155;
  --color-text-muted: #64748b;
  --color-text-subtle: #94a3b8;

  /* accent */
  --color-accent: #2563eb;
  --color-accent-hover: #1d4ed8;
  --color-accent-soft: #eff6ff;

  /* status */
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

  /* saturated ramp stops — two-stop gradients and chart series.
     Distinct from -soft, which is a pale background tint. */
  --color-accent-bright: #3b82f6;
  --color-accent-pale: #60a5fa;
  --color-success-bright: #10b981;
  --color-warning-bright: #f59e0b;
  --color-danger-bright: #ef4444;

  /* spacing, 4px base */
  --s-1: 0.25rem;
  --s-2: 0.5rem;
  --s-3: 0.75rem;
  --s-4: 1rem;
  --s-5: 1.5rem;
  --s-6: 2rem;
  --s-7: 3rem;
  --s-8: 4rem;

  /* radius */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 16px;
  --radius-full: 9999px;

  /* elevation */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 16px 40px rgba(15, 23, 42, 0.16);

  /* type */
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 0.9375rem;
  --text-lg: 1.125rem;
  --text-xl: 1.375rem;
  --text-2xl: 1.875rem;
  --text-3xl: 2.25rem;

  /* motion */
  --transition: 150ms ease;

  /* shell */
  --sidebar-w: 240px;
  --sidebar-w-collapsed: 64px;
  --topbar-h: 56px;
  --content-max: 1600px;

  /* stacking — matches the app's existing ladder */
  --z-sticky: 90;
  --z-sidebar: 100;
  --z-topbar: 110;
  --z-dropdown: 1000;
  --z-modal: 2000;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: var(--color-bg);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.app {
  display: grid;
  grid-template-columns: var(--sidebar-w) 1fr;
  grid-template-rows: var(--topbar-h) 1fr;
  grid-template-areas:
    "topbar  topbar"
    "sidebar content";
  min-height: 100vh;
  transition: grid-template-columns var(--transition);
}

.topbar {
  grid-area: topbar;
  position: sticky;
  top: 0;
  z-index: var(--z-topbar);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--s-4);
  padding: 0 var(--s-5);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}

.topbar-brand   { display: flex; align-items: baseline; gap: var(--s-3); }
.topbar-actions { display: flex; align-items: center; gap: var(--s-3); }

.topbar-brand h1 {
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.subtitle {
  font-size: var(--text-sm);
  color: var(--color-text-muted);
  font-weight: 400;
  padding-left: var(--s-3);
  border-left: 1px solid var(--color-border);
}

.sidebar-toggle {
  display: none;
  align-self: center;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-muted);
  cursor: pointer;
}

.sidebar-toggle:hover { background: var(--color-surface-sunken); color: var(--color-text); }
.sidebar-toggle:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
.sidebar-toggle svg { width: 20px; height: 20px; }

.sidebar {
  grid-area: sidebar;
  position: sticky;
  top: var(--topbar-h);
  z-index: var(--z-sidebar);
  align-self: start;
  height: calc(100vh - var(--topbar-h));
  padding: var(--s-4) var(--s-3);
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.sidebar-nav { display: flex; flex-direction: column; gap: var(--s-1); }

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
  white-space: nowrap;
  transition: background var(--transition), color var(--transition);
}

.nav-item:hover         { background: var(--color-surface-sunken); color: var(--color-text); }
.nav-item.is-active     { background: var(--color-accent-soft); color: var(--color-accent); }
.nav-item:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }

.nav-icon     { display: grid; place-items: center; width: 20px; height: 20px; flex: 0 0 20px; }
.nav-icon svg { width: 18px; height: 18px; display: block; }

.sidebar-foot {
  display: block;
  margin-top: auto;
  padding-top: var(--s-3);
  border-top: 1px solid var(--color-border);
}

.sidebar-collapse-btn {
  display: flex;
  align-items: center;
  gap: var(--s-3);
  width: 100%;
  padding: var(--s-2) var(--s-3);
  background: transparent;
  border: 0;
  border-radius: var(--radius-sm);
  color: var(--color-text-muted);
  font-family: inherit;
  font-size: var(--text-base);
  font-weight: 500;
  white-space: nowrap;
  cursor: pointer;
  transition: background var(--transition), color var(--transition);
}

.sidebar-collapse-btn:hover         { background: var(--color-surface-sunken); color: var(--color-text); }
.sidebar-collapse-btn:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
.sidebar-collapse-btn .nav-icon svg { transition: transform var(--transition); }

/* Collapsed state: wide screens only, so the 1024px/768px rules keep control below */
@media (min-width: 1025px) {
  .app.is-sidebar-collapsed { grid-template-columns: var(--sidebar-w-collapsed) 1fr; }
  .app.is-sidebar-collapsed .nav-label { display: none; }
  .app.is-sidebar-collapsed .nav-item,
  .app.is-sidebar-collapsed .sidebar-collapse-btn { justify-content: center; }
  .app.is-sidebar-collapsed .sidebar-collapse-btn .nav-icon svg { transform: rotate(180deg); }
}

.content      { grid-area: content; display: flex; flex-direction: column; min-width: 0; }
.main-content { flex: 1; width: 100%; max-width: var(--content-max); padding: var(--s-5) var(--s-6); }

.page-header {
  margin-bottom: var(--s-5);
}

.page-header h2 {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: 0.375rem;
  letter-spacing: -0.025em;
}

.page-header p {
  color: var(--color-text-muted);
  font-size: var(--text-base);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.25rem;
  margin-bottom: var(--s-5);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--s-5);
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  transition: border-color var(--transition), box-shadow var(--transition);
}

.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 0.625rem;
}

.stat-value {
  font-size: var(--text-3xl);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.stat-card.warning .stat-value {
  color: var(--color-warning);
}

.stat-card.success .stat-value {
  color: var(--color-success);
}

.stat-card.danger .stat-value {
  color: var(--color-danger);
}

.stat-card.info .stat-value {
  color: var(--color-info);
}

.card {
  background: var(--color-surface);
  border-radius: var(--radius-md);
  padding: var(--s-5);
  border: 1px solid var(--color-border);
  margin-bottom: 1.25rem;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--s-4);
  padding-bottom: 0.875rem;
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--text-lg);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-bg);
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

th {
  text-align: left;
  padding: var(--s-2) var(--s-3);
  font-weight: 600;
  color: #475569;
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: var(--s-2) var(--s-3);
  border-top: 1px solid var(--color-surface-sunken);
  color: var(--color-text-body);
  font-size: var(--text-sm);
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: var(--color-bg);
}

.badge {
  display: inline-block;
  padding: 0.313rem var(--s-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-soft);
  color: var(--color-success-text);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-soft);
  color: var(--color-warning-text);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-soft);
  color: var(--color-danger-text);
}

.badge.info,
.badge.low {
  background: var(--color-info-soft);
  color: var(--color-info-text);
}

.badge.stable {
  background: #e0e7ff;
  color: #3730a3;
}

.loading {
  text-align: center;
  padding: var(--s-7);
  color: var(--color-text-muted);
  font-size: var(--text-base);
}

.error {
  background: #fef2f2;
  border: 1px solid var(--color-danger-soft);
  color: var(--color-danger-text);
  padding: var(--s-4);
  border-radius: var(--radius-md);
  margin: var(--s-4) 0;
  font-size: var(--text-base);
}

@media (max-width: 1024px) {
  .sidebar-foot { display: none; }
  .app { grid-template-columns: var(--sidebar-w-collapsed) 1fr; }
  .nav-label { display: none; }
  .nav-item  { justify-content: center; }
  .main-content { padding: var(--s-5) var(--s-5); }
}

@media (max-width: 768px) {
  .app { grid-template-columns: 1fr; grid-template-areas: "topbar" "content"; }
  .sidebar {
    position: fixed;
    top: var(--topbar-h);
    left: 0;
    width: var(--sidebar-w);
    transform: translateX(-100%);
    transition: transform var(--transition);
  }
  .sidebar.is-open { transform: translateX(0); box-shadow: var(--shadow-lg); }
  .nav-label { display: inline; }
  .nav-item  { justify-content: flex-start; }
  .main-content { padding: var(--s-4); }
  .topbar-brand .subtitle { display: none; }
  .sidebar-toggle { display: inline-flex; }
  .topbar-brand { align-items: center; }
}

@media (prefers-reduced-motion: reduce) {
  .app, .sidebar, .nav-item, .sidebar-collapse-btn, .sidebar-collapse-btn .nav-icon svg, .stat-card { transition: none; }
}
</style>
