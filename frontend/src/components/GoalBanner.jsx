import { formatGrams, formatKcal, formatMonthLabel } from '../utils/formatters'

export default function GoalBanner({ goalMeta, onEditGoals }) {
  if (!goalMeta) return null

  return (
    <section className="card goal-banner">
      <div className="goal-banner-row">
        <div>
          <span className="label">Objetivos del mes</span>
          <p>
            <strong>{formatMonthLabel(goalMeta.month_key)}</strong>
            {' · '}
            P {formatGrams(goalMeta.protein_grams)} · C {formatGrams(goalMeta.carb_grams)} · G{' '}
            {formatGrams(goalMeta.fat_grams)}
            {goalMeta.calories_goal != null && (
              <>
                {' · '}
                {formatKcal(goalMeta.calories_goal)}
              </>
            )}
          </p>
          {goalMeta.is_inherited && (
            <p className="muted small">
              {goalMeta.source_month_key
                ? `Heredados de ${formatMonthLabel(goalMeta.source_month_key)} hasta que guardes este mes.`
                : 'Valores por defecto hasta que guardes este mes.'}
            </p>
          )}
        </div>
        {onEditGoals && (
          <button type="button" className="secondary small" onClick={onEditGoals}>
            Editar
          </button>
        )}
      </div>
    </section>
  )
}
