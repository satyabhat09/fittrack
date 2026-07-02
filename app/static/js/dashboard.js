/**
 * Dashboard page logic: loads the 30-day workout summary into Chart.js
 * and wires up the manual Strava sync button.
 */
document.addEventListener("DOMContentLoaded", async () => {
  await renderWorkoutsChart();

  const syncBtn = document.getElementById("syncStravaBtn");
  if (syncBtn) {
    syncBtn.addEventListener("click", async () => {
      syncBtn.disabled = true;
      syncBtn.innerHTML = '<i class="bi bi-arrow-repeat"></i> Syncing...';
      try {
        const res = await fetch("/integrations/strava/sync", { method: "POST" });
        const data = await res.json();
        if (data.success) {
          window.location.reload();
        } else {
          alert(data.error || "Sync failed.");
        }
      } catch (err) {
        alert("Sync failed: " + err.message);
      } finally {
        syncBtn.disabled = false;
        syncBtn.innerHTML = '<i class="bi bi-arrow-repeat"></i> Sync Strava';
      }
    });
  }
});

async function renderWorkoutsChart() {
  const canvas = document.getElementById("workoutsChart");
  if (!canvas) return;

  let summary;
  try {
    summary = await ApiClient.get("/api/v1/workouts/summary");
  } catch (err) {
    canvas.replaceWith(document.createTextNode("Couldn't load workout data."));
    return;
  }

  new Chart(canvas, {
    type: "bar",
    data: {
      labels: summary.labels,
      datasets: [
        {
          label: "Workouts",
          data: summary.counts,
          backgroundColor: "rgba(13, 110, 253, 0.7)",
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      scales: {
        y: { beginAtZero: true, ticks: { precision: 0 } },
      },
      plugins: { legend: { display: false } },
    },
  });
}
