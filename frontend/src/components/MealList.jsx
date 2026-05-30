import { useState } from 'react'
import { formatGrams, formatKcal, calcCalories } from '../utils/formatters'

function MealEditForm({ meal, onSave, onCancel }) {
  const [name, setName] = useState(meal.name)
  const [protein, setProtein] = useState(String(meal.protein_grams))
  const [carbs, setCarbs] = useState(String(meal.carb_grams ?? 0))
  const [fats, setFats] = useState(String(meal.fat_grams ?? 0))
  const [saving, setSaving] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    const proteinGrams = parseFloat(protein)
    const carbGrams = parseFloat(carbs)
    const fatGrams = parseFloat(fats)
    if (!name.trim() || !proteinGrams || proteinGrams <= 0 || carbGrams < 0 || fatGrams < 0) return
    setSaving(true)
    try {
      await onSave(meal.id, name.trim(), proteinGrams, carbGrams, fatGrams)
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className="meal-edit" onSubmit={handleSubmit}>
      <input type="text" value={name} onChange={(e) => setName(e.target.value)} />
      <input
        type="number"
        min="0.1"
        step="0.1"
        value={protein}
        onChange={(e) => setProtein(e.target.value)}
        placeholder="Proteína"
      />
      <input
        type="number"
        min="0"
        step="0.1"
        value={carbs}
        onChange={(e) => setCarbs(e.target.value)}
        placeholder="Carbs"
      />
      <input
        type="number"
        min="0"
        step="0.1"
        value={fats}
        onChange={(e) => setFats(e.target.value)}
        placeholder="Grasas"
      />
      <div className="meal-actions">
        <button type="submit" disabled={saving}>
          {saving ? '…' : 'Guardar'}
        </button>
        <button type="button" className="ghost neutral" onClick={onCancel}>
          Cancelar
        </button>
      </div>
    </form>
  )
}

export default function MealList({ meals, dateLabel, onEdit, onDelete }) {
  const [editingId, setEditingId] = useState(null)

  const handleSave = async (id, name, protein_grams, carb_grams, fat_grams) => {
    await onEdit(id, name, protein_grams, carb_grams, fat_grams)
    setEditingId(null)
  }

  if (meals.length === 0) {
    return (
      <section className="card">
        <h2>Comidas — {dateLabel}</h2>
        <p className="muted">No hay comidas registradas para este día.</p>
      </section>
    )
  }

  return (
    <section className="card">
      <h2>Comidas — {dateLabel}</h2>
      <ul className="meal-list">
        {meals.map((meal) => (
          <li key={meal.id}>
            {editingId === meal.id ? (
              <MealEditForm
                meal={meal}
                onSave={handleSave}
                onCancel={() => setEditingId(null)}
              />
            ) : (
              <>
                <div>
                  <strong>{meal.name}</strong>
                  <span>
                    P: {formatGrams(meal.protein_grams)} · C: {formatGrams(meal.carb_grams ?? 0)} · G:{' '}
                    {formatGrams(meal.fat_grams ?? 0)} ·{' '}
                    {formatKcal(meal.calories ?? calcCalories(meal.protein_grams, meal.carb_grams ?? 0, meal.fat_grams ?? 0))}
                  </span>
                </div>
                <div className="meal-actions">
                  <button type="button" className="ghost neutral" onClick={() => setEditingId(meal.id)}>
                    Editar
                  </button>
                  <button type="button" className="ghost" onClick={() => onDelete(meal.id)}>
                    Eliminar
                  </button>
                </div>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
