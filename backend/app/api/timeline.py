"""
Timeline API endpoints
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime
from app.db.base import get_db
from app.services.timeline_engine import TimelineEngine
from app.models.event import EventType
from pydantic import BaseModel


router = APIRouter()


# Request/Response models
class EventCreate(BaseModel):
    event_type: EventType
    title: str
    description: Optional[str] = None
    timestamp: datetime
    end_timestamp: Optional[datetime] = None
    data: Optional[dict] = None
    tags: Optional[List[str]] = None
    location: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    event_type: EventType
    title: str
    description: Optional[str]
    timestamp: datetime
    end_timestamp: Optional[datetime]
    tags: Optional[List[str]]
    importance_score: float

    class Config:
        from_attributes = True


# Endpoints
@router.post("/events", response_model=EventResponse)
async def create_event(
    event: EventCreate,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new event in the timeline
    """
    engine = TimelineEngine(db)

    new_event = await engine.add_event(
        user_id=user_id,
        event_type=event.event_type,
        title=event.title,
        description=event.description,
        timestamp=event.timestamp,
        end_timestamp=event.end_timestamp,
        data=event.data,
        tags=event.tags,
        location=event.location,
    )

    await db.commit()

    return new_event


@router.get("/events", response_model=List[EventResponse])
async def get_timeline(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    event_types: Optional[str] = Query(None),  # Comma-separated
    tags: Optional[str] = Query(None),  # Comma-separated
    limit: int = 100,
    offset: int = 0,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get timeline events with filtering
    """
    engine = TimelineEngine(db)

    # Parse comma-separated values
    event_types_list = (
        [EventType(t.strip()) for t in event_types.split(",")]
        if event_types
        else None
    )
    tags_list = [t.strip() for t in tags.split(",")] if tags else None

    events = await engine.get_timeline(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        event_types=event_types_list,
        tags=tags_list,
        limit=limit,
        offset=offset,
    )

    return events


@router.get("/search", response_model=List[EventResponse])
async def search_timeline(
    query: str,
    event_types: Optional[str] = Query(None),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 50,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Full-text search across timeline
    """
    engine = TimelineEngine(db)

    event_types_list = (
        [EventType(t.strip()) for t in event_types.split(",")]
        if event_types
        else None
    )

    events = await engine.search_timeline(
        user_id=user_id,
        search_query=query,
        event_types=event_types_list,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )

    return events


@router.get("/events/{event_id}/related", response_model=List[EventResponse])
async def get_related_events(
    event_id: int,
    max_results: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """
    Get events related to a specific event
    """
    engine = TimelineEngine(db)

    events = await engine.get_related_events(event_id, max_results)

    return events


@router.get("/snapshot")
async def get_life_snapshot(
    date: datetime,
    days_window: int = 7,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get a snapshot of life around a specific date
    """
    engine = TimelineEngine(db)

    snapshot = await engine.get_life_snapshot(user_id, date, days_window)

    return snapshot


@router.get("/stats")
async def get_timeline_stats(
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get overall timeline statistics
    """
    engine = TimelineEngine(db)

    stats = await engine.get_timeline_stats(user_id)

    return stats
