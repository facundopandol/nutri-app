import GoalForm from '../components/GoalForm'
import { monthKeyFromDate } from '../utils/formatters'

export default function GoalsView({ date, goalMeta, onSaveGoal }) {
  const monthKey = goalMeta?.month_key ?? monthKeyFromDate(date)

  return (
    <GoalForm
      monthKey={monthKey}
      proteinGoal={goalMeta?.protein_grams ?? 150}
      carbGoal={goalMeta?.carb_grams ?? 250}
      fatGoal={goalMeta?.fat_grams ?? 65}
      isInherited={goalMeta?.is_inherited ?? false}
      sourceMonthKey={goalMeta?.source_month_key}
      onSave={onSaveGoal}
    />
  )
}
