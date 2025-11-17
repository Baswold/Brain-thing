# LifeOS - The Operating System for Your Real Life

**Your entire life, unified and intelligent.**

LifeOS is a full-stack "brain outside your brain" that manages your entire life as if you were the project. Not another to-do list or calendar—a complete operating system for human existence.

## 🌟 Core Features

### 1. **Unified Life Timeline**
- Aggregates everything: messages, emails, calls, meetings, purchases, photos, notes, health data, location history
- Search your life: "Show me everything related to my Japan trip planning"
- Time-travel through your decisions and experiences

### 2. **Intelligent Personal Planner**
- **Auto-scheduling**: "Work out 3x/week, study Spanish 4h/week" → automatically finds optimal time slots
- **Energy-aware**: Learns your productivity patterns and schedules accordingly
- **Priority juggling**: Constantly rebalances based on deadlines, energy, and goals

### 3. **Financial Brain**
- Automatic subscription detection and tracking
- Zombie cost alerts: "You haven't used this in 5 months. Cancel?"
- Financial scenario planning and optimization

### 4. **Knowledge Graph of You**
- Connects your notes, articles, books, videos, conversations
- Surfaces relevant past knowledge when starting new projects
- Never lose your past thinking again

### 5. **Personal Health & Behavior Lab**
- Run experiments on yourself with measurable outcomes
- Track the actual impact of habits on mood, focus, and health
- Evidence-based personal optimization

### 6. **Long-Term Life Navigation**
- Multi-year goal decomposition
- Automatic drift detection: "You're moving away from goal X based on last 90 days"
- Connects daily actions to decade-long aspirations

## 🏗️ Architecture

### Tech Stack
- **Backend**: Python 3.11+ with FastAPI
- **Database**: PostgreSQL 15+ with vector extensions
- **Frontend**: React 18 + TypeScript
- **AI/ML**: OpenAI GPT-4, local embeddings
- **Cache**: Redis
- **Search**: PostgreSQL full-text search + vector similarity
- **Task Queue**: Celery with Redis

### System Design
```
┌─────────────────────────────────────────────────────────┐
│                     Frontend (React)                     │
│  Timeline View │ Planner │ Knowledge Graph │ Analytics  │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                    API Layer (FastAPI)                   │
│  Auth │ Timeline API │ Planning API │ Graph API │ NL    │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                   Core Engine Layer                      │
│  Timeline Engine │ AI Planner │ Knowledge Graph Engine  │
│  Financial Engine │ Health Tracker │ Goal Navigator     │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│              Data Ingestion & Connectors                 │
│  Email │ Calendar │ Bank │ Wearables │ Messages │ Docs  │
└──────────────────────────┬──────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                PostgreSQL + Redis + Files                │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
cp .env.example .env  # Configure your environment
alembic upgrade head  # Run migrations
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Running Everything (Docker)
```bash
docker-compose up
```

## 📊 Key Innovations

### Timeline Engine
- Event-sourced architecture for perfect historical reconstruction
- Sub-second search across millions of life events
- Automatic relationship detection between events

### AI Planning System
- Machine learning on your historical productivity patterns
- Constraint-based scheduling with energy optimization
- Automatic replanning when life changes

### Knowledge Graph
- Entity extraction from all your content
- Semantic search using embeddings
- Automatic concept clustering and relationship mapping

### Financial Intelligence
- ML-based transaction categorization
- Subscription lifecycle tracking
- Scenario modeling for financial decisions

## 🔒 Privacy & Security

- **Local-first option**: All data can stay on your machine
- **End-to-end encryption**: For cloud sync
- **Zero-knowledge architecture**: We can't see your data
- **Full data export**: Own your data, leave anytime
- **Open source**: Audit everything

## 📈 Roadmap

- [x] Core timeline and event system
- [x] Intelligent scheduling engine
- [x] Knowledge graph foundation
- [ ] Email/Calendar connectors
- [ ] Financial institution integrations
- [ ] Wearable device sync
- [ ] Mobile apps (iOS/Android)
- [ ] Voice interface
- [ ] Shared timelines (families/teams)
- [ ] Marketplace for custom connectors

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details

## 🌐 Links

- Documentation: [docs.lifeos.app](https://docs.lifeos.app)
- Community: [community.lifeos.app](https://community.lifeos.app)
- Twitter: [@LifeOS](https://twitter.com/LifeOS)

---

**LifeOS**: Your life, elevated through intelligence.
