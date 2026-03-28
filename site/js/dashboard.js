/* ============================================================
   JobScope — Dashboard Charts (Chart.js)
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  if (!window.DASHBOARD_STATS) return;
  const D = DASHBOARD_STATS;

  /* ── Colour palette ── */
  const BLUE   = '#2563eb';
  const TEAL   = '#0d9488';
  const INDIGO = '#4f46e5';
  const GRAD_BLUE_TEAL = ctx => {
    const g = ctx.chart.ctx.createLinearGradient(0, 0, ctx.chart.width, 0);
    g.addColorStop(0, '#2563eb');
    g.addColorStop(1, '#0d9488');
    return g;
  };

  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = '#64748b';
  Chart.defaults.plugins.legend.display = false;

  const sharedTooltip = {
    backgroundColor: 'rgba(15,23,42,.92)',
    titleColor: '#f1f5f9',
    bodyColor: '#94a3b8',
    borderColor: 'rgba(255,255,255,.08)',
    borderWidth: 1,
    padding: 12,
    cornerRadius: 8,
    titleFont: { weight: '700', size: 13 },
    bodyFont:  { size: 12 }
  };

  /* ── Populate stat cards ── */
  function setEl(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  setEl('stat-total-jobs',    D.total_jobs.toLocaleString());
  setEl('stat-companies',     D.unique_companies.toLocaleString());
  setEl('stat-locations',     D.unique_locations.toLocaleString());
  setEl('stat-avg-salary',    '$' + (D.avg_salary / 1000).toFixed(0) + 'K');
  setEl('stat-top-role',      D.most_common_role);
  setEl('stat-top-skill',     D.most_requested_skill);
  setEl('stat-top-location',  D.top_hiring_location);

  /* Animate counters */
  ['stat-total-jobs','stat-companies','stat-locations'].forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    const raw = parseInt(el.textContent.replace(/,/g,''), 10);
    JobScope.animateCounter(el, raw);
  });

  /* ── 1. Top Job Titles (Horizontal Bar) ── */
  const titlesCtx = document.getElementById('chartTitles');
  if (titlesCtx) {
    const labels = D.top_job_titles.map(d => d.title);
    const data   = D.top_job_titles.map(d => d.count);
    new Chart(titlesCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: labels.map((_, i) =>
            i < 3 ? BLUE : i < 6 ? '#3b82f6' : '#93c5fd'),
          borderRadius: 6,
          borderSkipped: false,
          barThickness: 18
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            ...sharedTooltip,
            callbacks: {
              label: ctx => `  ${ctx.parsed.x} postings`
            }
          }
        },
        scales: {
          x: {
            grid: { color: 'rgba(226,232,240,.5)', drawBorder: false },
            ticks: { font: { size: 11 } }
          },
          y: {
            grid: { display: false },
            ticks: { font: { size: 12, weight: '500' } }
          }
        }
      }
    });
  }

  /* ── 2. Top Skills (Horizontal Bar — gradient) ── */
  const skillsCtx = document.getElementById('chartSkills');
  if (skillsCtx) {
    const top12  = D.top_skills.slice(0, 12);
    const labels = top12.map(d => d.skill);
    const data   = top12.map(d => d.count);
    const colors = top12.map((_, i) => {
      const t = i / (top12.length - 1);
      const r = Math.round(37  + (13  - 37)  * t);
      const g = Math.round(99  + (148 - 99)  * t);
      const b = Math.round(235 + (136 - 235) * t);
      return `rgb(${r},${g},${b})`;
    });
    new Chart(skillsCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: colors,
          borderRadius: 6,
          borderSkipped: false,
          barThickness: 16
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            ...sharedTooltip,
            callbacks: {
              label: ctx => `  ${ctx.parsed.x} job postings`
            }
          }
        },
        scales: {
          x: {
            grid: { color: 'rgba(226,232,240,.5)', drawBorder: false },
            ticks: { font: { size: 11 } }
          },
          y: {
            grid: { display: false },
            ticks: { font: { size: 12, weight: '500' } }
          }
        }
      }
    });
  }

  /* ── 3. Jobs by Location (Vertical Bar) ── */
  const locCtx = document.getElementById('chartLocations');
  if (locCtx) {
    const labels = D.top_locations.map(d => d.location.replace(', ', '\n'));
    const data   = D.top_locations.map(d => d.count);
    new Chart(locCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: INDIGO,
          borderRadius: 6,
          borderSkipped: false,
          barThickness: 30
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            ...sharedTooltip,
            callbacks: {
              label: ctx => `  ${ctx.parsed.y} postings`
            }
          }
        },
        scales: {
          y: {
            grid:  { color: 'rgba(226,232,240,.5)', drawBorder: false },
            ticks: { font: { size: 11 } }
          },
          x: {
            grid:  { display: false },
            ticks: { font: { size: 10 }, maxRotation: 30 }
          }
        }
      }
    });
  }

  /* ── 4. Salary Distribution (Bar histogram) ── */
  const salCtx = document.getElementById('chartSalary');
  if (salCtx) {
    const labels = D.salary_distribution.map(d => d.range);
    const data   = D.salary_distribution.map(d => d.count);
    new Chart(salCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: data.map((v, i) =>
            i === data.indexOf(Math.max(...data))
              ? TEAL
              : 'rgba(13,148,136,.45)'),
          borderRadius: 6,
          borderSkipped: false,
          barThickness: 36
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            ...sharedTooltip,
            callbacks: {
              label: ctx => `  ${ctx.parsed.y} listings with salary data`
            }
          }
        },
        scales: {
          y: {
            grid:  { color: 'rgba(226,232,240,.5)', drawBorder: false },
            ticks: { font: { size: 11 } }
          },
          x: {
            grid:  { display: false },
            ticks: { font: { size: 11 }, maxRotation: 20 }
          }
        }
      }
    });
  }

  /* ── 5. Posting Trends (Line) ── */
  const trendCtx = document.getElementById('chartTrends');
  if (trendCtx) {
    const labels = D.posting_trends.map(d => d.week);
    const data   = D.posting_trends.map(d => d.count);
    new Chart(trendCtx, {
      type: 'line',
      data: {
        labels,
        datasets: [{
          data,
          borderColor: BLUE,
          borderWidth: 2.5,
          pointBackgroundColor: BLUE,
          pointRadius: 4,
          pointHoverRadius: 6,
          tension: 0.4,
          fill: true,
          backgroundColor: ctx => {
            const g = ctx.chart.ctx.createLinearGradient(0, 0, 0, 220);
            g.addColorStop(0, 'rgba(37,99,235,.2)');
            g.addColorStop(1, 'rgba(37,99,235,.0)');
            return g;
          }
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            ...sharedTooltip,
            callbacks: {
              label: ctx => `  ${ctx.parsed.y} new postings`
            }
          }
        },
        scales: {
          y: {
            grid:  { color: 'rgba(226,232,240,.5)', drawBorder: false },
            ticks: { font: { size: 11 } },
            beginAtZero: false
          },
          x: {
            grid:  { display: false },
            ticks: { font: { size: 11 }, maxRotation: 25 }
          }
        }
      }
    });
  }

  /* ── 6. Category Breakdown (Doughnut) ── */
  const catCtx = document.getElementById('chartCategories');
  if (catCtx) {
    const cats = {};
    JOBS_DATA.forEach(j => { cats[j.category] = (cats[j.category] || 0) + 1; });
    const sorted = Object.entries(cats).sort((a, b) => b[1] - a[1]);
    const labels = sorted.map(e => e[0]);
    const data   = sorted.map(e => e[1]);
    const palette = ['#2563eb','#0d9488','#4f46e5','#d97706','#dc2626','#7c3aed','#059669'];
    new Chart(catCtx, {
      type: 'doughnut',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: palette,
          borderWidth: 0,
          hoverOffset: 8
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '68%',
        plugins: {
          legend: {
            display: true,
            position: 'bottom',
            labels: {
              padding: 16,
              usePointStyle: true,
              pointStyle: 'circle',
              font: { size: 12 }
            }
          },
          tooltip: {
            ...sharedTooltip,
            callbacks: {
              label: ctx => `  ${ctx.label}: ${ctx.parsed} listings`
            }
          }
        }
      }
    });
  }
});
