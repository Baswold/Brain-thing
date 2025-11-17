"""
AI Planner API endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, timedelta
from app.db.base import get_db
from app.services.ai_planner import AIPlanner, TimeSlot
from pydantic import BaseModel


router = APIRouter()


# Request/Response models
class ScheduleRequest(BaseModel):
    start_date: datetime
    end_date: datetime
    unscheduled_only: bool = True


class TimeSlotResponse(BaseModel):
    start: datetime
    end: datetime
    energy_level: float
    duration_minutes: int


class ScheduledTaskResponse(BaseModel):
    task_id: int
    task_title: str
    scheduled_start: datetime
    scheduled_end: datetime
    slot_energy: float
    match_score: float


class GoalAllocationResponse(BaseModel):
    goal_title: str
    allocated_hours: float


# Endpoints
@router.post("/auto-schedule")
async def auto_schedule_tasks(
    request: ScheduleRequest,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Automatically schedule tasks based on energy levels and constraints
    """
    planner = AIPlanner(db)

    scheduled = await planner.auto_schedule_tasks(
        user_id=user_id,
        start_date=request.start_date,
        end_date=request.end_date,
        unscheduled_only=request.unscheduled_only,
    )

    await db.commit()

    # Format response
    results = []
    for task, slot in scheduled:
        match_score = planner.match_task_to_slot(task, slot)
        results.append(
            ScheduledTaskResponse(
                task_id=task.id,
                task_title=task.title,
                scheduled_start=task.scheduled_start,
                scheduled_end=task.scheduled_end,
                slot_energy=slot.energy_level,
                match_score=match_score,
            )
        )

    return {
        "scheduled_count": len(results),
        "tasks": results,
    }


@router.get("/available-slots", response_model=List[TimeSlotResponse])
async def get_available_slots(
    start_date: datetime,
    end_date: Optional[datetime] = None,
    min_duration_minutes: int = 30,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get available time slots for scheduling
    """
    if not end_date:
        end_date = start_date + timedelta(days=7)

    planner = AIPlanner(db)

    slots = await planner.find_available_slots(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        min_duration_minutes=min_duration_minutes,
    )

    return [
        TimeSlotResponse(
            start=slot.start,
            end=slot.end,
            energy_level=slot.energy_level,
            duration_minutes=slot.duration_minutes,
        )
        for slot in slots
    ]


@router.get("/energy-profile")
async def get_energy_profile(
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get user's energy profile by hour of day
    """
    planner = AIPlanner(db)

    profile = await planner.get_user_energy_profile(user_id)

    return {
        "user_id": user_id,
        "energy_by_hour": profile,
    }


@router.get("/goal-allocation", response_model=List[GoalAllocationResponse])
async def suggest_goal_allocation(
    weekly_hours_available: float = 20,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Suggest how to allocate time across active goals
    """
    planner = AIPlanner(db)

    allocations = await planner.suggest_goal_allocation(
        user_id=user_id, weekly_hours_available=weekly_hours_available
    )

    return [
        GoalAllocationResponse(goal_title=title, allocated_hours=hours)
        for title, hours in allocations.items()
    ]


@router.get("/drift/{goal_id}")
async def detect_goal_drift(
    goal_id: int,
    days_lookback: int = 90,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Detect if user is drifting from a goal
    """
    planner = AIPlanner(db)

    drift_score = await planner.detect_drift(user_id, goal_id, days_lookback)

    status = "on_track"
    if drift_score > 0.7:
        status = "significantly_off_track"
    elif drift_score > 0.4:
        status = "somewhat_off_track"

    return {
        "goal_id": goal_id,
        "drift_score": drift_score,
        "status": status,
        "message": f"You are {status.replace('_', ' ')} for this goal.",
    }
