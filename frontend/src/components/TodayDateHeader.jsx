import { parseDateParts, todayISO } from '../utils/formatters'

export default function TodayDateHeader({ date }) {
  const { day, weekday, month, year } = parseDateParts(date)
  const isToday = date === todayISO()

  return (
    <section className="today-almanac" aria-label={`${weekday} ${day} de ${month} de ${year}`}>
      <div className="almanac-card">
        <div className="almanac-rings" aria-hidden="true">
          <span className="almanac-ring" />
          <span className="almanac-ring" />
        </div>
        <div className="almanac-month">{month}</div>
        <div className="almanac-body">
          <div className="almanac-day">{day}</div>
          <div className="almanac-meta">
            <span className="almanac-weekday">{weekday}</span>
            <span className="almanac-year">{year}</span>
          </div>
        </div>
      </div>
      {isToday && <span className="almanac-today-badge">Hoy</span>}
    </section>
  )
}
