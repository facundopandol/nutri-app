import { useEffect, useState } from 'react'
import { api } from '../api/client'
import {
  calcCarbs,
  calcCarbsFromUnits,
  calcFat,
  calcFatFromUnits,
  calcProtein,
  calcProteinFromUnits,
  calcCalories,
  carbsPerUnit,
  fatPerUnit,
  formatFoodPortion,
  formatGrams,
  formatKcal,
  formatUnitLabel,
  hasUnits,
  proteinPerUnit,
} from '../utils/formatters'

export default function MealForm({ onAdd }) {
  const [foods, setFoods] = useState([])
  const [search, setSearch] = useState('')
  const [selectedFood, setSelectedFood] = useState(null)
  const [quantity, setQuantity] = useState('')
  const [inputMode, setInputMode] = useState('units')
  const [saving, setSaving] = useState(false)
  const [usdaResults, setUsdaResults] = useState([])
  const [usdaLoading, setUsdaLoading] = useState(false)
  const [showUsda, setShowUsda] = useState(false)

  useEffect(() => {
    api.getFoods(search)
      .then(setFoods)
      .catch(() => setFoods([]))
  }, [search])

  useEffect(() => {
    if (selectedFood) {
      setInputMode(hasUnits(selectedFood) ? 'units' : 'grams')
      setQuantity('')
    }
  }, [selectedFood])

  const quantityNum = parseFloat(quantity)
  const usesUnits = selectedFood && hasUnits(selectedFood) && inputMode === 'units'
  const previewProtein = selectedFood
    ? usesUnits
      ? calcProteinFromUnits(selectedFood, quantityNum)
      : calcProtein(selectedFood.protein_per_100g, quantityNum)
    : 0
  const previewCarbs = selectedFood
    ? usesUnits
      ? calcCarbsFromUnits(selectedFood, quantityNum)
      : calcCarbs(selectedFood.carbs_per_100g, quantityNum)
    : 0
  const previewFat = selectedFood
    ? usesUnits
      ? calcFatFromUnits(selectedFood, quantityNum)
      : calcFat(selectedFood.fat_per_100g, quantityNum)
    : 0
  const previewCalories = calcCalories(previewProtein, previewCarbs, previewFat)
  const equivalentGrams =
    usesUnits && selectedFood ? Math.round(selectedFood.grams_per_unit * quantityNum) : quantityNum

  const handleSelectFood = (food) => {
    setSelectedFood(food)
    setSearch(food.name)
    setShowUsda(false)
    setUsdaResults([])
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!selectedFood || !quantityNum || quantityNum <= 0) return
    setSaving(true)
    try {
      if (usesUnits) {
        await onAdd(selectedFood.id, { units_consumed: quantityNum })
      } else {
        await onAdd(selectedFood.id, { grams_consumed: quantityNum })
      }
      setSearch('')
      setSelectedFood(null)
      setQuantity('')
    } finally {
      setSaving(false)
    }
  }

  const handleUsdaSearch = async () => {
    if (search.trim().length < 2) return
    setUsdaLoading(true)
    try {
      const results = await api.searchUsda(search.trim())
      setUsdaResults(results)
      setShowUsda(true)
    } finally {
      setUsdaLoading(false)
    }
  }

  const handleImportUsda = async (fdcId) => {
    setUsdaLoading(true)
    try {
      const food = await api.importFood(fdcId)
      handleSelectFood(food)
    } finally {
      setUsdaLoading(false)
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2>Registrar comida</h2>

      <label className="field">
        <span>Alimento</span>
        <input
          type="text"
          placeholder="Buscar: Finlandia, Bimbo Artesano, fiambre..."
          value={search}
          onChange={(e) => {
            setSearch(e.target.value)
            setSelectedFood(null)
          }}
        />
      </label>

      {foods.length > 0 && !selectedFood && (
        <ul className="food-options">
          {foods.slice(0, 6).map((food) => (
            <li key={food.id}>
              <button type="button" className="food-option" onClick={() => handleSelectFood(food)}>
                <span>{food.name}</span>
                <small>
                  P: {formatFoodPortion(food, 'protein')} · C: {formatFoodPortion(food, 'carbs')} · G:{' '}
                  {formatFoodPortion(food, 'fat')}
                </small>
              </button>
            </li>
          ))}
        </ul>
      )}

      {search.trim().length >= 2 && !selectedFood && (
        <button type="button" className="link" onClick={handleUsdaSearch} disabled={usdaLoading}>
          {usdaLoading ? 'Buscando en USDA…' : 'Buscar en USDA FoodData Central'}
        </button>
      )}

      {showUsda && usdaResults.length > 0 && (
        <ul className="food-options usda">
          {usdaResults.map((item) => (
            <li key={item.fdc_id}>
              <button
                type="button"
                className="food-option"
                onClick={() => handleImportUsda(item.fdc_id)}
                disabled={!item.protein_per_100g || usdaLoading}
              >
                <span>{item.name}</span>
                <small>
                  P: {formatGrams(item.protein_per_100g ?? 0)} / 100 g · C:{' '}
                  {formatGrams(item.carbs_per_100g ?? 0)} / 100 g · G:{' '}
                  {formatGrams(item.fat_per_100g ?? 0)} / 100 g
                </small>
              </button>
            </li>
          ))}
        </ul>
      )}

      {selectedFood && (
        <div className="food-selected">
          <p>
            Proteína: {hasUnits(selectedFood)
              ? `${formatGrams(proteinPerUnit(selectedFood))} / ${selectedFood.unit_label}`
              : `${formatGrams(selectedFood.protein_per_100g)} / 100 g`}
          </p>
          <p>
            Carbohidratos: {hasUnits(selectedFood)
              ? `${formatGrams(carbsPerUnit(selectedFood))} / ${selectedFood.unit_label}`
              : `${formatGrams(selectedFood.carbs_per_100g)} / 100 g`}
          </p>
          <p>
            Grasas: {hasUnits(selectedFood)
              ? `${formatGrams(fatPerUnit(selectedFood))} / ${selectedFood.unit_label}`
              : `${formatGrams(selectedFood.fat_per_100g)} / 100 g`}
          </p>
          {hasUnits(selectedFood) && selectedFood.unit_label === 'porción' && (
            <p className="muted small">
              1 porción = 4 cucharadas de té ≈ {selectedFood.grams_per_unit} g
            </p>
          )}
          {hasUnits(selectedFood) && selectedFood.unit_label === 'rebanada' && (
            <p className="muted small">
              1 rebanada ≈ {selectedFood.grams_per_unit} g
            </p>
          )}
          {hasUnits(selectedFood) &&
            !['porción', 'rebanada'].includes(selectedFood.unit_label) && (
            <p className="muted small">
              1 {selectedFood.unit_label} ≈ {selectedFood.grams_per_unit} g
            </p>
          )}
          {!hasUnits(selectedFood) && (
            <p className="muted small">
              Pesá en gramos tal como indica el nombre (crudo, cocido, etc.).
            </p>
          )}
          {selectedFood.reference_url && (
            <a href={selectedFood.reference_url} target="_blank" rel="noreferrer">
              Ver fuente USDA
            </a>
          )}
        </div>
      )}

      {selectedFood && hasUnits(selectedFood) && (
        <div className="input-mode-toggle">
          <button
            type="button"
            className={inputMode === 'units' ? 'secondary active' : 'secondary'}
            onClick={() => {
              setInputMode('units')
              setQuantity('')
            }}
          >
            Por {selectedFood.unit_label}
          </button>
          <button
            type="button"
            className={inputMode === 'grams' ? 'secondary active' : 'secondary'}
            onClick={() => {
              setInputMode('grams')
              setQuantity('')
            }}
          >
            Por gramos
          </button>
        </div>
      )}

      <label className="field">
        <span>
          {usesUnits
            ? `Cantidad (${formatUnitLabel(2, selectedFood.unit_label)})`
            : 'Cantidad (g)'}
        </span>
        <input
          type="number"
          min={usesUnits ? '0.5' : '1'}
          step={usesUnits ? '0.5' : '1'}
          placeholder={usesUnits ? 'Ej: 2' : 'Ej: 150'}
          value={quantity}
          onChange={(e) => setQuantity(e.target.value)}
          disabled={!selectedFood}
        />
      </label>

      {selectedFood && quantityNum > 0 && (
        <p className="protein-preview">
          ≈ <strong>{formatGrams(previewProtein)}</strong> proteína ·{' '}
          <strong>{formatGrams(previewCarbs)}</strong> carbohidratos ·{' '}
          <strong>{formatGrams(previewFat)}</strong> grasas ·{' '}
          <strong>{formatKcal(previewCalories)}</strong>
          {usesUnits && (
            <span className="muted small"> ({equivalentGrams} g en total)</span>
          )}
        </p>
      )}

      <button type="submit" disabled={saving || !selectedFood || !quantityNum}>
        {saving ? 'Agregando…' : 'Agregar comida'}
      </button>
    </form>
  )
}
