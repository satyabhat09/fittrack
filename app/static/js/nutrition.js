/**
 * Nutrition page: search-as-you-type via Nutritionix instant search,
 * then a natural-language lookup to get full macros before logging.
 */
let searchDebounceTimer = null;

document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.getElementById("foodSearch");
  const resultsBox = document.getElementById("foodResults");

  searchInput.addEventListener("input", () => {
    clearTimeout(searchDebounceTimer);
    const query = searchInput.value.trim();
    if (query.length < 2) {
      resultsBox.classList.add("d-none");
      return;
    }
    searchDebounceTimer = setTimeout(() => runFoodSearch(query), 300);
  });

  document.getElementById("logsList").addEventListener("click", async (e) => {
    const btn = e.target.closest(".delete-log-btn");
    if (!btn) return;
    const id = btn.dataset.id;
    try {
      await ApiClient.del(`/api/v1/nutrition/${id}`);
      btn.closest("[data-log-id]").remove();
    } catch (err) {
      alert("Couldn't delete entry: " + err.message);
    }
  });
});

async function runFoodSearch(query) {
  const resultsBox = document.getElementById("foodResults");
  try {
    const data = await ApiClient.get(`/api/v1/nutrition/search?q=${encodeURIComponent(query)}`);
    renderResults(data.results || []);
  } catch (err) {
    resultsBox.classList.add("d-none");
  }
}

function renderResults(results) {
  const resultsBox = document.getElementById("foodResults");
  if (!results.length) {
    resultsBox.classList.add("d-none");
    return;
  }

  resultsBox.innerHTML = "";
  results.slice(0, 8).forEach((food) => {
    const item = document.createElement("div");
    item.className = "item";
    item.textContent = food.food_name;
    item.addEventListener("click", () => logFood(food.food_name));
    resultsBox.appendChild(item);
  });
  resultsBox.classList.remove("d-none");
}

async function logFood(foodName) {
  document.getElementById("foodResults").classList.add("d-none");
  document.getElementById("foodSearch").value = "";

  try {
    const { items } = await ApiClient.post("/api/v1/nutrition/lookup", { query: foodName });
    if (!items.length) {
      alert("Couldn't find nutrition data for that item.");
      return;
    }
    const item = items[0];
    const today = new Date().toISOString().split("T")[0];

    await ApiClient.post("/api/v1/nutrition", {
      food_name: item.food_name,
      nutritionix_food_id: item.nutritionix_food_id,
      calories: item.calories,
      protein_g: item.protein_g,
      carbs_g: item.carbs_g,
      fat_g: item.fat_g,
      log_date: today,
      meal_type: currentMealGuess(),
    });

    window.location.reload();
  } catch (err) {
    alert("Couldn't log food: " + err.message);
  }
}

function currentMealGuess() {
  const hour = new Date().getHours();
  if (hour < 11) return "breakfast";
  if (hour < 16) return "lunch";
  if (hour < 21) return "dinner";
  return "snack";
}
