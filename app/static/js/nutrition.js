/**
 * Nutrition page — food search + log
 */
let timer = null;

document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('foodSearch');
  const box   = document.getElementById('foodResults');
  if (!input) return;

  input.addEventListener('input', () => {
    clearTimeout(timer);
    const q = input.value.trim();
    if (q.length < 2) { box.classList.add('d-none'); return; }
    timer = setTimeout(() => search(q), 300);
  });

  document.addEventListener('click', e => {
    if (!e.target.closest('.autocomplete-wrap')) box.classList.add('d-none');
  });
});

async function search(q) {
  const box = document.getElementById('foodResults');
  try {
    const data = await ApiClient.get(`/api/v1/nutrition/search?q=${encodeURIComponent(q)}`);
    const results = data.results || [];
    if (!results.length) { box.classList.add('d-none'); return; }
    box.innerHTML = '';
    results.slice(0, 8).forEach(f => {
      const el = document.createElement('div');
      el.className = 'ac-item';
      el.innerHTML = `<i class="bi bi-egg-fried"></i><span>${f.food_name}</span>`;
      el.addEventListener('click', () => logFood(f.food_name));
      box.appendChild(el);
    });
    box.classList.remove('d-none');
  } catch { box.classList.add('d-none'); }
}

async function logFood(name) {
  document.getElementById('foodResults').classList.add('d-none');
  document.getElementById('foodSearch').value = '';
  const meal = document.getElementById('activeMeal')?.value || 'snack';

  try {
    const { items } = await ApiClient.post('/api/v1/nutrition/lookup', { query: name });
    if (!items?.length) { Toast.warning("Couldn't find nutrition data for that item."); return; }
    const item = items[0];
    const today = new Date().toISOString().split('T')[0];

    await ApiClient.post('/api/v1/nutrition', {
      food_name: item.food_name, nutritionix_food_id: item.nutritionix_food_id,
      calories: item.calories, protein_g: item.protein_g,
      carbs_g: item.carbs_g, fat_g: item.fat_g,
      log_date: today, meal_type: meal,
    });
    Toast.success(`${item.food_name} logged!`);
    setTimeout(() => location.reload(), 700);
  } catch (err) { Toast.error('Could not log food: ' + err.message); }
}
