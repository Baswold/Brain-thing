"""
Knowledge graph models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
from app.db.base import Base


class KnowledgeEntity(Base):
    """
    Entities in your personal knowledge graph
    People, places, concepts, projects, etc.
    """
    __tablename__ = "knowledge_entities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Core
    entity_type = Column(String, nullable=False, index=True)  # person, place, concept, project, etc.
    name = Column(String, nullable=False, index=True)
    description = Column(Text)

    # Properties (flexible storage for entity-specific data)
    properties = Column(JSONB)

    # Embeddings for semantic search
    embedding = Column(ARRAY(Float))

    # Importance & Frequency
    importance = Column(Float, default=0.5)
    mention_count = Column(Integer, default=0)
    last_mentioned = Column(DateTime)

    # Related events
    first_seen_event_id = Column(Integer, ForeignKey("events.id"))
    last_seen_event_id = Column(Integer, ForeignKey("events.id"))

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="entities")

    __table_args__ = (
        Index('idx_user_entity_type', 'user_id', 'entity_type'),
        Index('idx_entity_name', 'name'),
    )


class EntityRelationship(Base):
    """
    Relationships between entities in the knowledge graph
    """
    __tablename__ = "entity_relationships"

    id = Column(Integer, primary_key=True, index=True)
    from_entity_id = Column(Integer, ForeignKey("knowledge_entities.id"), nullable=False, index=True)
    to_entity_id = Column(Integer, ForeignKey("knowledge_entities.id"), nullable=False, index=True)

    relationship_type = Column(String, nullable=False)  # works_with, related_to, part_of, etc.
    strength = Column(Float, default=1.0)  # Connection strength

    # Evidence
    evidence_event_ids = Column(ARRAY(Integer))  # Events that support this relationship

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Note(Base):
    """
    User notes and thoughts
    """
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    title = Column(String)
    content = Column(Text, nullable=False)
    content_type = Column(String, default="markdown")  # markdown, plain, html

    # Embeddings
    embedding = Column(ARRAY(Float))

    # Organization
    tags = Column(ARRAY(String))
    folder = Column(String)

    # Linked entities
    linked_entity_ids = Column(ARRAY(Integer))
    linked_event_ids = Column(ARRAY(Integer))

    # Source
    source = Column(String)  # manual, voice, import, etc.
    source_url = Column(String)

    is_archived = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
        Index('idx_tags', 'tags', postgresql_using='gin'),
    )
