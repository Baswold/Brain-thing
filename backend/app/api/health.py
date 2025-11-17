"""
Health & Behavior API endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from typing import List, Optional
from datetime import datetime, timedelta
from app.db.base import get_db
from app.models.health import HealthMetric, HealthMetricType, Workout, Experiment, Habit, HabitLog
from pydantic import BaseModel


router = APIRouter()


# Request/Response models
class HealthMetricCreate(BaseModel):
    metric_type: HealthMetricType
    value: float
    unit: str
    timestamp: datetime
    source: Optional[str] = "manual"


class WorkoutCreate(BaseModel):
    workout_type: str
    title: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    distance: Optional[float] = None
    calories: Optional[int] = None


class ExperimentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    hypothesis: Optional[str] = None
    start_date: datetime
    duration_days: int
    independent_variables: dict
    dependent_variables: dict


# Endpoints
@router.post("/metrics")
async def log_health_metric(
    metric: HealthMetricCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Log a health metric
    """
    new_metric = HealthMetric(
        user_id=user_id,
        metric_type=metric.metric_type,
        value=metric.value,
        unit=metric.unit,
        timestamp=metric.timestamp,
        source=metric.source,
    )

    db.add(new_metric)
    await db.commit()
    await db.refresh(new_metric)

    return new_metric


@router.get("/metrics/{metric_type}")
async def get_health_metrics(
    metric_type: HealthMetricType,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get health metrics of a specific type
    """
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)

    query = (
        select(HealthMetric)
        .where(
            and_(
                HealthMetric.user_id == user_id,
                HealthMetric.metric_type == metric_type,
                HealthMetric.timestamp >= start_date,
                HealthMetric.timestamp <= end_date,
            )
        )
        .order_by(HealthMetric.timestamp)
    )

    result = await db.execute(query)
    metrics = result.scalars().all()

    # Calculate stats
    values = [m.value for m in metrics]
    avg = sum(values) / len(values) if values else 0

    return {
        "metric_type": metric_type,
        "count": len(metrics),
        "average": avg,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "metrics": metrics,
    }


@router.post("/workouts")
async def log_workout(
    workout: WorkoutCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Log a workout session
    """
    new_workout = Workout(
        user_id=user_id,
        workout_type=workout.workout_type,
        title=workout.title,
        start_time=workout.start_time,
        end_time=workout.end_time,
        duration_minutes=workout.duration_minutes,
        distance=workout.distance,
        calories=workout.calories,
    )

    db.add(new_workout)
    await db.commit()
    await db.refresh(new_workout)

    return new_workout


@router.post("/experiments")
async def create_experiment(
    experiment: ExperimentCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new personal experiment
    """
    new_experiment = Experiment(
        user_id=user_id,
        title=experiment.title,
        description=experiment.description,
        hypothesis=experiment.hypothesis,
        start_date=experiment.start_date,
        duration_days=experiment.duration_days,
        end_date=experiment.start_date + timedelta(days=experiment.duration_days),
        independent_variables=experiment.independent_variables,
        dependent_variables=experiment.dependent_variables,
        is_active=True,
    )

    db.add(new_experiment)
    await db.commit()
    await db.refresh(new_experiment)

    return new_experiment


@router.get("/experiments")
async def get_experiments(
    active_only: bool = True,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get user's experiments
    """
    query = select(Experiment).where(Experiment.user_id == user_id)

    if active_only:
        query = query.where(Experiment.is_active == True)

    query = query.order_by(Experiment.start_date.desc())

    result = await db.execute(query)
    experiments = result.scalars().all()

    return experiments
