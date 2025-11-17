"""
Knowledge Graph Engine
Connects entities, extracts insights, surfaces relevant knowledge
"""
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func, desc
from app.models.knowledge import KnowledgeEntity, EntityRelationship, Note
from app.models.event import Event
import re


class KnowledgeGraphEngine:
    """
    Personal knowledge graph engine
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_entities_from_text(self, text: str) -> List[str]:
        """
        Extract potential entities from text
        Simple implementation - could be enhanced with NER models
        """
        # Extract capitalized phrases (potential names/places)
        entities = []

        # Find capitalized words (potential proper nouns)
        pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        matches = re.findall(pattern, text)

        # Filter out common words
        common_words = {"I", "The", "A", "An", "This", "That", "Monday", "Tuesday",
                        "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}

        entities = [m for m in matches if m not in common_words]

        return list(set(entities))

    async def create_or_update_entity(
        self,
        user_id: int,
        name: str,
        entity_type: str,
        properties: Optional[Dict[str, Any]] = None,
        event_id: Optional[int] = None,
    ) -> KnowledgeEntity:
        """
        Create a new entity or update existing one
        """
        # Check if entity already exists
        query = select(KnowledgeEntity).where(
            and_(
                KnowledgeEntity.user_id == user_id,
                KnowledgeEntity.name == name,
                KnowledgeEntity.entity_type == entity_type,
            )
        )
        result = await self.db.execute(query)
        entity = result.scalar_one_or_none()

        if entity:
            # Update existing
            entity.mention_count += 1
            entity.last_mentioned = datetime.utcnow()
            if event_id:
                entity.last_seen_event_id = event_id
            if properties:
                entity.properties = {**(entity.properties or {}), **properties}
        else:
            # Create new
            entity = KnowledgeEntity(
                user_id=user_id,
                name=name,
                entity_type=entity_type,
                properties=properties or {},
                mention_count=1,
                last_mentioned=datetime.utcnow(),
                first_seen_event_id=event_id,
                last_seen_event_id=event_id,
            )
            self.db.add(entity)

        await self.db.flush()
        await self.db.refresh(entity)

        return entity

    async def link_entities(
        self,
        from_entity_id: int,
        to_entity_id: int,
        relationship_type: str,
        strength: float = 1.0,
        evidence_event_id: Optional[int] = None,
    ) -> EntityRelationship:
        """
        Create or strengthen a relationship between entities
        """
        # Check if relationship exists
        query = select(EntityRelationship).where(
            and_(
                EntityRelationship.from_entity_id == from_entity_id,
                EntityRelationship.to_entity_id == to_entity_id,
                EntityRelationship.relationship_type == relationship_type,
            )
        )
        result = await self.db.execute(query)
        relationship = result.scalar_one_or_none()

        if relationship:
            # Strengthen existing relationship
            relationship.strength = min(1.0, relationship.strength + 0.1)
            if evidence_event_id:
                if relationship.evidence_event_ids:
                    relationship.evidence_event_ids.append(evidence_event_id)
                else:
                    relationship.evidence_event_ids = [evidence_event_id]
        else:
            # Create new relationship
            relationship = EntityRelationship(
                from_entity_id=from_entity_id,
                to_entity_id=to_entity_id,
                relationship_type=relationship_type,
                strength=strength,
                evidence_event_ids=[evidence_event_id] if evidence_event_id else [],
            )
            self.db.add(relationship)

        await self.db.flush()

        return relationship

    async def find_related_entities(
        self, entity_id: int, max_depth: int = 2, min_strength: float = 0.3
    ) -> List[Tuple[KnowledgeEntity, float, str]]:
        """
        Find entities related to this one
        Returns list of (entity, strength, relationship_type)
        """
        # BFS through the graph
        visited = set()
        queue = [(entity_id, 1.0, "")]  # (entity_id, accumulated_strength, path)
        results = []

        for _ in range(max_depth):
            next_queue = []

            for current_id, strength, rel_type in queue:
                if current_id in visited:
                    continue
                visited.add(current_id)

                # Get outgoing relationships
                out_query = select(EntityRelationship).where(
                    and_(
                        EntityRelationship.from_entity_id == current_id,
                        EntityRelationship.strength >= min_strength,
                    )
                )
                out_result = await self.db.execute(out_query)
                out_rels = out_result.scalars().all()

                for rel in out_rels:
                    new_strength = strength * rel.strength
                    if new_strength >= min_strength:
                        next_queue.append(
                            (rel.to_entity_id, new_strength, rel.relationship_type)
                        )

                # Get incoming relationships
                in_query = select(EntityRelationship).where(
                    and_(
                        EntityRelationship.to_entity_id == current_id,
                        EntityRelationship.strength >= min_strength,
                    )
                )
                in_result = await self.db.execute(in_query)
                in_rels = in_result.scalars().all()

                for rel in in_rels:
                    new_strength = strength * rel.strength
                    if new_strength >= min_strength:
                        next_queue.append(
                            (rel.from_entity_id, new_strength, rel.relationship_type)
                        )

            queue = next_queue

            # Get entity objects for this level
            if queue:
                entity_ids = [item[0] for item in queue]
                entities_query = select(KnowledgeEntity).where(
                    KnowledgeEntity.id.in_(entity_ids)
                )
                entities_result = await self.db.execute(entities_query)
                entities = {e.id: e for e in entities_result.scalars().all()}

                for eid, strength, rel_type in queue:
                    if eid in entities:
                        results.append((entities[eid], strength, rel_type))

        return results

    async def get_context_for_topic(
        self, user_id: int, topic: str, max_results: int = 10
    ) -> Dict[str, Any]:
        """
        Get all relevant context for a topic
        Includes entities, notes, events
        """
        # Find entities related to topic
        entities_query = select(KnowledgeEntity).where(
            and_(
                KnowledgeEntity.user_id == user_id,
                or_(
                    KnowledgeEntity.name.ilike(f"%{topic}%"),
                    KnowledgeEntity.description.ilike(f"%{topic}%"),
                ),
            )
        )
        entities_result = await self.db.execute(entities_query)
        entities = entities_result.scalars().all()

        # Find notes
        notes_query = (
            select(Note)
            .where(
                and_(
                    Note.user_id == user_id,
                    or_(
                        Note.title.ilike(f"%{topic}%"),
                        Note.content.ilike(f"%{topic}%"),
                    ),
                )
            )
            .limit(max_results)
        )
        notes_result = await self.db.execute(notes_query)
        notes = notes_result.scalars().all()

        # Find events
        events_query = (
            select(Event)
            .where(
                and_(
                    Event.user_id == user_id,
                    or_(
                        Event.title.ilike(f"%{topic}%"),
                        Event.description.ilike(f"%{topic}%"),
                        Event.searchable_content.ilike(f"%{topic}%"),
                    ),
                )
            )
            .order_by(desc(Event.timestamp))
            .limit(max_results)
        )
        events_result = await self.db.execute(events_query)
        events = events_result.scalars().all()

        return {
            "topic": topic,
            "entities": entities,
            "notes": notes,
            "events": events,
            "summary": f"Found {len(entities)} entities, {len(notes)} notes, and {len(events)} events related to '{topic}'",
        }

    async def suggest_connections(
        self, user_id: int, entity_id: int, max_suggestions: int = 5
    ) -> List[Tuple[KnowledgeEntity, str, float]]:
        """
        Suggest potential connections for an entity
        Based on co-occurrence in events
        Returns list of (entity, suggested_relationship, confidence)
        """
        # Get the entity
        entity_query = select(KnowledgeEntity).where(KnowledgeEntity.id == entity_id)
        result = await self.db.execute(entity_query)
        entity = result.scalar_one_or_none()

        if not entity:
            return []

        # Find events that mention this entity
        events_query = select(Event).where(
            and_(
                Event.user_id == user_id,
                Event.searchable_content.ilike(f"%{entity.name}%"),
            )
        )
        events_result = await self.db.execute(events_query)
        events = events_result.scalars().all()

        # Find other entities mentioned in these events
        co_occurring_entities = {}

        for event in events:
            # Find all entities in this event's text
            potential_entities = await self.extract_entities_from_text(
                event.searchable_content or ""
            )

            for entity_name in potential_entities:
                if entity_name != entity.name:
                    if entity_name not in co_occurring_entities:
                        co_occurring_entities[entity_name] = 0
                    co_occurring_entities[entity_name] += 1

        # Convert to entity objects and calculate confidence
        suggestions = []

        for entity_name, count in sorted(
            co_occurring_entities.items(), key=lambda x: x[1], reverse=True
        )[:max_suggestions]:
            # Find the entity
            other_entity_query = select(KnowledgeEntity).where(
                and_(
                    KnowledgeEntity.user_id == user_id,
                    KnowledgeEntity.name == entity_name,
                )
            )
            other_result = await self.db.execute(other_entity_query)
            other_entity = other_result.scalar_one_or_none()

            if other_entity:
                confidence = min(1.0, count / len(events))
                suggestions.append(
                    (other_entity, "related_to", confidence)
                )

        return suggestions

    async def create_note(
        self,
        user_id: int,
        content: str,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Note:
        """
        Create a new note and extract entities
        """
        note = Note(
            user_id=user_id,
            title=title,
            content=content,
            tags=tags or [],
        )

        self.db.add(note)
        await self.db.flush()

        # Extract and link entities
        entities = await self.extract_entities_from_text(content)
        linked_entity_ids = []

        for entity_name in entities:
            # Create or update entity
            entity = await self.create_or_update_entity(
                user_id=user_id,
                name=entity_name,
                entity_type="concept",  # Could be improved with NER
            )
            linked_entity_ids.append(entity.id)

        note.linked_entity_ids = linked_entity_ids
        await self.db.flush()
        await self.db.refresh(note)

        return note
