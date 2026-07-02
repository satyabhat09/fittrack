/**
 * New Workout page JS — exercise autocomplete + form submit.
 */
let selectedExercises = [];
let debounceTimer = null;

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("workoutDate").valueAsDate = new Date();

  const searchInput = document.getElementById("exerciseSearch");
  const resultsBox  = document.getElementById("exerciseResults");

  searchInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    const q = searchInput.value.trim();
    if (q.length < 2) { resultsBox.classList.add("d-none"); return; }
    debounceTimer = setTimeout(() => runSearch(q), 300);
  });

  // Close dropdown when clicking outside
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".autocomplete-wrap")) resultsBox.classList.add("d-none");
  });

  document.getElementById("workoutForm").addEventListener("submit", submitWorkout);
});

async function runSearch(q) {
  const resultsBox = document.getElementById("exerciseResults");
  try {
    const data = await ApiClient.get(`/api/v1/workouts/exercise-search?q=${encodeURIComponent(q)}`);
    renderResults(data.results || []);
  } catch { resultsBox.classList.add("d-none"); }
}

function renderResults(results) {
  const resultsBox = document.getElementById("exerciseResults");
  if (!results.length) { resultsBox.classList.add("d-none"); return; }
  resultsBox.innerHTML = "";
  results.slice(0, 8).forEach(ex => {
    const item = document.createElement("div");
    item.className = "item";
    item.innerHTML = `<i class="bi bi-lightning-charge"></i> <strong>${ex.name}</strong> <span style="margin-left:auto;color:var(--text-muted);font-size:.78rem">${ex.target || ''}</span>`;
    item.addEventListener("click", () => addExercise(ex));
    resultsBox.appendChild(item);
  });
  resultsBox.classList.remove("d-none");
}

function addExercise(ex) {
  selectedExercises.push({
    exercise_db_id: ex.id,
    exercise_name: ex.name,
    sets: 3, reps: 10, weight_kg: null,
  });
  document.getElementById("exerciseSearch").value = "";
  document.getElementById("exerciseResults").classList.add("d-none");
  renderExerciseList();
}

function renderExerciseList() {
  const container  = document.getElementById("exerciseList");
  const emptyHint  = document.getElementById("exerciseEmptyHint");
  container.innerHTML = "";

  if (selectedExercises.length === 0) {
    emptyHint.style.display = "";
    return;
  }
  emptyHint.style.display = "none";

  selectedExercises.forEach((ex, idx) => {
    const entry = document.createElement("div");
    entry.className = "exercise-entry";
    entry.innerHTML = `
      <div class="exercise-entry-name">
        <span><i class="bi bi-lightning-charge-fill" style="color:var(--primary);margin-right:.3rem"></i>${ex.exercise_name}</span>
        <button type="button" class="btn btn-sm" style="color:var(--danger);background:none;border:none;cursor:pointer;padding:0" data-remove="${idx}">
          <i class="bi bi-x-circle"></i> Remove
        </button>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:.625rem">
        <div>
          <label class="form-label" style="font-size:.78rem">Sets</label>
          <input type="number" class="form-control form-control-sm" value="${ex.sets}" min="0" data-field="sets" data-idx="${idx}">
        </div>
        <div>
          <label class="form-label" style="font-size:.78rem">Reps</label>
          <input type="number" class="form-control form-control-sm" value="${ex.reps}" min="0" data-field="reps" data-idx="${idx}">
        </div>
        <div>
          <label class="form-label" style="font-size:.78rem">Weight (kg)</label>
          <input type="number" class="form-control form-control-sm" placeholder="—" step="0.5" data-field="weight_kg" data-idx="${idx}">
        </div>
      </div>
    `;
    container.appendChild(entry);
  });

  container.querySelectorAll("input[data-field]").forEach(input => {
    input.addEventListener("change", e => {
      const idx   = parseInt(e.target.dataset.idx, 10);
      const field = e.target.dataset.field;
      selectedExercises[idx][field] = e.target.value ? Number(e.target.value) : null;
    });
  });

  container.querySelectorAll("button[data-remove]").forEach(btn => {
    btn.addEventListener("click", e => {
      selectedExercises.splice(parseInt(e.currentTarget.dataset.remove, 10), 1);
      renderExerciseList();
    });
  });
}

async function submitWorkout(event) {
  event.preventDefault();
  const submitBtn = event.target.querySelector('[type="submit"]');

  const payload = {
    name:             document.getElementById("name").value.trim(),
    workout_date:     document.getElementById("workoutDate").value,
    duration_minutes: Number(document.getElementById("duration").value) || 0,
    notes:            document.getElementById("notes").value.trim(),
    exercises:        selectedExercises,
  };

  if (!payload.name || !payload.workout_date) {
    alert("Please fill in the workout name and date.");
    return;
  }

  submitBtn.disabled = true;
  submitBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Saving…';

  try {
    await ApiClient.post("/api/v1/workouts", payload);
    window.location.href = "/workouts/";
  } catch (err) {
    alert("Couldn't save workout: " + err.message);
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<i class="bi bi-check-circle"></i> Save Workout';
  }
}
