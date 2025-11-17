# LifeOS Setup Guide

## Quick Start with Docker (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/your-username/lifeos.git
cd lifeos
```

2. **Start everything**
```bash
docker-compose up
```

That's it! The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

## Manual Setup (Development)

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

### Backend Setup

1. **Navigate to backend directory**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment**
```bash
cp .env.example .env
# Edit .env and configure your database and API keys
```

5. **Run migrations**
```bash
alembic upgrade head
```

6. **Start the server**
```bash
uvicorn app.main:app --reload
```

Backend will be available at http://localhost:8000

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Start development server**
```bash
npm run dev
```

Frontend will be available at http://localhost:3000

## Database Setup

### PostgreSQL

1. **Create database**
```sql
CREATE DATABASE lifeos;
CREATE USER lifeos WITH PASSWORD 'lifeos';
GRANT ALL PRIVILEGES ON DATABASE lifeos TO lifeos;
```

2. **Enable extensions (optional but recommended)**
```sql
\c lifeos
CREATE EXTENSION IF NOT EXISTS pg_trgm;  -- For fuzzy text search
CREATE EXTENSION IF NOT EXISTS vector;    -- For embeddings (if using pgvector)
```

## Configuration

### Environment Variables

#### Backend (.env)

```env
# Application
APP_NAME=LifeOS
APP_VERSION=0.1.0
DEBUG=True
SECRET_KEY=your-secret-key-change-this

# Database
DATABASE_URL=postgresql://lifeos:lifeos@localhost:5432/lifeos

# Redis
REDIS_URL=redis://localhost:6379/0

# AI Services (optional)
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key

# OAuth (optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Plaid (optional, for banking)
PLAID_CLIENT_ID=your-plaid-client-id
PLAID_SECRET=your-plaid-secret
PLAID_ENV=sandbox

# Feature Flags
ENABLE_AI_PLANNING=True
ENABLE_KNOWLEDGE_GRAPH=True
ENABLE_FINANCIAL_TRACKING=True
ENABLE_HEALTH_TRACKING=True
```

#### Frontend (.env)

```env
VITE_API_URL=http://localhost:8000
```

## First Run

### Create Sample Data

You can create sample data through the API:

1. **Create a user** (currently hardcoded to user_id=1)

2. **Create some events**
```bash
curl -X POST http://localhost:8000/api/timeline/events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "note",
    "title": "First note in LifeOS",
    "description": "Testing the timeline",
    "timestamp": "2024-01-15T10:00:00Z",
    "tags": ["test", "first"]
  }'
```

3. **Create a goal**
```bash
curl -X POST http://localhost:8000/api/goals/goals \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Build LifeOS",
    "description": "Create an amazing life OS",
    "timeframe": "multi_year",
    "importance": 0.9
  }'
```

4. **Create some tasks**
```bash
curl -X POST http://localhost:8000/api/goals/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Write documentation",
    "estimated_duration_minutes": 120,
    "priority": 0.8
  }'
```

## Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Common Issues

### Database Connection Errors

**Issue**: `psycopg2.OperationalError: could not connect to server`

**Solution**:
- Ensure PostgreSQL is running: `sudo service postgresql status`
- Check connection string in `.env`
- Verify database exists: `psql -l`

### Port Already in Use

**Issue**: `Error: Port 8000 already in use`

**Solution**:
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9
```

### Module Not Found Errors

**Issue**: `ModuleNotFoundError: No module named 'app'`

**Solution**:
```bash
# Ensure you're in the backend directory and venv is activated
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend Build Errors

**Issue**: Node/TypeScript errors

**Solution**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/api/docs for interactive API documentation

2. **Import your data**: Set up connectors for Gmail, Calendar, banking, etc.

3. **Customize**: Adjust the frontend theme, add custom event types, create your own analytics

4. **Deploy**: See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment guide

## Getting Help

- **Documentation**: Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- **Issues**: Report bugs at https://github.com/your-username/lifeos/issues
- **Community**: Join discussions at https://community.lifeos.app

## Development Tips

1. **Hot Reload**: Both backend and frontend support hot reload in development mode

2. **Database Migrations**: After changing models, create a migration:
   ```bash
   alembic revision --autogenerate -m "Description of changes"
   alembic upgrade head
   ```

3. **API Testing**: Use the interactive docs at `/api/docs` or tools like Postman

4. **Frontend Development**: React DevTools and Redux DevTools are very helpful

5. **Debugging**: Set `DEBUG=True` in backend `.env` for detailed error messages

## Performance Optimization

1. **Database Indexing**: Already optimized for common queries

2. **Caching**: Redis caching is enabled for expensive queries

3. **Frontend**: Production builds are optimized with Vite

4. **Monitoring**: Add Prometheus metrics for production monitoring

Happy building! 🚀
