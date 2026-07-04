/**
 * Dashboard charts — activity bar chart + calories trend line chart
 */
document.addEventListener('DOMContentLoaded', async () => {
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  const gridColor = isDark ? 'rgba(255,255,255,.06)' : 'rgba(0,0,0,.05)';
  const textColor = isDark ? '#94a3b8' : '#64748b';

  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = textColor;

  await Promise.all([renderActivityChart(gridColor, textColor), renderCaloriesChart(gridColor, textColor)]);
});

async function renderActivityChart(gridColor, textColor) {
  const canvas = document.getElementById('activityChart');
  if (!canvas) return;

  let data;
  try { data = await ApiClient.get('/api/v1/workouts/summary'); }
  catch { canvas.replaceWith(Object.assign(document.createElement('p'), { textContent: 'Could not load activity data.', className: 'text-muted' })); return; }

  new Chart(canvas, {
    type: 'bar',
    data: {
      labels: data.labels.map(d => { const dt = new Date(d); return dt.toLocaleDateString('en', { month: 'short', day: 'numeric' }); }),
      datasets: [{
        label: 'Workouts',
        data: data.counts,
        backgroundColor: 'rgba(99,102,241,.75)',
        hoverBackgroundColor: '#6366f1',
        borderRadius: 5,
        borderSkipped: false,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: { legend: { display: false }, tooltip: {
        backgroundColor: '#0f172a', titleColor: '#fff', bodyColor: '#94a3b8',
        padding: 10, cornerRadius: 8,
      }},
      scales: {
        x: { grid: { display: false }, ticks: { maxTicksLimit: 8, color: textColor } },
        y: { beginAtZero: true, ticks: { precision: 0, color: textColor }, grid: { color: gridColor } }
      }
    }
  });
}

async function renderCaloriesChart(gridColor, textColor) {
  const canvas = document.getElementById('caloriesChart');
  if (!canvas) return;

  let data;
  try { data = await ApiClient.get('/api/v1/nutrition/summary'); }
  catch { return; }

  new Chart(canvas, {
    type: 'line',
    data: {
      labels: data.labels.map(d => { const dt = new Date(d); return dt.toLocaleDateString('en', { month: 'short', day: 'numeric' }); }),
      datasets: [{
        label: 'Calories',
        data: data.totals,
        borderColor: '#10b981',
        backgroundColor: 'rgba(16,185,129,.08)',
        borderWidth: 2.5,
        pointBackgroundColor: '#10b981',
        pointRadius: 3, pointHoverRadius: 5,
        tension: .4, fill: true,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: { legend: { display: false }, tooltip: {
        backgroundColor: '#0f172a', titleColor: '#fff', bodyColor: '#94a3b8',
        padding: 10, cornerRadius: 8,
      }},
      scales: {
        x: { grid: { display: false }, ticks: { maxTicksLimit: 7, color: textColor } },
        y: { beginAtZero: true, ticks: { color: textColor }, grid: { color: gridColor } }
      }
    }
  });
}
