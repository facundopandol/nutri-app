import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import { formatDateLabel, todayISO } from '../utils/formatters'

export function useNutritionTracker() {
  const [today, setToday] = useState(todayISO())
  const [goalMeta, setGoalMeta] = useState(null)
  const [meals, setMeals] = useState([])
  const [summary, setSummary] = useState(null)
  const [suggestions, setSuggestions] = useState({ protein: [], carbs: [], fats: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const refresh = useCallback(async () => {
    setError(null)
    const date = todayISO()
    setToday(date)
    const [goalData, mealsData, summaryData, suggestionsData] = await Promise.all([
      api.getGoal(date),
      api.getMeals(date),
      api.getSummary(date),
      api.getSuggestions(date),
    ])
    setGoalMeta(goalData)
    setMeals(mealsData)
    setSummary(summaryData)
    setSuggestions(suggestionsData)
  }, [])

  useEffect(() => {
    setLoading(true)
    refresh()
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [refresh])

  const setGoal = async (goals) => {
    await api.setGoal(goals)
    await refresh()
  }

  const addMeal = async (food_id, quantity) => {
    await api.addMeal({ food_id, ...quantity, meal_date: todayISO() })
    await refresh()
  }

  const addMealFromSuggestion = async (food_id, quantity) => {
    const payload =
      quantity.units_consumed != null
        ? { units_consumed: quantity.units_consumed }
        : { grams_consumed: quantity.grams_consumed ?? quantity }
    await addMeal(food_id, payload)
  }

  const updateMeal = async (id, name, protein_grams, carb_grams, fat_grams) => {
    await api.updateMeal(id, { name, protein_grams, carb_grams, fat_grams })
    await refresh()
  }

  const deleteMeal = async (id) => {
    await api.deleteMeal(id)
    await refresh()
  }

  return {
    today,
    dateLabel: formatDateLabel(today),
    goalMeta,
    meals,
    summary,
    suggestions,
    loading,
    error,
    setGoal,
    addMeal,
    addMealFromSuggestion,
    updateMeal,
    deleteMeal,
    refresh,
  }
}

export const useProteinTracker = useNutritionTracker
