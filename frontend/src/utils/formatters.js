export function calcNutrient(nutrientPer100g, grams) {
  if (!nutrientPer100g || !grams) return 0
  return Math.round((nutrientPer100g * grams) / 100 * 10) / 10
}

export function calcProtein(proteinPer100g, grams) {
  return calcNutrient(proteinPer100g, grams)
}

export function calcCarbs(carbsPer100g, grams) {
  return calcNutrient(carbsPer100g, grams)
}

export function calcFat(fatPer100g, grams) {
  return calcNutrient(fatPer100g, grams)
}

export function calcCalories(protein, carbs, fat) {
  return Math.round((protein * 4 + carbs * 4 + fat * 9) * 10) / 10
}

export function calcProteinFromUnits(food, units) {
  if (!food?.grams_per_unit || !units) return 0
  return calcProtein(food.protein_per_100g, food.grams_per_unit * units)
}

export function calcCarbsFromUnits(food, units) {
  if (!food?.grams_per_unit || !units) return 0
  return calcCarbs(food.carbs_per_100g, food.grams_per_unit * units)
}

export function calcFatFromUnits(food, units) {
  if (!food?.grams_per_unit || !units) return 0
  return calcFat(food.fat_per_100g, food.grams_per_unit * units)
}

export function proteinPerUnit(food) {
  if (!food?.grams_per_unit) return null
  return calcProtein(food.protein_per_100g, food.grams_per_unit)
}

export function carbsPerUnit(food) {
  if (!food?.grams_per_unit) return null
  return calcCarbs(food.carbs_per_100g, food.grams_per_unit)
}

export function fatPerUnit(food) {
  if (!food?.grams_per_unit) return null
  return calcFat(food.fat_per_100g, food.grams_per_unit)
}

export function hasUnits(food) {
  return Boolean(food?.unit_label && food?.grams_per_unit)
}

const UNIT_PLURALS = {
  unidad: 'unidades',
  rebanada: 'rebanadas',
  cucharada: 'cucharadas',
  porción: 'porciones',
  pote: 'potes',
  puñado: 'puñados',
  scoop: 'scoops',
}

export function formatUnitLabel(count, label) {
  if (count === 1) return label
  return UNIT_PLURALS[label] ?? `${label}s`
}

export function formatFoodPortion(food, macro = 'protein') {
  if (!hasUnits(food)) {
    const per100 =
      macro === 'carbs'
        ? food.carbs_per_100g
        : macro === 'fat'
          ? food.fat_per_100g
          : food.protein_per_100g
    return `${formatGrams(per100)} / 100 g`
  }
  const perUnit =
    macro === 'carbs' ? carbsPerUnit(food) : macro === 'fat' ? fatPerUnit(food) : proteinPerUnit(food)
  const label =
    macro === 'carbs' ? 'carbohidratos' : macro === 'fat' ? 'grasas' : 'proteína'
  return `${formatGrams(perUnit)} ${label} / ${food.unit_label} (≈ ${food.grams_per_unit} g)`
}

export function formatGrams(value) {
  return `${Number(value).toFixed(1)} g`
}

export function formatKcal(value) {
  return `${Math.round(Number(value))} kcal`
}

const OVER_LIMIT_RATIO = 0.05

export function getMacroStatus(totals, { formatValue = formatGrams } = {}) {
  if (!totals || totals.goal_grams <= 0) {
    return {
      kind: 'remaining',
      columnLabel: 'Restante',
      message: formatValue(totals?.remaining_grams ?? 0),
      detail: null,
      className: '',
      progressClass: '',
    }
  }

  const over = totals.consumed_grams - totals.goal_grams
  const overRatio = over / totals.goal_grams
  const excessText = `+${formatValue(over)}`

  if (over > 0.05) {
    if (overRatio <= OVER_LIMIT_RATIO) {
      return {
        kind: 'over-soft',
        columnLabel: 'Estado',
        message: 'Superando límite',
        detail: excessText,
        className: 'warning',
        progressClass: 'over-limit-soft',
      }
    }
    return {
      kind: 'over-high',
      columnLabel: 'Estado',
      message: 'Límite superado',
      detail: excessText,
      className: 'warning-strong',
      progressClass: 'over-limit-high',
    }
  }

  if (totals.remaining_grams <= 0.05) {
    return {
      kind: 'complete',
      columnLabel: 'Restante',
      message: '¡Meta cumplida!',
      detail: null,
      className: 'success',
      progressClass: '',
    }
  }

  return {
    kind: 'remaining',
    columnLabel: 'Restante',
    message: formatValue(totals.remaining_grams),
    detail: null,
    className: '',
    progressClass: '',
  }
}

export function monthKeyFromDate(isoDate) {
  return isoDate.slice(0, 7)
}

export function formatMonthLabel(monthKey) {
  const date = new Date(`${monthKey}-01T12:00:00`)
  return date.toLocaleDateString('es-AR', {
    month: 'long',
    year: 'numeric',
  })
}

export function parseDateParts(isoDate) {
  const date = new Date(`${isoDate}T12:00:00`)
  return {
    day: date.getDate(),
    weekday: date.toLocaleDateString('es-AR', { weekday: 'long' }),
    month: date.toLocaleDateString('es-AR', { month: 'long' }),
    year: date.getFullYear(),
  }
}

export function formatFullDateLabel(isoDate) {
  const date = new Date(`${isoDate}T12:00:00`)
  return date.toLocaleDateString('es-AR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

export function todayISO() {
  return new Date().toISOString().slice(0, 10)
}

export function shiftDate(isoDate, days) {
  const date = new Date(`${isoDate}T12:00:00`)
  date.setDate(date.getDate() + days)
  return date.toISOString().slice(0, 10)
}

export function formatDateLabel(isoDate) {
  const today = todayISO()
  const yesterday = shiftDate(today, -1)

  if (isoDate === today) return 'Hoy'
  if (isoDate === yesterday) return 'Ayer'

  const date = new Date(`${isoDate}T12:00:00`)
  return date.toLocaleDateString('es-AR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
  })
}
