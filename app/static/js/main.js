/* ─── Sidebar toggle (mobile) ─── */
const hamburger = document.getElementById('hamburger');
const sidebar = document.querySelector('.sidebar');
if (hamburger && sidebar) {
  hamburger.addEventListener('click', () => sidebar.classList.toggle('open'));
  document.addEventListener('click', (e) => {
    if (!sidebar.contains(e.target) && !hamburger.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

/* ─── Auto-dismiss flash messages ─── */
document.querySelectorAll('.alert').forEach(alert => {
  const btn = alert.querySelector('.alert-close');
  if (btn) btn.addEventListener('click', () => alert.remove());
  setTimeout(() => { if (alert.parentNode) alert.remove(); }, 6000);
});

/* ─── Confirm before delete ─── */
document.querySelectorAll('form[data-confirm]').forEach(form => {
  form.addEventListener('submit', e => {
    const msg = form.dataset.confirm || 'Are you sure you want to delete this record?';
    if (!confirm(msg)) e.preventDefault();
  });
});

/* ─── Highlight active nav item ─── */
const currentPath = window.location.pathname;
document.querySelectorAll('.nav-item').forEach(link => {
  const href = link.getAttribute('href');
  if (href && href !== '/' && currentPath.startsWith(href)) {
    link.classList.add('active');
  } else if (href === '/' && currentPath === '/') {
    link.classList.add('active');
  }
});

/* ─── Live search filter (client-side) ─── */
const filterInput = document.getElementById('liveFilter');
if (filterInput) {
  filterInput.addEventListener('input', function () {
    const q = this.value.toLowerCase();
    document.querySelectorAll('tbody tr').forEach(row => {
      row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });
}

/* ─── Smooth stat counter animation ─── */
document.querySelectorAll('.stat-value[data-target]').forEach(el => {
  const target = parseInt(el.dataset.target, 10);
  let count = 0;
  const step = Math.max(1, Math.ceil(target / 30));
  const timer = setInterval(() => {
    count = Math.min(count + step, target);
    el.textContent = count.toLocaleString();
    if (count >= target) clearInterval(timer);
  }, 30);
});
