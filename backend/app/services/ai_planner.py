"""
AI Planning Engine - Intelligent Auto-Scheduling
Energy-aware, priority-based task scheduling
"""
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta, time
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from app.models.goal import Task
from app.models.event import Event, EventType
from app.models.user import User
import math


class TimeSlot:
    """Represents a potential time slot for scheduling"""

    def __init__(self, start: datetime, end: datetime, energy_level: float = 0.5):
        self.start = start
        self.end = end
        self.energy_level = energy_level  # 0-1 scale
        self.duration_minutes = int((end - start).total_seconds() / 60)

    def __repr__(self):
        return f"TimeSlot({self.start} - {self.end}, energy={self.energy_level:.2f})"


class AIPlanner:
    """
    Intelligent planning engine with energy-aware scheduling
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_energy_profile(self, user_id: int) -> Dict[int, float]:
        """
        Get user's energy profile by hour of day
        Returns a dict of hour -> energy level (0-1)
        """
        # Get user's stored energy profile
        user_query = select(User).where(User.id == user_id)
        result = await self.db.execute(user_query)
        user = result.scalar_one()

        if user.energy_profile:
            return user.energy_profile

        # Default energy profile if not learned yet
        # Most people: high morning, dip after lunch, recovery evening
        default_profile = {
            0: 0.2,
            1: 0.1,
            2: 0.1,
            3: 0.1,
            4: 0.1,
            5: 0.3,
            6: 0.5,
            7: 0.7,  # Morning peak
            8: 0.8,
            9: 0.9,
            10: 0.85,
            11: 0.8,
            12: 0.7,
            13: 0.5,  # Post-lunch dip
            14: 0.4,
            15: 0.3,
            16: 0.5,
            17: 0.6,  # Evening recovery
            18: 0.7,
            19: 0.6,
            20: 0.5,
            21: 0.4,
            22: 0.3,
            23: 0.2,
        }
        return default_profile

    async def find_available_slots(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        min_duration_minutes: int = 30,
    ) -> List[TimeSlot]:
        """
        Find available time slots between start and end date
        Considers existing events and energy levels
        """
        # Get existing events in the range
        events_query = (
            select(Event)
            .where(
                and_(
                    Event.user_id == user_id,
                    Event.timestamp >= start_date,
                    Event.timestamp <= end_date,
                    Event.event_type.in_(
                        [EventType.MEETING, EventType.CALL, EventType.TASK_COMPLETED]
                    ),
                )
            )
            .order_by(Event.timestamp)
        )
        result = await self.db.execute(events_query)
        events = result.scalars().all()

        # Get scheduled tasks
        tasks_query = (
            select(Task)
            .where(
                and_(
                    Task.user_id == user_id,
                    Task.scheduled_start >= start_date,
                    Task.scheduled_start <= end_date,
                    Task.is_completed == False,
                )
            )
            .order_by(Task.scheduled_start)
        )
        tasks_result = await self.db.execute(tasks_query)
        tasks = tasks_result.scalars().all()

        # Get energy profile
        energy_profile = await self.get_user_energy_profile(user_id)

        # Find gaps between events
        available_slots = []
        current_time = start_date

        # Combine events and tasks into busy periods
        busy_periods = []
        for event in events:
            end_time = event.end_timestamp or (
                event.timestamp + timedelta(hours=1)
            )  # Assume 1 hour if no end
            busy_periods.append((event.timestamp, end_time))

        for task in tasks:
            if task.scheduled_end:
                busy_periods.append((task.scheduled_start, task.scheduled_end))
            else:
                # Use estimated duration
                duration = timedelta(minutes=task.estimated_duration_minutes or 60)
                busy_periods.append((task.scheduled_start, task.scheduled_start + duration))

        # Sort busy periods
        busy_periods.sort(key=lambda x: x[0])

        # Find gaps
        for busy_start, busy_end in busy_periods:
            # Is there a gap before this busy period?
            if current_time < busy_start:
                gap_duration_minutes = int(
                    (busy_start - current_time).total_seconds() / 60
                )
                if gap_duration_minutes >= min_duration_minutes:
                    # Split gap into reasonable chunks (e.g., 30-minute slots)
                    slot_start = current_time
                    while slot_start < busy_start:
                        slot_end = min(
                            slot_start + timedelta(minutes=min_duration_minutes),
                            busy_start,
                        )
                        if (slot_end - slot_start).total_seconds() / 60 >= min_duration_minutes:
                            # Get energy level for this hour
                            hour = slot_start.hour
                            energy = energy_profile.get(hour, 0.5)

                            available_slots.append(
                                TimeSlot(slot_start, slot_end, energy)
                            )

                        slot_start = slot_end

            current_time = max(current_time, busy_end)

        # Add remaining time after last busy period
        if current_time < end_date:
            slot_start = current_time
            while slot_start < end_date:
                slot_end = min(
                    slot_start + timedelta(minutes=min_duration_minutes), end_date
                )
                if (slot_end - slot_start).total_seconds() / 60 >= min_duration_minutes:
                    hour = slot_start.hour
                    energy = energy_profile.get(hour, 0.5)
                    available_slots.append(TimeSlot(slot_start, slot_end, energy))
                slot_start = slot_end

        return available_slots

    def match_task_to_slot(self, task: Task, slot: TimeSlot) -> float:
        """
        Calculate how well a task matches a time slot
        Returns a score from 0-1
        """
        score = 0.5  # Base score

        # Energy matching
        required_energy = task.required_energy_level or 0.5
        energy_diff = abs(slot.energy_level - required_energy)
        energy_score = 1.0 - energy_diff
        score += energy_score * 0.3  # Energy is 30% of score

        # Time of day preference
        if task.preferred_time_of_day:
            slot_hour = slot.start.hour
            if task.preferred_time_of_day == "morning" and 6 <= slot_hour < 12:
                score += 0.2
            elif task.preferred_time_of_day == "afternoon" and 12 <= slot_hour < 17:
                score += 0.2
            elif task.preferred_time_of_day == "evening" and 17 <= slot_hour < 22:
                score += 0.2

        # Duration matching
        task_duration = task.estimated_duration_minutes or 60
        if slot.duration_minutes >= task_duration:
            score += 0.2
        else:
            score -= 0.3  # Penalty if slot is too short

        # Deadline urgency
        if task.deadline:
            days_until_deadline = (task.deadline - slot.start).days
            if days_until_deadline < 1:
                score += 0.3  # Urgent bonus
            elif days_until_deadline < 3:
                score += 0.1

        return min(1.0, max(0.0, score))

    async def auto_schedule_tasks(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        unscheduled_only: bool = True,
    ) -> List[Tuple[Task, TimeSlot]]:
        """
        Automatically schedule tasks in available slots
        Returns list of (task, assigned_slot) tuples
        """
        # Get unscheduled tasks
        tasks_query = select(Task).where(
            and_(Task.user_id == user_id, Task.is_completed == False)
        )

        if unscheduled_only:
            tasks_query = tasks_query.where(Task.scheduled_start == None)

        # Order by priority and deadline
        tasks_query = tasks_query.order_by(
            Task.priority.desc(), Task.deadline.asc()
        )

        result = await self.db.execute(tasks_query)
        tasks = result.scalars().all()

        # Get available slots
        available_slots = await self.find_available_slots(user_id, start_date, end_date)

        # Match tasks to slots using greedy algorithm
        # (Could be optimized with Hungarian algorithm for global optimum)
        scheduled = []
        used_slots = set()

        for task in tasks:
            best_slot = None
            best_score = 0.0

            for i, slot in enumerate(available_slots):
                if i in used_slots:
                    continue

                score = self.match_task_to_slot(task, slot)
                if score > best_score:
                    best_score = score
                    best_slot = (i, slot)

            if best_slot and best_score > 0.3:  # Minimum acceptable match
                slot_idx, slot = best_slot
                scheduled.append((task, slot))
                used_slots.add(slot_idx)

                # Update task with scheduled time
                task.scheduled_start = slot.start
                task.scheduled_end = slot.start + timedelta(
                    minutes=task.estimated_duration_minutes or 60
                )

        await self.db.flush()

        return scheduled

    async def suggest_goal_allocation(
        self, user_id: int, weekly_hours_available: float = 20
    ) -> Dict[str, float]:
        """
        Suggest how to allocate time across active goals
        Based on goal importance and deadlines
        """
        # Get active goals with tasks
        from app.models.goal import Goal, GoalStatus

        goals_query = select(Goal).where(
            and_(Goal.user_id == user_id, Goal.status == GoalStatus.ACTIVE)
        )
        result = await self.db.execute(goals_query)
        goals = result.scalars().all()

        if not goals:
            return {}

        # Calculate allocation weights
        allocations = {}
        total_weight = 0.0

        for goal in goals:
            # Weight based on importance and deadline proximity
            weight = goal.importance or 0.5

            if goal.target_date:
                days_until_deadline = (goal.target_date - datetime.utcnow()).days
                if days_until_deadline > 0:
                    # More urgent = higher weight
                    urgency_multiplier = 1.0 + (1.0 / math.log(days_until_deadline + 2))
                    weight *= urgency_multiplier

            allocations[goal.title] = weight
            total_weight += weight

        # Normalize to weekly hours
        if total_weight > 0:
            for goal_title in allocations:
                allocations[goal_title] = (
                    allocations[goal_title] / total_weight
                ) * weekly_hours_available

        return allocations

    async def detect_drift(self, user_id: int, goal_id: int, days_lookback: int = 90) -> float:
        """
        Detect if user is drifting from a goal
        Returns drift score from 0 (on track) to 1 (completely off track)
        """
        from app.models.goal import Goal

        # Get the goal
        goal_query = select(Goal).where(Goal.id == goal_id)
        result = await self.db.execute(goal_query)
        goal = result.scalar_one_or_none()

        if not goal:
            return 0.0

        # Get tasks for this goal in the lookback period
        lookback_date = datetime.utcnow() - timedelta(days=days_lookback)

        tasks_query = (
            select(Task)
            .where(
                and_(
                    Task.goal_id == goal_id,
                    Task.created_at >= lookback_date,
                )
            )
        )
        tasks_result = await self.db.execute(tasks_query)
        tasks = tasks_result.scalars().all()

        if not tasks:
            return 0.8  # High drift if no tasks created

        # Calculate completion rate
        completed_tasks = [t for t in tasks if t.is_completed]
        completion_rate = len(completed_tasks) / len(tasks) if tasks else 0

        # Calculate expected progress vs actual progress
        expected_progress = goal.current_progress  # Could be more sophisticated
        actual_progress = completion_rate

        drift = abs(expected_progress - actual_progress)

        return min(1.0, drift)
