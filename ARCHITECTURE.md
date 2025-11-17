# LifeOS Architecture Documentation

## System Overview

LifeOS is a full-stack application designed to manage your entire life as if you were a project. It unifies timeline tracking, AI-powered planning, knowledge management, financial intelligence, and health optimization.

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15+ with JSONB and array support
- **Caching**: Redis 7+
- **ORM**: SQLAlchemy 2.0 with async support
- **Migrations**: Alembic
- **Task Queue**: Celery (for background processing)

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: TanStack Query (React Query)
- **HTTP Client**: Axios
- **Router**: React Router v6

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Development**: Hot-reload for both backend and frontend
- **Production**: Optimized builds with multi-stage Docker

## Core Components

### 1. Timeline Engine (`backend/app/services/timeline_engine.py`)

The heart of LifeOS. Manages all life events in a unified timeline.

**Key Features:**
- Event-sourced architecture for perfect historical reconstruction
- Full-text search across all events
- Automatic relationship detection between events
- Support for 20+ event types (emails, meetings, transactions, workouts, etc.)

**API Endpoints:**
- `POST /api/timeline/events` - Create new event
- `GET /api/timeline/events` - Get timeline with filters
- `GET /api/timeline/search` - Full-text search
- `GET /api/timeline/snapshot` - Life snapshot around a date
- `GET /api/timeline/stats` - Overall statistics

### 2. AI Planner (`backend/app/services/ai_planner.py`)

Intelligent task scheduling based on energy patterns and constraints.

**Key Features:**
- Energy-aware scheduling (learns your productivity patterns)
- Automatic task-to-timeslot matching
- Priority juggling and constraint satisfaction
- Goal drift detection
- Weekly time allocation suggestions

**API Endpoints:**
- `POST /api/planner/auto-schedule` - Auto-schedule tasks
- `GET /api/planner/available-slots` - Find available time
- `GET /api/planner/energy-profile` - Get energy by hour
- `GET /api/planner/goal-allocation` - Suggested time per goal
- `GET /api/planner/drift/{goal_id}` - Detect goal drift

### 3. Knowledge Graph Engine (`backend/app/services/knowledge_graph.py`)

Personal knowledge management with entity extraction and linking.

**Key Features:**
- Automatic entity extraction from text
- Relationship mapping between entities
- Context retrieval for topics
- Note management with auto-linking
- Connection suggestions based on co-occurrence

**API Endpoints:**
- `GET /api/knowledge/context/{topic}` - Get all context for a topic
- `POST /api/knowledge/entities` - Create entity
- `GET /api/knowledge/entities/{id}/related` - Find related entities
- `POST /api/knowledge/notes` - Create note with auto-extraction

### 4. Financial Intelligence (`backend/app/services/financial_intelligence.py`)

Subscription tracking and spending optimization.

**Key Features:**
- Automatic subscription detection from recurring transactions
- Zombie cost identification (unused subscriptions)
- Spending insights by category
- Budget tracking and alerts
- ML-based transaction categorization

**API Endpoints:**
- `POST /api/financial/subscriptions/detect` - Find subscriptions
- `POST /api/financial/subscriptions/zombies` - Find unused subs
- `GET /api/financial/insights` - Spending analytics
- `GET /api/financial/budgets/check` - Budget alerts

### 5. Health & Behavior Lab (`backend/app/api/health.py`)

Personal experimentation framework.

**Key Features:**
- Health metric tracking (heart rate, sleep, steps, etc.)
- Workout logging
- Personal experiments with statistical analysis
- Habit tracking with streak management
- Before/after comparison

**API Endpoints:**
- `POST /api/health/metrics` - Log health metric
- `GET /api/health/metrics/{type}` - Get metric history
- `POST /api/health/experiments` - Create experiment
- `GET /api/health/experiments` - List experiments

## Database Schema

### Core Tables

#### `users`
- User accounts and profiles
- Energy profile (learned productivity patterns)
- Preferences and settings

#### `events`
- All timeline events
- JSONB for flexible event data
- Full-text search vector
- Vector embeddings for semantic search
- Geographic coordinates

#### `goals`
- Long-term goals with hierarchies
- Success criteria and progress tracking
- Drift score calculation

#### `tasks`
- Actionable items linked to goals
- Energy requirements and time preferences
- Recurrence rules
- Auto-scheduling metadata

#### `knowledge_entities`
- People, places, concepts, projects
- Mention counts and importance scores
- Vector embeddings

#### `entity_relationships`
- Connections between entities
- Relationship types and strengths
- Evidence from events

#### `transactions`
- Financial transactions
- Auto-categorization
- Links to subscriptions and goals

#### `subscriptions`
- Recurring payments
- Usage tracking
- Zombie score calculation

#### `health_metrics`
- Time-series health data
- Support for multiple metric types
- Source tracking

#### `experiments`
- Personal experiments
- Independent/dependent variables
- Results and statistical significance

### Indexes

Optimized for:
- User + timestamp queries (timeline retrieval)
- Full-text search (GIN indexes on tsvector)
- Array operations (GIN indexes on tags, arrays)
- Relationship graph traversal

## Frontend Architecture

### Component Structure

```
src/
├── components/
│   └── Layout.tsx          # Main layout with navigation
├── pages/
│   ├── Dashboard.tsx       # Overview stats
│   ├── Timeline.tsx        # Event timeline
│   ├── Planner.tsx         # AI scheduling
│   ├── Knowledge.tsx       # Knowledge graph
│   ├── Financial.tsx       # Financial tracking
│   ├── Health.tsx          # Health experiments
│   └── Goals.tsx           # Goal management
├── services/
│   └── api.ts              # API client
└── main.tsx                # Entry point
```

### State Management

- **TanStack Query** for server state
- Query keys organized by feature
- Automatic cache invalidation
- Optimistic updates for mutations

### Styling

- **Tailwind CSS** utility-first approach
- Dark theme by default
- Consistent design system with primary colors
- Responsive grid layouts

## Data Flow

### 1. Event Ingestion
```
External Source → Connector → Event API → Timeline Engine → Database
                                                              ↓
                                                    Knowledge Graph
                                                    (entity extraction)
```

### 2. AI Scheduling
```
User → Create Tasks → Planner API → AI Planner Service
                                          ↓
                            1. Get energy profile
                            2. Find available slots
                            3. Match tasks to slots
                            4. Update schedules
                                          ↓
                                    Database
```

### 3. Knowledge Discovery
```
User Query → Knowledge API → Knowledge Graph Engine
                                      ↓
                        1. Search entities
                        2. Search notes
                        3. Search events
                        4. Build relationship graph
                                      ↓
                              Unified Context
```

## Deployment

### Development

```bash
docker-compose up
```

This starts:
- PostgreSQL on :5432
- Redis on :6379
- Backend API on :8000
- Frontend dev server on :3000

### Production Considerations

1. **Database**:
   - Enable connection pooling
   - Set up read replicas for analytics
   - Regular backups
   - Vector extension for embeddings

2. **Caching**:
   - Redis for session storage
   - Query result caching
   - Rate limiting

3. **Scaling**:
   - Horizontal scaling with load balancer
   - Celery workers for background tasks
   - CDN for static assets

4. **Security**:
   - JWT authentication
   - HTTPS only
   - CORS configuration
   - Rate limiting
   - Input validation

## Future Enhancements

### Planned Features

1. **AI-Powered Natural Language Queries**
   - "Show me everything about my Japan trip"
   - "When did I last exercise?"
   - Chat interface with LLM integration

2. **Data Connectors**
   - Gmail API for email events
   - Google Calendar sync
   - Plaid for banking
   - Apple Health / Fitbit
   - Spotify for music tracking

3. **Mobile Apps**
   - React Native for iOS/Android
   - Quick event capture
   - Notifications and reminders

4. **Collaborative Features**
   - Shared timelines (families/teams)
   - Joint goals
   - Collaborative knowledge bases

5. **Advanced Analytics**
   - Predictive modeling
   - Anomaly detection
   - Habit correlation analysis
   - Life pattern recognition

### Technical Improvements

1. **Performance**:
   - Implement vector search with pgvector
   - Add GraphQL endpoint
   - Server-sent events for real-time updates
   - Implement pagination properly

2. **AI/ML**:
   - Train custom NER model for entity extraction
   - Improve task-to-slot matching algorithm
   - Implement collaborative filtering for suggestions
   - Time series forecasting for goals

3. **Testing**:
   - Unit tests for all services
   - Integration tests for APIs
   - E2E tests with Playwright
   - Load testing

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

## License

MIT License - see [LICENSE](LICENSE)
