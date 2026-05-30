import FoodSuggestions from '../components/FoodSuggestions'
import GoalBanner from '../components/GoalBanner'
import MacroSummary from '../components/MacroSummary'
import MealForm from '../components/MealForm'
import MealList from '../components/MealList'
import TodayDateHeader from '../components/TodayDateHeader'

export default function TodayView({
  today,
  dateLabel,
  goalMeta,
  meals,
  summary,
  suggestions,
  onEditGoals,
  onAddMeal,
  onAddMealFromSuggestion,
  onEditMeal,
  onDeleteMeal,
}) {
  return (
    <>
      <TodayDateHeader date={today} />
      <GoalBanner goalMeta={goalMeta} onEditGoals={onEditGoals} />
      <MacroSummary summary={summary} dateLabel={dateLabel} />
      <MealForm onAdd={onAddMeal} />
      <MealList
        meals={meals}
        dateLabel={dateLabel}
        onEdit={onEditMeal}
        onDelete={onDeleteMeal}
      />
      <FoodSuggestions
        suggestions={suggestions}
        summary={summary}
        onAddFood={onAddMealFromSuggestion}
      />
    </>
  )
}
