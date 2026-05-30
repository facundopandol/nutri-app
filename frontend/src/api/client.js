const API_BASE = import.meta.env.VITE_API_URL ?? ''

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    const detail = error.detail
    const message = Array.isArray(detail)
      ? detail.map((d) => d.msg).join(', ')
      : detail ?? 'Error en la solicitud'
    throw new Error(message)
  }

  if (response.status === 204) return null
  return response.json()
}

export const api = {
  getGoal: (date) => request(`/api/goal?date=${date}`),
  setGoal: (goals) =>
    request('/api/goal', { method: 'PUT', body: JSON.stringify(goals) }),
  getFoods: (q = '') => request(`/api/foods?q=${encodeURIComponent(q)}`),
  calculateProtein: (food_id, grams_consumed) =>
    request('/api/foods/calculate', {
      method: 'POST',
      body: JSON.stringify({ food_id, grams_consumed }),
    }),
  searchUsda: (q) => request(`/api/foods/search/usda?q=${encodeURIComponent(q)}`),
  importFood: (fdc_id) =>
    request('/api/foods/import', { method: 'POST', body: JSON.stringify({ fdc_id }) }),
  getMeals: (date) => request(`/api/meals?date=${date}`),
  addMeal: (payload) =>
    request('/api/meals', { method: 'POST', body: JSON.stringify(payload) }),
  deleteMeal: (id) => request(`/api/meals/${id}`, { method: 'DELETE' }),
  updateMeal: (id, payload) =>
    request(`/api/meals/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  getSummary: (date) => request(`/api/meals/summary?date=${date}`),
  getHistory: (month) => request(`/api/meals/history?month=${month}`),
  getSuggestions: (date) => request(`/api/suggestions?date=${date}`),
}
