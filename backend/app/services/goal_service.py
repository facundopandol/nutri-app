from dataclasses import dataclass
from datetime import date

DEFAULT_PROTEIN_GRAMS = 150.0
DEFAULT_CARB_GRAMS = 250.0
DEFAULT_FAT_GRAMS = 65.0


@dataclass
class GoalSnapshot:
    protein_grams: float
    carb_grams: float
    fat_grams: float
    month_key: str
    configured_month_key: str | None
    is_inherited: bool
    source_month_key: str | None


def month_key_for(day: date) -> str:
    return day.strftime("%Y-%m")


def get_goals(db, for_date: date | None = None) -> GoalSnapshot:
    from app.models.goal import DailyGoal

    target_month = month_key_for(for_date or date.today())
    explicit = (
        db.query(DailyGoal).filter(DailyGoal.month_key == target_month).first()
    )
    if explicit:
        return GoalSnapshot(
            protein_grams=explicit.protein_grams,
            carb_grams=explicit.carb_grams if explicit.carb_grams is not None else DEFAULT_CARB_GRAMS,
            fat_grams=explicit.fat_grams if explicit.fat_grams is not None else DEFAULT_FAT_GRAMS,
            month_key=target_month,
            configured_month_key=target_month,
            is_inherited=False,
            source_month_key=None,
        )

    prior = (
        db.query(DailyGoal)
        .filter(DailyGoal.month_key.isnot(None), DailyGoal.month_key < target_month)
        .order_by(DailyGoal.month_key.desc())
        .first()
    )
    if prior:
        return GoalSnapshot(
            protein_grams=prior.protein_grams,
            carb_grams=prior.carb_grams if prior.carb_grams is not None else DEFAULT_CARB_GRAMS,
            fat_grams=prior.fat_grams if prior.fat_grams is not None else DEFAULT_FAT_GRAMS,
            month_key=target_month,
            configured_month_key=None,
            is_inherited=True,
            source_month_key=prior.month_key,
        )

    return GoalSnapshot(
        protein_grams=DEFAULT_PROTEIN_GRAMS,
        carb_grams=DEFAULT_CARB_GRAMS,
        fat_grams=DEFAULT_FAT_GRAMS,
        month_key=target_month,
        configured_month_key=None,
        is_inherited=True,
        source_month_key=None,
    )


def get_protein_goal(db, for_date: date | None = None) -> float:
    return get_goals(db, for_date).protein_grams


def set_goals(
    db,
    month_key: str,
    protein_grams: float | None = None,
    carb_grams: float | None = None,
    fat_grams: float | None = None,
) -> GoalSnapshot:
    from app.models.goal import DailyGoal

    goal = db.query(DailyGoal).filter(DailyGoal.month_key == month_key).first()
    if goal:
        if protein_grams is not None:
            goal.protein_grams = protein_grams
        if carb_grams is not None:
            goal.carb_grams = carb_grams
        if fat_grams is not None:
            goal.fat_grams = fat_grams
    else:
        snapshot = get_goals(db, date.fromisoformat(f"{month_key}-01"))
        goal = DailyGoal(
            month_key=month_key,
            protein_grams=protein_grams if protein_grams is not None else snapshot.protein_grams,
            carb_grams=carb_grams if carb_grams is not None else snapshot.carb_grams,
            fat_grams=fat_grams if fat_grams is not None else snapshot.fat_grams,
        )
        db.add(goal)
    db.commit()
    db.refresh(goal)
    return get_goals(db, date.fromisoformat(f"{month_key}-01"))
