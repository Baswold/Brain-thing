"""
Database models for LifeOS
"""
from app.models.user import User, OAuthConnection
from app.models.event import Event, EventType, EventConnection
from app.models.goal import Goal, GoalStatus, GoalTimeframe, Milestone, Task
from app.models.knowledge import KnowledgeEntity, EntityRelationship, Note
from app.models.financial import Transaction, TransactionType, Subscription, Budget
from app.models.health import (
    HealthMetric,
    HealthMetricType,
    Workout,
    Experiment,
    Habit,
    HabitLog,
)

__all__ = [
    # User
    "User",
    "OAuthConnection",
    # Events
    "Event",
    "EventType",
    "EventConnection",
    # Goals
    "Goal",
    "GoalStatus",
    "GoalTimeframe",
    "Milestone",
    "Task",
    # Knowledge
    "KnowledgeEntity",
    "EntityRelationship",
    "Note",
    # Financial
    "Transaction",
    "TransactionType",
    "Subscription",
    "Budget",
    # Health
    "HealthMetric",
    "HealthMetricType",
    "Workout",
    "Experiment",
    "Habit",
    "HabitLog",
]
