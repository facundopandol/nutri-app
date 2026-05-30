import { formatGrams, formatKcal, getMacroStatus } from '../utils/formatters'

function MacroBlock({ title, totals, colorClass, formatValue = formatGrams }) {
  if (!totals) return null

  const status = getMacroStatus(totals, { formatValue })
  const progress = Math.min((totals.consumed_grams / totals.goal_grams) * 100, 100)

  return (
    <div className="macro-block">
      <h3>{title}</h3>
      <div className="summary-grid">
        <div>
          <span className="label">Objetivo</span>
          <strong>{formatValue(totals.goal_grams)}</strong>
        </div>
        <div>
          <span className="label">Consumido</span>
          <strong>{formatValue(totals.consumed_grams)}</strong>
        </div>
        <div
          className={`macro-status${status.kind.startsWith('over') ? ' has-alert' : ''}`}
        >
          <span className="label">{status.columnLabel}</span>
          <strong className={status.className}>
            {status.message}
            {status.detail && <span className="macro-status-excess">{status.detail}</span>}
          </strong>
        </div>
      </div>
      <div
        className={`progress-bar${
          status.progressClass === 'over-limit-soft'
            ? ' has-warning-soft'
            : status.progressClass === 'over-limit-high'
              ? ' has-warning-high'
              : ''
        }`}
      >
        <div
          className={`progress-fill ${colorClass} ${status.progressClass}`.trim()}
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  )
}

export default function MacroSummary({ summary, dateLabel }) {
  if (!summary) return null

  return (
    <section className="card summary">
      <h2>Resumen — {dateLabel}</h2>
      <MacroBlock title="Proteínas" totals={summary.protein} colorClass="protein" />
      <MacroBlock title="Carbohidratos" totals={summary.carbs} colorClass="carbs" />
      <MacroBlock title="Grasas" totals={summary.fats} colorClass="fats" />
      <MacroBlock
        title="Calorías"
        totals={summary.calories}
        colorClass="calories"
        formatValue={formatKcal}
      />
    </section>
  )
}
