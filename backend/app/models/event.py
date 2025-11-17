"""
Event models - the core of the timeline
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey, Enum, Index, Float
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB, ARRAY, TSVECTOR
import enum
from app.db.base import Base


class EventType(str, enum.Enum):
    """Types of events in the timeline"""
    # Communication
    EMAIL = "email"
    MESSAGE = "message"
    CALL = "call"
    MEETING = "meeting"

    # Financial
    TRANSACTION = "transaction"
    SUBSCRIPTION_PAYMENT = "subscription_payment"

    # Content
    NOTE = "note"
    DOCUMENT = "document"
    PHOTO = "photo"
    VIDEO = "video"
    BOOKMARK = "bookmark"
    ARTICLE = "article"

    # Health
    WORKOUT = "workout"
    SLEEP = "sleep"
    HEALTH_METRIC = "health_metric"
    MEAL = "meal"

    # Location
    LOCATION_VISIT = "location_visit"
    TRIP = "trip"

    # Productivity
    TASK_COMPLETED = "task_completed"
    GOAL_MILESTONE = "goal_milestone"
    PROJECT_UPDATE = "project_update"

    # Life
    PURCHASE = "purchase"
    DECISION = "decision"
    INSIGHT = "insight"
    HABIT_LOG = "habit_log"

    # System
    IMPORT = "import"
    CUSTOM = "custom"


class Event(Base):
    """
    Core event model - everything in your life timeline
    Event-sourced architecture for perfect reconstruction
    """
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Event metadata
    event_type = Column(Enum(EventType), nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)

    # Time
    timestamp = Column(DateTime, nullable=False, index=True)
    end_timestamp = Column(DateTime)  # For events with duration
    timezone = Column(String)

    # Source tracking
    source = Column(String)  # gmail, apple_health, manual, etc.
    source_id = Column(String)  # Original ID from source system

    # Rich data
    data = Column(JSONB)  # Event-specific data (email body, health metrics, etc.)
    metadata = Column(JSONB)  # Additional metadata

    # Content for search
    searchable_content = Column(Text)  # Concatenated searchable text
    search_vector = Column(TSVECTOR)  # PostgreSQL full-text search

    # Embeddings for semantic search
    embedding = Column(ARRAY(Float))  # Vector embedding for similarity search

    # Location
    location = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)

    # Relationships & Context
    tags = Column(ARRAY(String))
    participants = Column(ARRAY(String))  # People involved
    related_entity_ids = Column(ARRAY(Integer))  # Links to knowledge entities

    # Importance & Energy
    importance_score = Column(Float, default=0.5)  # 0-1 scale
    energy_impact = Column(Float)  # How much energy this took/gave (-1 to 1)

    # State
    is_deleted = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="events")

    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_user_type_timestamp', 'user_id', 'event_type', 'timestamp'),
        Index('idx_search_vector', 'search_vector', postgresql_using='gin'),
        Index('idx_tags', 'tags', postgresql_using='gin'),
    )


class EventConnection(Base):
    """
    Connections between events (relationships, causality, etc.)
    Powers the knowledge graph
    """
    __tablename__ = "event_connections"

    id = Column(Integer, primary_key=True, index=True)
    from_event_id = Column(Integer, ForeignKey("events.id"), nullable=False, index=True)
    to_event_id = Column(Integer, ForeignKey("events.id"), nullable=False, index=True)

    connection_type = Column(String, nullable=False)  # related_to, caused_by, part_of, etc.
    strength = Column(Float, default=1.0)  # 0-1 connection strength

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_from_event', 'from_event_id'),
        Index('idx_to_event', 'to_event_id'),
    )
