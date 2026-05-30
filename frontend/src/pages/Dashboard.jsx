import { useState } from 'react'
import TabNav from '../components/TabNav'
import GoalsView from './GoalsView'
import HistoryView from './HistoryView'
import TodayView from './TodayView'
import { useNutritionTracker } from '../hooks/useProteinTracker'
import { todayISO } from '../utils/formatters'

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('today')
  const {
    today,
    dateLabel,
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
  } = useNutritionTracker()

  if (loading && !summary) {
    return <p className="status">Cargando…</p>
  }

  if (error) {
    return (
      <p className="status error">
        No se pudo conectar con el backend. ¿Está corriendo en el puerto 8000?
      </p>
    )
  }

  return (
    <div className="dashboard">
      <TabNav activeTab={activeTab} onChange={setActiveTab} />

      {activeTab === 'today' && (
        <TodayView
          today={today}
          dateLabel={dateLabel}
          goalMeta={goalMeta}
          meals={meals}
          summary={summary}
          suggestions={suggestions}
          onEditGoals={() => setActiveTab('goals')}
          onAddMeal={addMeal}
          onAddMealFromSuggestion={addMealFromSuggestion}
          onEditMeal={updateMeal}
          onDeleteMeal={deleteMeal}
        />
      )}

      {activeTab === 'goals' && (
        <GoalsView date={todayISO()} goalMeta={goalMeta} onSaveGoal={setGoal} />
      )}

      {activeTab === 'history' && <HistoryView />}
    </div>
  )
}
