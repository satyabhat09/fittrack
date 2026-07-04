/**
 * FitTrack Core App JS
 * Toast notifications, dark mode, sidebar, skeleton loading
 */

// ── TOAST SYSTEM ──────────────────────────────────────────────
const Toast = (() => {
  let stack = null;

  function getStack() {
    if (!stack) {
      stack = document.createElement('div');
      stack.className = 'toast-stack';
      document.body.appendChild(stack);
    }
    return stack;
  }

  function show(message, type = 'info', duration = 3500) {
    const icons = { success: 'bi-check-circle-fill', danger: 'bi-exclamation-circle-fill', info: 'bi-info-circle-fill', warning: 'bi-exclamation-triangle-fill' };
    const el = document.createElement('div');
    el.className = `toast-item ${type}`;
    el.innerHTML = `<i class="bi ${icons[type] || icons.info}"></i><span style="flex:1">${message}</span><button onclick="this.parentElement.remove()" style="background:none;border:none;color:inherit;cursor:pointer;opacity:.6;font-size:1.1rem;padding:0;line-height:1">×</button>`;
    getStack().appendChild(el);
    setTimeout(() => { el.style.opacity='0'; el.style.transform='translateY(8px)'; el.style.transition='.25s'; setTimeout(()=>el.remove(), 300); }, duration);
  }

  return { show, success: m=>show(m,'success'), error: m=>show(m,'danger'), info: m=>show(m,'info'), warning: m=>show(m,'warning') };
})();

// ── DARK MODE ─────────────────────────────────────────────────
const ThemeManager = (() => {
  function apply(dark) {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    const btn = document.getElementById('themeToggle');
    if (btn) btn.classList.toggle('on', dark);
    localStorage.setItem('ft-theme', dark ? 'dark' : 'light');
  }

  function init() {
    const saved = localStorage.getItem('ft-theme');
    const bodyDark = document.body.dataset.dark === 'true';
    apply(saved ? saved === 'dark' : bodyDark);

    const btn = document.getElementById('themeToggle');
    if (btn) {
      btn.addEventListener('click', async () => {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        apply(!isDark);
        try {
          await fetch('/profile/theme', { method: 'POST', credentials: 'same-origin' });
        } catch {}
      });
    }
  }
  return { init, apply };
})();

// ── SIDEBAR ───────────────────────────────────────────────────
const Sidebar = (() => {
  function init() {
    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;

    // Collapse button
    const collapseBtn = document.getElementById('sidebarCollapseBtn');
    if (collapseBtn) {
      const collapsed = localStorage.getItem('ft-sidebar') === 'collapsed';
      if (collapsed) sidebar.classList.add('collapsed');
      collapseBtn.addEventListener('click', () => {
        sidebar.classList.toggle('collapsed');
        localStorage.setItem('ft-sidebar', sidebar.classList.contains('collapsed') ? 'collapsed' : 'open');
      });
    }

    // Mobile toggle
    const mobileBtn = document.getElementById('sidebarMobileBtn');
    if (mobileBtn) {
      mobileBtn.addEventListener('click', () => sidebar.classList.toggle('mobile-open'));
      document.addEventListener('click', e => {
        if (!sidebar.contains(e.target) && !mobileBtn.contains(e.target)) sidebar.classList.remove('mobile-open');
      });
    }

    // Strava sync
    const stravaBtn = document.getElementById('stravaSync');
    if (stravaBtn) {
      stravaBtn.addEventListener('click', async e => {
        e.preventDefault();
        stravaBtn.innerHTML = '<i class="bi bi-arrow-repeat nav-spin"></i><span class="nav-label">Syncing…</span>';
        try {
          const r = await fetch('/integrations/strava/sync', { method: 'POST' });
          const d = await r.json();
          if (d.success) { Toast.success(`Synced ${d.created} activities!`); setTimeout(()=>location.reload(), 1000); }
          else Toast.error(d.error || 'Sync failed');
        } catch { Toast.error('Sync failed'); }
        finally { stravaBtn.innerHTML = '<i class="bi bi-strava"></i><span class="nav-label">Sync Strava</span>'; }
      });
    }
  }
  return { init };
})();

// ── AUTO-DISMISS FLASHES ──────────────────────────────────────
function initFlashAlerts() {
  document.querySelectorAll('.alert').forEach(el => {
    const btn = el.querySelector('.alert-dismiss');
    if (btn) btn.addEventListener('click', () => el.remove());
    setTimeout(() => { el.style.opacity='0'; el.style.transition='.3s'; setTimeout(()=>el.remove(),300); }, 4000);
  });
}

// ── INIT ──────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  ThemeManager.init();
  Sidebar.init();
  initFlashAlerts();
});

// Add spin animation
const style = document.createElement('style');
style.textContent = '.nav-spin { animation: spin .8s linear infinite; display: inline-block; } @keyframes spin { to { transform: rotate(360deg); } }';
document.head.appendChild(style);
