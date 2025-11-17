"""
Knowledge Graph API endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.db.base import get_db
from app.services.knowledge_graph import KnowledgeGraphEngine
from pydantic import BaseModel


router = APIRouter()


# Request/Response models
class EntityCreate(BaseModel):
    name: str
    entity_type: str
    description: Optional[str] = None
    properties: Optional[dict] = None


class EntityResponse(BaseModel):
    id: int
    name: str
    entity_type: str
    description: Optional[str]
    mention_count: int
    importance: float

    class Config:
        from_attributes = True


class NoteCreate(BaseModel):
    title: Optional[str] = None
    content: str
    tags: Optional[List[str]] = None


class NoteResponse(BaseModel):
    id: int
    title: Optional[str]
    content: str
    tags: Optional[List[str]]
    created_at: str

    class Config:
        from_attributes = True


# Endpoints
@router.post("/entities", response_model=EntityResponse)
async def create_entity(
    entity: EntityCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new knowledge entity
    """
    engine = KnowledgeGraphEngine(db)

    new_entity = await engine.create_or_update_entity(
        user_id=user_id,
        name=entity.name,
        entity_type=entity.entity_type,
        properties=entity.properties,
    )

    await db.commit()

    return new_entity


@router.get("/entities/{entity_id}/related")
async def get_related_entities(
    entity_id: int,
    max_depth: int = 2,
    min_strength: float = 0.3,
    db: AsyncSession = Depends(get_db),
):
    """
    Find entities related to this one
    """
    engine = KnowledgeGraphEngine(db)

    related = await engine.find_related_entities(entity_id, max_depth, min_strength)

    return [
        {
            "entity": EntityResponse.model_validate(entity),
            "strength": strength,
            "relationship_type": rel_type,
        }
        for entity, strength, rel_type in related
    ]


@router.post("/entities/{from_entity_id}/link/{to_entity_id}")
async def link_entities(
    from_entity_id: int,
    to_entity_id: int,
    relationship_type: str,
    strength: float = 1.0,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a relationship between two entities
    """
    engine = KnowledgeGraphEngine(db)

    relationship = await engine.link_entities(
        from_entity_id=from_entity_id,
        to_entity_id=to_entity_id,
        relationship_type=relationship_type,
        strength=strength,
    )

    await db.commit()

    return {
        "from_entity_id": from_entity_id,
        "to_entity_id": to_entity_id,
        "relationship_type": relationship_type,
        "strength": strength,
    }


@router.get("/context/{topic}")
async def get_context_for_topic(
    topic: str,
    max_results: int = 10,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get all relevant context for a topic
    """
    engine = KnowledgeGraphEngine(db)

    context = await engine.get_context_for_topic(user_id, topic, max_results)

    # Format response
    return {
        "topic": topic,
        "summary": context["summary"],
        "entities": [EntityResponse.model_validate(e) for e in context["entities"]],
        "notes_count": len(context["notes"]),
        "events_count": len(context["events"]),
    }


@router.get("/entities/{entity_id}/suggestions")
async def suggest_connections(
    entity_id: int,
    max_suggestions: int = 5,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Suggest potential connections for an entity
    """
    engine = KnowledgeGraphEngine(db)

    suggestions = await engine.suggest_connections(user_id, entity_id, max_suggestions)

    return [
        {
            "entity": EntityResponse.model_validate(entity),
            "suggested_relationship": rel_type,
            "confidence": confidence,
        }
        for entity, rel_type, confidence in suggestions
    ]


@router.post("/notes", response_model=NoteResponse)
async def create_note(
    note: NoteCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new note with automatic entity extraction
    """
    engine = KnowledgeGraphEngine(db)

    new_note = await engine.create_note(
        user_id=user_id,
        content=note.content,
        title=note.title,
        tags=note.tags,
    )

    await db.commit()

    return NoteResponse(
        id=new_note.id,
        title=new_note.title,
        content=new_note.content,
        tags=new_note.tags,
        created_at=new_note.created_at.isoformat(),
    )
