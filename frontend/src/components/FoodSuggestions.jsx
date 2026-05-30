import { formatFoodPortion, formatGrams, formatUnitLabel, getMacroStatus } from '../utils/formatters'

const MACRO_LABELS = {
  protein: 'proteína',
  carbs: 'carbohidratos',
  fat: 'grasas',
}

function SuggestionList({ title, items, macro, totals, onAddFood }) {
  const status = getMacroStatus(totals)
  const macroLabel = MACRO_LABELS[macro]

  if (status.kind !== 'remaining') {
    return (
      <div className="suggestion-section">
        <h3>{title}</h3>
        <p className={status.className || 'muted'}>
          {status.kind === 'complete' ? (
            `Meta de ${macroLabel} cumplida.`
          ) : (
            <>
              {status.message}
              {status.detail && (
                <>
                  <br />
                  {status.detail}
                </>
              )}
            </>
          )}
        </p>
      </div>
    )
  }

  if (items.length === 0) return null

  const totalKey =
    macro === 'carbs' ? 'total_carbs' : macro === 'fat' ? 'total_fat' : 'total_protein'

  return (
    <div className="suggestion-section">
      <h3>{title}</h3>
      <p className="muted">Faltan {formatGrams(totals.remaining_grams)} de {macroLabel}.</p>
      <ul className="suggestion-list">
        {items.map((item) => (
          <li key={`${macro}-${item.food_id}`}>
            <div>
              <strong>{item.name}</strong>
              <span>
                {item.suggested_units && item.unit_label
                  ? `${item.suggested_units} ${formatUnitLabel(item.suggested_units, item.unit_label)} (≈ ${item.suggested_grams} g)`
                  : `${formatGrams(item.suggested_grams)} del alimento`}
                {' → '}
                {formatGrams(item[totalKey])} de {macroLabel}
              </span>
              <span className="muted small">
                P: {formatFoodPortion(item, 'protein')} · C: {formatFoodPortion(item, 'carbs')} · G:{' '}
                {formatFoodPortion(item, 'fat')}
              </span>
            </div>
            {onAddFood && (
              <button
                type="button"
                className="secondary small"
                onClick={() =>
                  onAddFood(item.food_id, {
                    units_consumed: item.suggested_units,
                    grams_consumed: item.suggested_grams,
                  })
                }
              >
                Agregar
              </button>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}

export default function FoodSuggestions({ suggestions, summary, onAddFood }) {
  if (!summary) return null

  const macroTotals = [
    { key: 'protein', title: 'Proteínas', macro: 'protein' },
    { key: 'carbs', title: 'Carbohidratos', macro: 'carbs' },
    { key: 'fats', title: 'Grasas', macro: 'fat' },
  ]

  const statuses = macroTotals.map(({ key }) => getMacroStatus(summary[key]))
  const allComplete = statuses.every((status) => status.kind !== 'remaining')
  const anyOver = statuses.some((status) => status.kind.startsWith('over'))

  if (allComplete) {
    return (
      <section className="card">
        <h2>Sugerencias</h2>
        <p className={anyOver ? 'warning-strong' : 'muted'}>
          {anyOver
            ? 'Superaste al menos uno de tus límites diarios. Revisá el resumen.'
            : 'Alcanzaste tus objetivos de proteína, carbohidratos y grasas.'}
        </p>
      </section>
    )
  }

  return (
    <section className="card">
      <h2>Sugerencias para completar</h2>
      {macroTotals.map(({ key, title, macro }) => (
        <SuggestionList
          key={key}
          title={title}
          items={suggestions?.[key] ?? []}
          macro={macro}
          totals={summary[key]}
          onAddFood={onAddFood}
        />
      ))}
    </section>
  )
}
