# Architecture Documentation

## System Overview

The Blog Platform AI Agent is a production-ready application that combines a RESTful API backend with an intelligent AI agent powered by LangChain. The system enables users to manage blog content while providing AI-powered search, retrieval, and conversational capabilities.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Client Layer                         │
│  (Web Browser, Mobile App, API Client, cURL, etc.)         │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTPS/REST
                      │
┌─────────────────────┴───────────────────────────────────────┐
│                    FastAPI Application                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Auth API   │  │ Articles API │  │  Agent API   │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                  │                  │              │
│  ┌──────┴──────────────────┴──────────────────┴──────┐     │
│  │           Business Logic Layer                     │     │
│  │  (User/Article/Comment Services)                   │     │
│  └──────┬─────────────────────────────────────┬──────┘     │
└─────────┼─────────────────────────────────────┼────────────┘
          │                                      │
          │                                      │
┌─────────┴──────────┐              ┌───────────┴────────────┐
│   PostgreSQL DB    │              │   LangChain Agent      │
│  ┌──────────────┐  │              │  ┌──────────────────┐ │
│  │    Users     │  │              │  │  OpenAI GPT-4    │ │
│  │   Articles   │  │              │  │  or Claude       │ │
│  │   Comments   │  │              │  └──────────────────┘ │
│  └──────────────┘  │              │  ┌──────────────────┐ │
└────────────────────┘              │  │  Agent Tools     │ │
                                    │  │  - Semantic      │ │
┌───────────────────────────────┐  │  │  - Search        │ │
│     Vector Database           │◄─┤  │  - Retrieval     │ │
│     (ChromaDB)                │  │  └──────────────────┘ │
│  ┌─────────────────────────┐  │  │  ┌──────────────────┐ │
│  │  Article Embeddings     │  │  │  │ Conversation     │ │
│  │  (OpenAI text-ada-002)  │  │  │  │ Memory           │ │
│  └─────────────────────────┘  │  │  └──────────────────┘ │
└───────────────────────────────┘  └───────────────────────┘
```

## Component Architecture

### 1. API Layer (`app/api/`)

Handles HTTP requests and responses. Each module is responsible for a specific domain:

- **auth.py**: User registration and JWT authentication
- **articles.py**: CRUD operations for blog articles
- **comments.py**: Comment management
- **agent.py**: AI agent interaction endpoints
- **dependencies.py**: Shared dependencies (authentication, DB session)

**Key Features**:
- JWT bearer token authentication
- Request validation with Pydantic
- Consistent error handling
- OpenAPI documentation generation

### 2. Business Logic Layer (`app/services/`)

Encapsulates business rules and database operations:

- **user_service.py**: User management logic
- **article_service.py**: Article operations and slug generation
- **comment_service.py**: Comment operations

**Design Pattern**: Service layer pattern for separation of concerns

### 3. Data Layer (`app/models/`, `app/db/`)

Database models and session management:

- **SQLAlchemy ORM** for database abstraction
- **Alembic** for database migrations
- **Connection pooling** for performance
- **Relationships** between users, articles, and comments

### 4. AI Agent Layer (`app/agent/`)

LangChain-based conversational AI:

#### 4.1 Agent Core (`agent.py`)

```python
BlogPlatformAgent
├── LLM (OpenAI/Anthropic)
├── Prompt Template
│   ├── System Prompt
│   ├── Chat History
│   └── Agent Scratchpad
├── Tools (8 specialized tools)
└── Memory Manager
```

**Features**:
- Function calling with OpenAI Functions
- Conversation memory per session
- Streaming responses
- Error handling and retry logic

#### 4.2 Tools (`tools.py`)

Eight specialized tools for blog operations:

1. **search_articles_semantic**: Vector-based semantic search
2. **get_article_by_id**: Retrieve by database ID
3. **get_article_by_slug**: Retrieve by URL slug
4. **list_recent_articles**: List recent content
5. **get_article_comments**: Fetch article comments
6. **get_user_articles**: Find by author
7. **search_articles_by_keyword**: Traditional search

**Tool Design**:
- Clear docstrings for LLM understanding
- Type hints for validation
- Error handling
- Database session management

#### 4.3 Vector Store (`vector_store.py`)

Manages semantic search capabilities:

```python
VectorStoreManager
├── ChromaDB Client
├── OpenAI Embeddings
├── Text Splitter (1000 chunk size)
└── Methods
    ├── add_article()
    ├── remove_article()
    ├── search_articles()
    └── sync_database()
```

**RAG Pipeline**:
1. Article published → Split into chunks → Generate embeddings → Store in ChromaDB
2. User query → Generate query embedding → Similarity search → Return relevant chunks
3. LLM combines retrieved context with query → Generate response

#### 4.4 Memory Management (`memory.py`)

Maintains conversation context:

- **ConversationBufferWindowMemory**: Keeps last N turns
- **Session-based**: Separate memory per user/session
- **Configurable**: Adjustable window size

### 5. Core Layer (`app/core/`)

Application configuration and utilities:

- **config.py**: Environment-based settings with Pydantic
- **security.py**: JWT, password hashing (bcrypt)
- **logging.py**: Structured logging with Loguru

### 6. Schema Layer (`app/schemas/`)

Pydantic models for request/response validation:

- Type validation
- Serialization/deserialization
- Documentation generation
- Clear separation of create/update/response models

## Data Flow

### 1. User Registration & Authentication Flow

```
Client → POST /api/auth/register
    ↓
Validate request (Pydantic)
    ↓
Check for existing user
    ↓
Hash password (bcrypt)
    ↓
Create user in database
    ↓
Return user data

Client → POST /api/auth/login
    ↓
Validate credentials
    ↓
Verify password hash
    ↓
Generate JWT token
    ↓
Return access token
```

### 2. Article Creation & Indexing Flow

```
Client → POST /api/articles/ (with JWT)
    ↓
Verify JWT token
    ↓
Extract user from token
    ↓
Validate article data
    ↓
Generate unique slug
    ↓
Save to database
    ↓
If published → Add to vector store
    ↓
Return article data
```

### 3. AI Agent Query Flow

```
Client → POST /api/agent/query
    ↓
Get/Create session memory
    ↓
Initialize agent executor
    ↓
Parse user query
    ↓
Agent decides which tools to use
    ↓
Execute tools (e.g., semantic search)
    ↓ 
Vector store returns relevant articles
    ↓
LLM generates response with context
    ↓
Update conversation memory
    ↓
Return response (streaming or complete)
```

### 4. Semantic Search Flow

```
User Query: "Find articles about Python"
    ↓
Generate query embedding (OpenAI)
    ↓
ChromaDB similarity search
    ↓
Return top K relevant chunks
    ↓
Extract article metadata
    ↓
Format results with context
    ↓
LLM synthesizes answer
```

## Security Architecture

### Authentication & Authorization

1. **Password Security**:
   - bcrypt hashing with salt
   - Never store plain text passwords
   - Minimum password requirements (enforced client-side)

2. **JWT Tokens**:
   - HS256 algorithm
   - Configurable expiration (default: 30 minutes)
   - Stateless authentication
   - Bearer token in Authorization header

3. **Authorization**:
   - User can only modify their own content
   - Service layer enforces ownership checks
   - Database-level foreign key constraints

### API Security

- **CORS**: Configurable allowed origins
- **Input Validation**: Pydantic schemas
- **SQL Injection Prevention**: SQLAlchemy ORM
- **Rate Limiting**: (Recommended for production)

## Scalability Considerations

### Horizontal Scaling

1. **Stateless Application**: Can run multiple instances behind load balancer
2. **Shared Database**: PostgreSQL with connection pooling
3. **Shared Vector Store**: Persistent ChromaDB storage
4. **Session Affinity**: Not required due to database-backed sessions

### Performance Optimization

1. **Database**:
   - Indexes on frequently queried columns
   - Connection pooling
   - Query optimization with SQLAlchemy

2. **Vector Store**:
   - Pre-computed embeddings
   - Batch indexing
   - Configurable chunk size

3. **Caching** (Future Enhancement):
   - Redis for frequently accessed articles
   - Cache invalidation on updates

4. **Async Operations**:
   - Async database queries
   - Async LLM calls
   - Background tasks for indexing

## Deployment Architecture

### Development
```
Docker Compose
├── PostgreSQL Container
└── Application Container
    ├── FastAPI
    ├── LangChain Agent
    └── ChromaDB
```

### Production
```
Load Balancer (nginx)
├── App Instance 1
├── App Instance 2
└── App Instance N

PostgreSQL (Primary + Replicas)

Vector Database (Managed Service)

Monitoring & Logging
├── Application Logs
├── Access Logs
└── Error Tracking
```

## Technology Choices & Rationale

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Web Framework | FastAPI | Async support, automatic docs, type hints |
| ORM | SQLAlchemy | Mature, flexible, type-safe |
| Database | PostgreSQL | ACID compliance, JSON support, reliability |
| LLM Framework | LangChain | Rich ecosystem, tool integration, memory |
| Vector DB | ChromaDB | Easy setup, good for development/small-scale |
| Embeddings | OpenAI | High quality, well-documented |
| Authentication | JWT | Stateless, scalable, standard |
| Testing | pytest | Comprehensive, fixtures, async support |

## Future Enhancements

1. **Caching Layer**: Redis for performance
2. **Search Enhancement**: ElasticSearch for advanced full-text search
3. **Real-time Features**: WebSocket support for live updates
4. **Monitoring**: Prometheus + Grafana
5. **CDN Integration**: For static assets
6. **Multi-modal Support**: Image embeddings for article images
7. **Advanced RAG**: Query rewriting, multi-query retrieval
8. **A/B Testing**: For agent prompts and configurations

## Monitoring & Observability

### Logging

- **Structured Logging**: JSON format for easy parsing
- **Log Levels**: DEBUG, INFO, WARNING, ERROR
- **Contextual Information**: Request ID, user ID, session ID

### Metrics (Recommended)

- Request rate and latency
- Error rate by endpoint
- Database query performance
- LLM token usage
- Vector search latency

### Health Checks

- `/health`: Application health
- Database connectivity
- LLM API availability
- Vector store status

## Conclusion

This architecture provides:
- **Modularity**: Clear separation of concerns
- **Scalability**: Horizontal scaling capability
- **Maintainability**: Well-organized codebase
- **Extensibility**: Easy to add new features
- **Production-Ready**: Comprehensive error handling and logging
