"""
Timeline Engine - Core of LifeOS
Handles event storage, retrieval, and search
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from sqlalchemy.dialects.postgresql import insert
from app.models.event import Event, EventType, EventConnection
from app.models.knowledge import KnowledgeEntity


class TimelineEngine:
    """
    Core timeline engine for event management and search
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_event(
        self,
        user_id: int,
        event_type: EventType,
        title: str,
        timestamp: datetime,
        description: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Event:
        """
        Add a new event to the timeline
        """
        # Create searchable content
        searchable_content = f"{title} {description or ''}"
        if data:
            # Extract searchable fields from data
            searchable_content += " " + " ".join(str(v) for v in data.values() if v)

        event = Event(
            user_id=user_id,
            event_type=event_type,
            title=title,
            description=description,
            timestamp=timestamp,
            data=data,
            searchable_content=searchable_content,
            **kwargs,
        )

        self.db.add(event)
        await self.db.flush()
        await self.db.refresh(event)

        return event

    async def get_timeline(
        self,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        event_types: Optional[List[EventType]] = None,
        tags: Optional[List[str]] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Event]:
        """
        Get timeline events with filtering
        """
        query = select(Event).where(
            and_(Event.user_id == user_id, Event.is_deleted == False)
        )

        if start_date:
            query = query.where(Event.timestamp >= start_date)
        if end_date:
            query = query.where(Event.timestamp <= end_date)
        if event_types:
            query = query.where(Event.event_type.in_(event_types))
        if tags:
            # PostgreSQL array overlap
            query = query.where(Event.tags.overlap(tags))

        query = query.order_by(desc(Event.timestamp)).limit(limit).offset(offset)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def search_timeline(
        self,
        user_id: int,
        search_query: str,
        event_types: Optional[List[EventType]] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 50,
    ) -> List[Event]:
        """
        Full-text search across timeline
        """
        # Build search query
        query = select(Event).where(
            and_(
                Event.user_id == user_id,
                Event.is_deleted == False,
                Event.searchable_content.ilike(f"%{search_query}%"),
            )
        )

        if event_types:
            query = query.where(Event.event_type.in_(event_types))
        if start_date:
            query = query.where(Event.timestamp >= start_date)
        if end_date:
            query = query.where(Event.timestamp <= end_date)

        query = query.order_by(desc(Event.timestamp)).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_related_events(
        self, event_id: int, max_results: int = 20
    ) -> List[Event]:
        """
        Get events related to this event via the knowledge graph
        """
        # Get direct connections
        query = select(EventConnection).where(
            or_(
                EventConnection.from_event_id == event_id,
                EventConnection.to_event_id == event_id,
            )
        )

        result = await self.db.execute(query)
        connections = result.scalars().all()

        # Get connected event IDs
        related_ids = set()
        for conn in connections:
            if conn.from_event_id == event_id:
                related_ids.add(conn.to_event_id)
            else:
                related_ids.add(conn.from_event_id)

        if not related_ids:
            return []

        # Fetch related events
        events_query = select(Event).where(Event.id.in_(related_ids))
        events_result = await self.db.execute(events_query)
        return events_result.scalars().all()[:max_results]

    async def connect_events(
        self,
        from_event_id: int,
        to_event_id: int,
        connection_type: str,
        strength: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> EventConnection:
        """
        Create a connection between two events
        """
        connection = EventConnection(
            from_event_id=from_event_id,
            to_event_id=to_event_id,
            connection_type=connection_type,
            strength=strength,
            metadata=metadata,
        )

        self.db.add(connection)
        await self.db.flush()

        return connection

    async def get_context_for_query(
        self, user_id: int, query: str, max_events: int = 10
    ) -> List[Event]:
        """
        Get contextual events for a natural language query
        Uses search + recency to provide relevant context
        """
        # Search for relevant events
        events = await self.search_timeline(
            user_id=user_id, search_query=query, limit=max_events
        )

        return events

    async def get_life_snapshot(
        self, user_id: int, date: datetime, days_window: int = 7
    ) -> Dict[str, Any]:
        """
        Get a snapshot of life around a specific date
        Useful for "what was I doing when..." queries
        """
        start_date = date - timedelta(days=days_window)
        end_date = date + timedelta(days=days_window)

        # Get all events in the window
        events = await self.get_timeline(
            user_id=user_id, start_date=start_date, end_date=end_date, limit=1000
        )

        # Aggregate by type
        events_by_type = {}
        for event in events:
            type_name = event.event_type.value
            if type_name not in events_by_type:
                events_by_type[type_name] = []
            events_by_type[type_name].append(event)

        return {
            "date": date,
            "window_start": start_date,
            "window_end": end_date,
            "total_events": len(events),
            "events_by_type": {k: len(v) for k, v in events_by_type.items()},
            "events": events,
        }

    async def get_timeline_stats(self, user_id: int) -> Dict[str, Any]:
        """
        Get overall timeline statistics
        """
        # Total events
        total_query = select(func.count(Event.id)).where(
            and_(Event.user_id == user_id, Event.is_deleted == False)
        )
        total_result = await self.db.execute(total_query)
        total_events = total_result.scalar()

        # First and last event
        first_query = (
            select(Event)
            .where(and_(Event.user_id == user_id, Event.is_deleted == False))
            .order_by(Event.timestamp)
            .limit(1)
        )
        first_result = await self.db.execute(first_query)
        first_event = first_result.scalar_one_or_none()

        last_query = (
            select(Event)
            .where(and_(Event.user_id == user_id, Event.is_deleted == False))
            .order_by(desc(Event.timestamp))
            .limit(1)
        )
        last_result = await self.db.execute(last_query)
        last_event = last_result.scalar_one_or_none()

        # Events by type
        type_query = (
            select(Event.event_type, func.count(Event.id))
            .where(and_(Event.user_id == user_id, Event.is_deleted == False))
            .group_by(Event.event_type)
        )
        type_result = await self.db.execute(type_query)
        events_by_type = {row[0].value: row[1] for row in type_result}

        return {
            "total_events": total_events,
            "first_event_date": first_event.timestamp if first_event else None,
            "last_event_date": last_event.timestamp if last_event else None,
            "events_by_type": events_by_type,
            "days_tracked": (
                (last_event.timestamp - first_event.timestamp).days
                if first_event and last_event
                else 0
            ),
        }
