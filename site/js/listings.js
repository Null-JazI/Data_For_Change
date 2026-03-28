/* ============================================================
   JobScope — Listings Page Logic
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  if (!window.JOBS_DATA) return;

  let filtered = [...JOBS_DATA];
  let currentPage = 1;
  const PER_PAGE = 12;

  /* ── DOM refs ── */
  const searchInput  = document.getElementById('searchInput');
  const catFilter    = document.getElementById('catFilter');
  const locFilter    = document.getElementById('locFilter');
  const typeFilter   = document.getElementById('typeFilter');
  const sortSelect   = document.getElementById('sortSelect');
  const grid         = document.getElementById('jobsGrid');
  const resultCount  = document.getElementById('resultCount');
  const pagination   = document.getElementById('pagination');

  /* ── Populate filter dropdowns ── */
  function populateFilters() {
    const categories = [...new Set(JOBS_DATA.map(j => j.category))].sort();
    const locations  = [...new Set(JOBS_DATA.map(j => j.location))].sort();
    const types      = [...new Set(JOBS_DATA.map(j => j.work_type))].sort();

    categories.forEach(c => catFilter.insertAdjacentHTML('beforeend',
      `<option value="${c}">${c}</option>`));
    locations.forEach(l => locFilter.insertAdjacentHTML('beforeend',
      `<option value="${l}">${l}</option>`));
    types.forEach(t => typeFilter.insertAdjacentHTML('beforeend',
      `<option value="${t}">${t}</option>`));
  }

  /* ── Filter & Sort ── */
  function applyFilters() {
    const q    = searchInput.value.toLowerCase().trim();
    const cat  = catFilter.value;
    const loc  = locFilter.value;
    const type = typeFilter.value;
    const sort = sortSelect.value;

    filtered = JOBS_DATA.filter(j => {
      const text = `${j.title} ${j.company} ${j.description} ${j.skills.join(' ')}`.toLowerCase();
      if (q   && !text.includes(q))       return false;
      if (cat  && j.category !== cat)     return false;
      if (loc  && j.location !== loc)     return false;
      if (type && j.work_type !== type)   return false;
      return true;
    });

    if (sort === 'salary-desc') {
      filtered.sort((a, b) => (b.salary_max || 0) - (a.salary_max || 0));
    } else if (sort === 'salary-asc') {
      filtered.sort((a, b) => (a.salary_min || 0) - (b.salary_min || 0));
    } else if (sort === 'date-desc') {
      filtered.sort((a, b) => new Date(b.posted_date) - new Date(a.posted_date));
    } else if (sort === 'company') {
      filtered.sort((a, b) => a.company.localeCompare(b.company));
    }

    currentPage = 1;
    render();
  }

  /* ── Skill colour cycling ── */
  const SKILL_CLASSES = ['', 'teal', 'indigo', 'green'];
  function skillClass(i) { return SKILL_CLASSES[i % SKILL_CLASSES.length]; }

  /* ── Render Cards ── */
  function render() {
    const start = (currentPage - 1) * PER_PAGE;
    const page  = filtered.slice(start, start + PER_PAGE);

    if (resultCount) {
      resultCount.innerHTML =
        `Showing <strong>${Math.min(start + 1, filtered.length)}–${Math.min(start + PER_PAGE, filtered.length)}</strong> of <strong>${filtered.length}</strong> listings`;
    }

    if (page.length === 0) {
      grid.innerHTML = `
        <div style="grid-column:1/-1;text-align:center;padding:60px 0;color:var(--text-muted);">
          <div style="font-size:2.5rem;margin-bottom:12px;">🔍</div>
          <h3 style="margin-bottom:8px;color:var(--text);">No results found</h3>
          <p>Try adjusting your search or clearing the filters.</p>
        </div>`;
      if (pagination) pagination.innerHTML = '';
      return;
    }

    grid.innerHTML = page.map(job => jobCard(job)).join('');
    renderPagination();

    /* Animate cards in */
    grid.querySelectorAll('.job-card').forEach((el, i) => {
      el.style.opacity = '0';
      el.style.transform = 'translateY(12px)';
      setTimeout(() => {
        el.style.transition = 'opacity .3s ease, transform .3s ease';
        el.style.opacity = '1';
        el.style.transform = 'translateY(0)';
      }, i * 40);
    });
  }

  function jobCard(job) {
    const initials = job.company.split(' ').map(w => w[0]).slice(0, 2).join('');
    const color    = logoColor(job.company);
    const typeClass = {
      'Full-time': 'type-full-time',
      'Remote':    'type-remote',
      'Hybrid':    'type-hybrid',
      'Contract':  'type-contract'
    }[job.work_type] || 'type-full-time';

    const skillsHtml = job.skills.slice(0, 4).map((s, i) =>
      `<span class="skill-badge ${skillClass(i)}">${s}</span>`
    ).join('') + (job.skills.length > 4
      ? `<span class="skill-badge" style="background:var(--border-light);color:var(--text-muted);">+${job.skills.length - 4}</span>`
      : '');

    return `
    <div class="job-card fade-in">
      <div class="job-card-header">
        <div class="flex" style="gap:12px;align-items:flex-start;flex:1;">
          <div class="job-logo" style="background:${color}">${initials}</div>
          <div class="job-title-area" style="flex:1;">
            <div class="job-title">${job.title}</div>
            <div class="job-company">${job.company}</div>
          </div>
        </div>
        ${job.salary_display ? `<div class="job-salary">${job.salary_display}</div>` : ''}
      </div>
      <div class="job-meta">
        <span class="job-meta-item">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
          ${job.location}
        </span>
        <span class="job-meta-item">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>
          ${job.category}
        </span>
        <span class="job-meta-item">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          ${JobScope.timeAgo(job.posted_date)}
        </span>
      </div>
      <div class="job-skills">${skillsHtml}</div>
      <p style="font-size:.83rem;color:var(--text-muted);line-height:1.6;margin-bottom:12px;">${job.description.slice(0, 110)}…</p>
      <div class="job-footer">
        <span class="type-badge ${typeClass}">${job.work_type}</span>
        <div style="display:flex;align-items:center;gap:10px;">
          <span class="job-date">via ${job.source}</span>
        </div>
      </div>
    </div>`;
  }

  /* ── Pagination ── */
  function renderPagination() {
    if (!pagination) return;
    const totalPages = Math.ceil(filtered.length / PER_PAGE);
    if (totalPages <= 1) { pagination.innerHTML = ''; return; }

    let html = '<div class="flex" style="gap:6px;justify-content:center;margin-top:32px;">';
    const btn = (label, page, disabled = false, active = false) =>
      `<button onclick="window.JobScope.goPage(${page})"
        style="padding:8px 14px;border:1.5px solid ${active ? 'var(--accent)' : 'var(--border)'};
        background:${active ? 'var(--accent)' : 'var(--card)'};
        color:${active ? '#fff' : 'var(--text)'};
        border-radius:var(--radius-sm);cursor:${disabled ? 'default' : 'pointer'};
        font-family:inherit;font-size:.82rem;font-weight:600;
        opacity:${disabled ? '.4' : '1'};"
        ${disabled ? 'disabled' : ''}>${label}</button>`;

    html += btn('←', currentPage - 1, currentPage === 1);
    for (let p = 1; p <= totalPages; p++) {
      if (totalPages <= 7 || Math.abs(p - currentPage) <= 2 || p === 1 || p === totalPages) {
        html += btn(p, p, false, p === currentPage);
      } else if (Math.abs(p - currentPage) === 3) {
        html += `<span style="padding:8px 4px;color:var(--text-muted);">…</span>`;
      }
    }
    html += btn('→', currentPage + 1, currentPage === totalPages);
    html += '</div>';
    pagination.innerHTML = html;
  }

  window.JobScope = window.JobScope || {};
  window.JobScope.goPage = function (p) {
    const total = Math.ceil(filtered.length / PER_PAGE);
    currentPage = Math.max(1, Math.min(p, total));
    render();
    grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  /* ── Event listeners ── */
  let debounceTimer;
  searchInput && searchInput.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(applyFilters, 220);
  });
  [catFilter, locFilter, typeFilter, sortSelect].forEach(el =>
    el && el.addEventListener('change', applyFilters));

  /* ── Init ── */
  populateFilters();
  applyFilters();
});
