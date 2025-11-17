"""
Health and behavior tracking models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Float, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
import enum
from app.db.base import Base


class HealthMetricType(str, enum.Enum):
    """Types of health metrics"""
    HEART_RATE = "heart_rate"
    HEART_RATE_VARIABILITY = "heart_rate_variability"
    BLOOD_PRESSURE = "blood_pressure"
    WEIGHT = "weight"
    BODY_FAT = "body_fat"
    STEPS = "steps"
    DISTANCE = "distance"
    CALORIES = "calories"
    SLEEP_DURATION = "sleep_duration"
    SLEEP_QUALITY = "sleep_quality"
    MOOD = "mood"
    ENERGY = "energy"
    STRESS = "stress"
    CUSTOM = "custom"


class HealthMetric(Base):
    """
    Health metrics and measurements
    """
    __tablename__ = "health_metrics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    metric_type = Column(Enum(HealthMetricType), nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String)

    timestamp = Column(DateTime, nullable=False, index=True)

    # Source
    source = Column(String)  # apple_health, fitbit, manual, etc.
    source_id = Column(String)

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_user_metric_time', 'user_id', 'metric_type', 'timestamp'),
    )


class Workout(Base):
    """
    Workout sessions
    """
    __tablename__ = "workouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    workout_type = Column(String, nullable=False)  # running, cycling, strength, yoga, etc.
    title = Column(String)
    description = Column(Text)

    # Time
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime)
    duration_minutes = Column(Integer)

    # Metrics
    distance = Column(Float)  # km
    calories = Column(Integer)
    average_heart_rate = Column(Integer)
    max_heart_rate = Column(Integer)

    # Subjective
    perceived_effort = Column(Integer)  # 1-10 scale
    mood_before = Column(Integer)  # 1-10 scale
    mood_after = Column(Integer)  # 1-10 scale

    # Source
    source = Column(String)
    source_id = Column(String)

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Experiment(Base):
    """
    Personal experiments for behavior optimization
    """
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Experiment details
    title = Column(String, nullable=False)
    description = Column(Text)
    hypothesis = Column(Text)

    # Variables
    independent_variables = Column(JSONB)  # What you're changing
    dependent_variables = Column(JSONB)  # What you're measuring

    # Timeline
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime)
    duration_days = Column(Integer)

    # Status
    is_active = Column(Boolean, default=True, index=True)
    is_completed = Column(Boolean, default=False)

    # Results
    results = Column(JSONB)
    conclusion = Column(Text)
    statistical_significance = Column(Float)

    # Tracking
    compliance_rate = Column(Float)  # How well you stuck to it

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Habit(Base):
    """
    Habit tracking
    """
    __tablename__ = "habits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    name = Column(String, nullable=False)
    description = Column(Text)

    # Frequency
    target_frequency = Column(String)  # daily, 3x_week, etc.
    target_count_per_period = Column(Integer)

    # Tracking
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    total_completions = Column(Integer, default=0)

    # Dates
    start_date = Column(DateTime, nullable=False)
    last_completed = Column(DateTime)

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class HabitLog(Base):
    """
    Individual habit completions
    """
    __tablename__ = "habit_logs"

    id = Column(Integer, primary_key=True, index=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    completed_at = Column(DateTime, nullable=False, index=True)
    note = Column(Text)

    # Context
    mood = Column(Integer)  # 1-10
    energy = Column(Integer)  # 1-10

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
