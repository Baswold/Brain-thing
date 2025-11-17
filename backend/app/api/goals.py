"""
Goals & Tasks API endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
from datetime import datetime
from app.db.base import get_db
from app.models.goal import Goal, GoalStatus, GoalTimeframe, Milestone, Task
from pydantic import BaseModel


router = APIRouter()


# Request/Response models
class GoalCreate(BaseModel):
    title: str
    description: Optional[str] = None
    timeframe: GoalTimeframe
    target_date: Optional[datetime] = None
    category: Optional[str] = None
    importance: float = 0.5
    motivation: Optional[str] = None


class GoalResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: GoalStatus
    timeframe: GoalTimeframe
    target_date: Optional[datetime]
    current_progress: float
    importance: float
    drift_score: float

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    goal_id: Optional[int] = None
    estimated_duration_minutes: Optional[int] = None
    required_energy_level: Optional[float] = None
    preferred_time_of_day: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: float = 0.5


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    scheduled_start: Optional[datetime]
    scheduled_end: Optional[datetime]
    is_completed: bool
    priority: float

    class Config:
        from_attributes = True


# Endpoints
@router.post("/goals", response_model=GoalResponse)
async def create_goal(
    goal: GoalCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new goal
    """
    new_goal = Goal(
        user_id=user_id,
        title=goal.title,
        description=goal.description,
        timeframe=goal.timeframe,
        target_date=goal.target_date,
        category=goal.category,
        importance=goal.importance,
        motivation=goal.motivation,
        status=GoalStatus.ACTIVE,
        start_date=datetime.utcnow(),
    )

    db.add(new_goal)
    await db.commit()
    await db.refresh(new_goal)

    return new_goal


@router.get("/goals", response_model=List[GoalResponse])
async def get_goals(
    status: Optional[GoalStatus] = None,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get user's goals
    """
    query = select(Goal).where(Goal.user_id == user_id)

    if status:
        query = query.where(Goal.status == status)

    query = query.order_by(Goal.importance.desc(), Goal.target_date)

    result = await db.execute(query)
    goals = result.scalars().all()

    return goals


@router.get("/goals/{goal_id}", response_model=GoalResponse)
async def get_goal(
    goal_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific goal
    """
    query = select(Goal).where(Goal.id == goal_id)
    result = await db.execute(query)
    goal = result.scalar_one()

    return goal


@router.post("/tasks", response_model=TaskResponse)
async def create_task(
    task: TaskCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new task
    """
    new_task = Task(
        user_id=user_id,
        goal_id=task.goal_id,
        title=task.title,
        description=task.description,
        estimated_duration_minutes=task.estimated_duration_minutes,
        required_energy_level=task.required_energy_level,
        preferred_time_of_day=task.preferred_time_of_day,
        deadline=task.deadline,
        priority=task.priority,
    )

    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)

    return new_task


@router.get("/tasks", response_model=List[TaskResponse])
async def get_tasks(
    goal_id: Optional[int] = None,
    completed: Optional[bool] = None,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get tasks
    """
    query = select(Task).where(Task.user_id == user_id)

    if goal_id:
        query = query.where(Task.goal_id == goal_id)

    if completed is not None:
        query = query.where(Task.is_completed == completed)

    query = query.order_by(Task.priority.desc(), Task.deadline)

    result = await db.execute(query)
    tasks = result.scalars().all()

    return tasks


@router.patch("/tasks/{task_id}/complete")
async def complete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Mark a task as completed
    """
    query = select(Task).where(Task.id == task_id)
    result = await db.execute(query)
    task = result.scalar_one()

    task.is_completed = True
    task.completed_at = datetime.utcnow()

    await db.commit()

    return {"success": True, "task_id": task_id, "completed_at": task.completed_at}
