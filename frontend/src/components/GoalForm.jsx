import { useEffect, useState } from 'react'
import { formatGrams, formatKcal, formatMonthLabel, calcCalories } from '../utils/formatters'

export default function GoalForm({ monthKey, proteinGoal, carbGoal, fatGoal, isInherited, sourceMonthKey, onSave }) {
  const [protein, setProtein] = useState(String(proteinGoal))
  const [carbs, setCarbs] = useState(String(carbGoal))
  const [fats, setFats] = useState(String(fatGoal))
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    setProtein(String(proteinGoal))
    setCarbs(String(carbGoal))
    setFats(String(fatGoal))
  }, [proteinGoal, carbGoal, fatGoal, monthKey])

  const proteinGrams = parseFloat(protein) || 0
  const carbGrams = parseFloat(carbs) || 0
  const fatGrams = parseFloat(fats) || 0
  const previewCalories =
    proteinGrams > 0 && carbGrams > 0 && fatGrams > 0
      ? calcCalories(proteinGrams, carbGrams, fatGrams)
      : null

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!proteinGrams || proteinGrams <= 0 || !carbGrams || carbGrams <= 0 || !fatGrams || fatGrams <= 0) {
      return
    }
    setSaving(true)
    try {
      await onSave({
        month_key: monthKey,
        protein_grams: proteinGrams,
        carb_grams: carbGrams,
        fat_grams: fatGrams,
      })
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2>Objetivos — {formatMonthLabel(monthKey)}</h2>
      <p className="muted small">
        Estos valores se aplican a cada día del mes. Configuralos una vez al inicio y
        ajustalos solo si cambia tu plan.
      </p>
      {isInherited && (
        <p className="goal-inherited-note">
          {sourceMonthKey
            ? `Todavía no guardaste objetivos para este mes. Se muestran los de ${formatMonthLabel(sourceMonthKey)}.`
            : 'Todavía no guardaste objetivos para este mes. Se muestran valores por defecto.'}
        </p>
      )}
      <label className="field">
        <span>Proteína por día (g)</span>
        <input
          type="number"
          min="1"
          step="1"
          value={protein}
          onChange={(e) => setProtein(e.target.value)}
        />
      </label>
      <label className="field">
        <span>Carbohidratos por día (g)</span>
        <input
          type="number"
          min="1"
          step="1"
          value={carbs}
          onChange={(e) => setCarbs(e.target.value)}
        />
      </label>
      <label className="field">
        <span>Grasas por día (g)</span>
        <input
          type="number"
          min="1"
          step="1"
          value={fats}
          onChange={(e) => setFats(e.target.value)}
        />
      </label>
      {previewCalories != null && (
        <p className="goal-calories-preview muted">
          Objetivo calórico estimado: <strong>{formatKcal(previewCalories)}</strong>
          <span className="small"> (4 kcal/g proteína y carbohidratos · 9 kcal/g grasas)</span>
        </p>
      )}
      <button type="submit" disabled={saving}>
        {saving ? 'Guardando…' : `Guardar objetivos de ${formatMonthLabel(monthKey)}`}
      </button>
    </form>
  )
}
