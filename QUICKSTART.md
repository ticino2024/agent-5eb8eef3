# Quick Start Guide

Get the Blog Platform AI Agent up and running in 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- OpenAI API key (get one at https://platform.openai.com/api-keys)

## Step-by-Step Setup

### 1. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
# Use your favorite editor (nano, vim, code, etc.)
nano .env
```

Required configuration in `.env`:
```env
OPENAI_API_KEY=sk-your-api-key-here
SECRET_KEY=change-this-to-a-random-string
```

### 2. Start the Application

```bash
# Start all services (PostgreSQL + Application)
docker-compose up -d

# Wait for services to be ready (about 10-15 seconds)
sleep 15

# Check if services are running
docker-compose ps
```

### 3. Initialize Database with Sample Data

```bash
# Run initialization script inside the container
docker-compose exec app python scripts/init_db.py

# Sync articles to vector store for AI search
docker-compose exec app python scripts/sync_vector_store.py
```

### 4. Access the Application

Open your browser and navigate to:

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Try It Out!

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "username": "demo",
    "password": "demo123",
    "full_name": "Demo User"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo&password=demo123"
```

Save the `access_token` from the response!

### 3. Query the AI Agent

```bash
curl -X POST "http://localhost:8000/api/agent/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What articles do you have about Python?",
    "session_id": "demo_session"
  }'
```

### 4. Create an Article

```bash
curl -X POST "http://localhost:8000/api/articles/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My First Article",
    "content": "# Hello World\n\nThis is my first blog post!",
    "summary": "My introduction to the blog"
  }'
```

### 5. Publish an Article

```bash
# Get the article ID from step 4, then publish it
curl -X PUT "http://localhost:8000/api/articles/ARTICLE_ID" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"is_published": true}'
```

### 6. Search with the AI Agent

```bash
curl -X POST "http://localhost:8000/api/agent/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me about the article I just created",
    "session_id": "demo_session"
  }'
```

## Sample AI Agent Queries

Try these queries with the AI agent:

```bash
# Semantic search
"Find articles about machine learning"

# Recent content
"What are the latest articles?"

# Specific article
"Tell me about the article with slug 'getting-started-with-python'"

# Author search
"What articles has johndoe written?"

# Complex query
"I'm learning Python. Can you recommend articles and explain what they cover?"

# Contextual follow-up (uses conversation memory)
"Can you give me more details about the first one?"
```

## Useful Commands

```bash
# View logs
docker-compose logs -f app

# Stop services
docker-compose down

# Restart services
docker-compose restart

# Access database
docker-compose exec postgres psql -U postgres -d blogdb

# Run tests
docker-compose exec app pytest

# Check API health
curl http://localhost:8000/health
```

## Interactive API Testing

Visit http://localhost:8000/docs for the interactive API documentation where you can:

1. Try all endpoints directly in your browser
2. See request/response schemas
3. Test authentication
4. Explore the AI agent capabilities

## Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs

# Ensure ports 5432 and 8000 are not in use
lsof -i :5432
lsof -i :8000
```

### Database connection errors
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Wait a bit longer after starting services
sleep 30
```

### OpenAI API errors
- Verify your API key in `.env`
- Check your OpenAI account has credits
- Ensure no firewall is blocking API calls

### Vector store issues
```bash
# Re-sync the vector store
docker-compose exec app python scripts/sync_vector_store.py
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system design
- See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Explore the code in the `app/` directory

## Stop the Application

```bash
# Stop and remove containers
docker-compose down

# Stop and remove containers + volumes (database data)
docker-compose down -v
```

## Development Mode

For local development without Docker:

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your settings

# Run migrations
alembic upgrade head

# Initialize database
python scripts/init_db.py

# Start server
uvicorn app.main:app --reload
```

---

**Need help?** Check the logs, review the documentation, or open an issue on GitHub.

**Enjoy using the Blog Platform AI Agent! 🚀**
