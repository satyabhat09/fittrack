/**
 * New Workout page — exercise autocomplete + save
 */
let exercises = [];
let timer = null;

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('workoutDate').valueAsDate = new Date();

  const input = document.getElementById('exerciseSearch');
  const box   = document.getElementById('exerciseResults');

  input.addEventListener('input', () => {
    clearTimeout(timer);
    const q = input.value.trim();
    if (q.length < 2) { box.classList.add('d-none'); return; }
    timer = setTimeout(() => search(q), 300);
  });

  document.addEventListener('click', e => {
    if (!e.target.closest('.autocomplete-wrap')) box.classList.add('d-none');
  });

  document.getElementById('workoutForm').addEventListener('submit', save);
});

async function search(q) {
  const box = document.getElementById('exerciseResults');
  try {
    const data = await ApiClient.get(`/api/v1/workouts/exercise-search?q=${encodeURIComponent(q)}`);
    const results = data.results || [];
    if (!results.length) { box.classList.add('d-none'); return; }
    box.innerHTML = '';
    results.slice(0, 8).forEach(ex => {
      const el = document.createElement('div');
      el.className = 'ac-item';
      el.innerHTML = `<i class="bi bi-lightning-charge"></i><div><div style="font-weight:600">${ex.name}</div><div style="font-size:.75rem;color:var(--tx-3)">${ex.target || ''} · ${ex.equipment || ''}</div></div>`;
      el.addEventListener('click', () => add(ex));
      box.appendChild(el);
    });
    box.classList.remove('d-none');
  } catch { box.classList.add('d-none'); }
}

function add(ex) {
  exercises.push({ exercise_db_id: ex.id, exercise_name: ex.name, sets: 3, reps: 10, weight_kg: null });
  document.getElementById('exerciseSearch').value = '';
  document.getElementById('exerciseResults').classList.add('d-none');
  render();
}

function render() {
  const list  = document.getElementById('exerciseList');
  const empty = document.getElementById('exEmpty');
  list.innerHTML = '';
  empty.style.display = exercises.length ? 'none' : '';

  exercises.forEach((ex, idx) => {
    const card = document.createElement('div');
    card.className = 'exercise-card';
    card.innerHTML = `
      <div class="exercise-card-name">
        <span><i class="bi bi-lightning-charge-fill text-brand" style="margin-right:.3rem"></i>${ex.exercise_name}</span>
        <button type="button" class="btn btn-ghost btn-sm" style="color:var(--danger);padding:0 .25rem" data-remove="${idx}">
          <i class="bi bi-x-circle"></i> Remove
        </button>
      </div>
      <div class="ex-set-grid">
        <div>
          <label class="form-label" style="font-size:.76rem">Sets</label>
          <input type="number" class="form-control form-control-sm" value="${ex.sets}" min="0" data-f="sets" data-i="${idx}">
        </div>
        <div>
          <label class="form-label" style="font-size:.76rem">Reps</label>
          <input type="number" class="form-control form-control-sm" value="${ex.reps}" min="0" data-f="reps" data-i="${idx}">
        </div>
        <div>
          <label class="form-label" style="font-size:.76rem">Weight (kg)</label>
          <input type="number" class="form-control form-control-sm" placeholder="—" step="0.5" data-f="weight_kg" data-i="${idx}">
        </div>
      </div>`;
    list.appendChild(card);
  });

  list.querySelectorAll('input[data-f]').forEach(inp => {
    inp.addEventListener('change', e => {
      exercises[+e.target.dataset.i][e.target.dataset.f] = e.target.value ? +e.target.value : null;
    });
  });
  list.querySelectorAll('[data-remove]').forEach(btn => {
    btn.addEventListener('click', e => { exercises.splice(+e.currentTarget.dataset.remove, 1); render(); });
  });
}

async function save(e) {
  e.preventDefault();
  const btn = e.target.querySelector('[type="submit"]');
  const payload = {
    name: document.getElementById('name').value.trim(),
    workout_date: document.getElementById('workoutDate').value,
    duration_minutes: +document.getElementById('duration').value || 0,
    notes: document.getElementById('notes').value.trim(),
    exercises,
  };
  if (!payload.name || !payload.workout_date) { Toast.warning('Please fill in the name and date.'); return; }

  btn.disabled = true;
  btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Saving…';
  try {
    await ApiClient.post('/api/v1/workouts', payload);
    Toast.success('Workout saved!');
    setTimeout(() => window.location.href = '/workouts/', 600);
  } catch (err) {
    Toast.error('Could not save: ' + err.message);
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-check-circle-fill"></i> Save Workout';
  }
}
