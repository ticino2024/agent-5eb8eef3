"""Initialize database with sample data."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings
from app.db.base import SessionLocal, engine, Base
from app.models import User, Article, Comment
from app.schemas.user import UserCreate
from app.services.user_service import UserService
from app.services.article_service import ArticleService
from app.schemas.article import ArticleCreate
from loguru import logger


def init_database():
    """Initialize database with sample data."""
    
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create sample users
        logger.info("Creating sample users...")
        
        users_data = [
            {
                "email": "john@example.com",
                "username": "johndoe",
                "password": "password123",
                "full_name": "John Doe",
            },
            {
                "email": "jane@example.com",
                "username": "janedoe",
                "password": "password123",
                "full_name": "Jane Doe",
            },
            {
                "email": "admin@example.com",
                "username": "admin",
                "password": "admin123",
                "full_name": "Admin User",
            },
        ]
        
        users = []
        for user_data in users_data:
            existing_user = UserService.get_user_by_username(db, user_data["username"])
            if not existing_user:
                user = UserService.create_user(db, UserCreate(**user_data))
                users.append(user)
                logger.info(f"Created user: {user.username}")
            else:
                users.append(existing_user)
                logger.info(f"User already exists: {existing_user.username}")
        
        # Create sample articles
        logger.info("Creating sample articles...")
        
        articles_data = [
            {
                "title": "Getting Started with Python",
                "content": """# Getting Started with Python

Python is a powerful, versatile programming language that's perfect for beginners and experts alike.

## Why Learn Python?

1. **Easy to Learn**: Python has a simple, readable syntax
2. **Versatile**: Used in web development, data science, AI, and more
3. **Large Community**: Extensive libraries and helpful community

## Installation

Download Python from [python.org](https://python.org) and follow the installation instructions.

## Your First Program

```python
print("Hello, World!")
```

That's it! You've written your first Python program.""",
                "summary": "An introduction to Python programming for beginners.",
            },
            {
                "title": "Introduction to Machine Learning",
                "content": """# Introduction to Machine Learning

Machine Learning is a subset of artificial intelligence that enables systems to learn from data.

## Types of Machine Learning

1. **Supervised Learning**: Learning from labeled data
2. **Unsupervised Learning**: Finding patterns in unlabeled data
3. **Reinforcement Learning**: Learning through trial and error

## Popular Frameworks

- TensorFlow
- PyTorch
- Scikit-learn

## Getting Started

Start with scikit-learn for classical machine learning algorithms.""",
                "summary": "A beginner's guide to machine learning concepts and frameworks.",
            },
            {
                "title": "Web Development with FastAPI",
                "content": """# Web Development with FastAPI

FastAPI is a modern, fast web framework for building APIs with Python.

## Key Features

- **Fast**: High performance, on par with NodeJS and Go
- **Type Hints**: Python type hints for better IDE support
- **Automatic Docs**: Interactive API documentation
- **Async Support**: Built on Starlette for async operations

## Simple Example

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}
```

## Why Choose FastAPI?

FastAPI combines the best features of modern Python with excellent performance.""",
                "summary": "Learn how to build APIs with FastAPI framework.",
            },
            {
                "title": "Understanding LangChain",
                "content": """# Understanding LangChain

LangChain is a framework for developing applications powered by language models.

## Core Concepts

1. **Chains**: Sequences of calls to LLMs and tools
2. **Agents**: LLMs that make decisions about actions
3. **Memory**: Maintaining context across interactions
4. **Tools**: Functions that agents can use

## Use Cases

- Chatbots
- Question Answering
- Document Analysis
- Code Generation

## Getting Started

```python
from langchain import OpenAI, LLMChain

llm = OpenAI()
chain = LLMChain(llm=llm, prompt=prompt)
```

LangChain makes it easy to build powerful AI applications.""",
                "summary": "An overview of LangChain framework for AI applications.",
            },
        ]
        
        for i, article_data in enumerate(articles_data):
            user = users[i % len(users)]  # Distribute articles among users
            existing_article = ArticleService.get_article_by_slug(
                db, 
                article_data["title"].lower().replace(" ", "-")
            )
            
            if not existing_article:
                article = ArticleService.create_article(
                    db, 
                    ArticleCreate(**article_data), 
                    user.id
                )
                # Publish some articles
                if i % 2 == 0:
                    from app.schemas.article import ArticleUpdate
                    ArticleService.update_article(
                        db, 
                        article.id, 
                        ArticleUpdate(is_published=True), 
                        user.id
                    )
                    logger.info(f"Created and published article: {article.title}")
                else:
                    logger.info(f"Created article: {article.title}")
            else:
                logger.info(f"Article already exists: {existing_article.title}")
        
        logger.info("Database initialization completed successfully!")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
