import { useEffect, useState } from 'react'
import { api } from '../api/client'
import {
  formatFullDateLabel,
  formatGrams,
  formatKcal,
  formatMonthLabel,
  getMacroStatus,
  monthKeyFromDate,
  todayISO,
} from '../utils/formatters'

function MacroCell({ totals, formatValue = formatGrams }) {
  const status = getMacroStatus(totals, { formatValue })
  const consumed = formatValue(totals.consumed_grams)
  const goal = formatValue(totals.goal_grams)

  if (status.kind.startsWith('over')) {
    return (
      <span className={status.className}>
        {consumed}
        {status.detail && <span className="history-excess"> {status.detail}</span>}
      </span>
    )
  }

  return (
    <span>
      {consumed} <span className="muted small">/ {goal}</span>
    </span>
  )
}

function DayStatus({ summary }) {
  const statuses = [summary.protein, summary.carbs, summary.fats].map(getMacroStatus)
  const anyOver = statuses.some((s) => s.kind.startsWith('over'))
  const allMet = statuses.every((s) => s.kind !== 'remaining')

  if (anyOver) return <span className="history-chip over">Superado</span>
  if (allMet) return <span className="history-chip met">Día completo</span>
  return <span className="history-chip partial">Parcial</span>
}

export default function HistoryView() {
  const [monthKey, setMonthKey] = useState(monthKeyFromDate(todayISO()))
  const [history, setHistory] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    setLoading(true)
    setError(null)
    api
      .getHistory(monthKey)
      .then(setHistory)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [monthKey])

  return (
    <div className="history-view">
      <section className="card">
        <div className="history-header">
          <div>
            <h2>Historial — {formatMonthLabel(monthKey)}</h2>
            <p className="muted small">Días con comidas registradas en el mes.</p>
          </div>
          <label className="field history-month-picker">
            <span>Mes</span>
            <input
              type="month"
              value={monthKey}
              max={monthKeyFromDate(todayISO())}
              onChange={(e) => setMonthKey(e.target.value)}
            />
          </label>
        </div>

        {loading && <p className="muted">Cargando historial…</p>}
        {error && <p className="status error">{error}</p>}

        {!loading && !error && history && history.stats.days_logged === 0 && (
          <p className="muted">No hay comidas registradas en este mes.</p>
        )}

        {!loading && !error && history && history.stats.days_logged > 0 && (
          <>
            <div className="history-stats">
              <div>
                <span className="label">Días registrados</span>
                <strong>{history.stats.days_logged}</strong>
              </div>
              <div>
                <span className="label">Prom. proteína</span>
                <strong>{formatGrams(history.stats.avg_protein)}</strong>
              </div>
              <div>
                <span className="label">Prom. carbohidratos</span>
                <strong>{formatGrams(history.stats.avg_carbs)}</strong>
              </div>
              <div>
                <span className="label">Prom. grasas</span>
                <strong>{formatGrams(history.stats.avg_fats)}</strong>
              </div>
              <div>
                <span className="label">Prom. calorías</span>
                <strong>{formatKcal(history.stats.avg_calories)}</strong>
              </div>
              <div>
                <span className="label">Días completos</span>
                <strong>{history.stats.days_all_macros_met}</strong>
              </div>
            </div>

            <div className="history-table-wrap">
              <table className="history-table">
                <thead>
                  <tr>
                    <th>Día</th>
                    <th>Proteínas</th>
                    <th>Carbohidratos</th>
                    <th>Grasas</th>
                    <th>Calorías</th>
                    <th>Estado</th>
                  </tr>
                </thead>
                <tbody>
                  {history.days.map((day) => (
                    <tr key={day.date}>
                      <td>{formatFullDateLabel(day.date)}</td>
                      <td>
                        <MacroCell totals={day.protein} />
                      </td>
                      <td>
                        <MacroCell totals={day.carbs} />
                      </td>
                      <td>
                        <MacroCell totals={day.fats} />
                      </td>
                      <td>
                        <MacroCell totals={day.calories} formatValue={formatKcal} />
                      </td>
                      <td>
                        <DayStatus summary={day} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </section>
    </div>
  )
}
