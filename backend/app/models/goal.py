"""
Goals and long-term navigation models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey, Float, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
import enum
from app.db.base import Base


class GoalStatus(str, enum.Enum):
    """Goal status"""
    ACTIVE = "active"
    COMPLETED = "completed"
    PAUSED = "paused"
    ABANDONED = "abandoned"


class GoalTimeframe(str, enum.Enum):
    """Goal timeframe"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    MULTI_YEAR = "multi_year"
    LIFETIME = "lifetime"


class Goal(Base):
    """
    Long-term goals and aspirations
    Multi-year navigation system
    """
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    parent_goal_id = Column(Integer, ForeignKey("goals.id"))  # For goal hierarchies

    # Core
    title = Column(String, nullable=False)
    description = Column(Text)
    status = Column(Enum(GoalStatus), default=GoalStatus.ACTIVE, index=True)
    timeframe = Column(Enum(GoalTimeframe), nullable=False)

    # Timeline
    start_date = Column(DateTime)
    target_date = Column(DateTime, index=True)
    completed_date = Column(DateTime)

    # Metrics
    success_criteria = Column(JSONB)  # Measurable success criteria
    current_progress = Column(Float, default=0.0)  # 0-1 scale

    # Context
    category = Column(String)  # career, health, financial, creative, etc.
    tags = Column(ARRAY(String))

    # Why this matters
    motivation = Column(Text)
    importance = Column(Float, default=0.5)  # 0-1 scale

    # Drift detection
    last_reviewed = Column(DateTime)
    drift_score = Column(Float, default=0.0)  # How far off track (0-1)

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="goals")
    milestones = relationship("Milestone", back_populates="goal", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="goal")


class Milestone(Base):
    """
    Milestones within goals
    """
    __tablename__ = "milestones"

    id = Column(Integer, primary_key=True, index=True)
    goal_id = Column(Integer, ForeignKey("goals.id"), nullable=False, index=True)

    title = Column(String, nullable=False)
    description = Column(Text)

    target_date = Column(DateTime)
    completed_date = Column(DateTime)
    is_completed = Column(Boolean, default=False)

    order = Column(Integer)  # Sequence in the goal

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    goal = relationship("Goal", back_populates="milestones")


class Task(Base):
    """
    Tasks and actions - the actual work
    """
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    goal_id = Column(Integer, ForeignKey("goals.id"), index=True)
    milestone_id = Column(Integer, ForeignKey("milestones.id"))

    title = Column(String, nullable=False)
    description = Column(Text)

    # Scheduling
    scheduled_start = Column(DateTime, index=True)
    scheduled_end = Column(DateTime)
    estimated_duration_minutes = Column(Integer)
    actual_duration_minutes = Column(Integer)

    # Energy requirements
    required_energy_level = Column(Float)  # 0-1 scale (how much energy needed)
    preferred_time_of_day = Column(String)  # morning, afternoon, evening, night

    # Priority & Constraints
    priority = Column(Float, default=0.5)  # 0-1 scale
    deadline = Column(DateTime)
    is_flexible = Column(Boolean, default=True)  # Can be rescheduled?

    # Recurrence
    recurrence_rule = Column(String)  # RRULE format
    parent_recurring_task_id = Column(Integer, ForeignKey("tasks.id"))

    # Status
    is_completed = Column(Boolean, default=False, index=True)
    completed_at = Column(DateTime)

    # Context
    tags = Column(ARRAY(String))
    location = Column(String)

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="tasks")
    goal = relationship("Goal", back_populates="tasks")
