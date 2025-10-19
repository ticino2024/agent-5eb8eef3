"""LangChain tools for the blog platform agent."""

from typing import Optional

from langchain.tools import tool
from loguru import logger
from sqlalchemy.orm import Session

from app.agent.vector_store import get_vector_store
from app.db.base import SessionLocal
from app.models.article import Article
from app.models.user import User
from app.schemas.article import ArticleCreate
from app.services.article_service import ArticleService
from app.services.comment_service import CommentService
from app.services.user_service import UserService


def get_db_session() -> Session:
    """Get database session for tools."""
    return SessionLocal()


@tool
def search_articles_semantic(query: str, top_k: int = 5) -> str:
    """
    Search for blog articles using semantic similarity.
    Use this when the user asks about article content or topics.
    
    Args:
        query: The search query
        top_k: Number of results to return (default: 5)
        
    Returns:
        String containing search results
    """
    try:
        vector_store = get_vector_store()
        results = vector_store.search_articles(query, top_k=top_k)
        
        if not results:
            return "No articles found matching your query."
        
        output = f"Found {len(results)} relevant articles:\n\n"
        
        for i, result in enumerate(results, 1):
            metadata = result["metadata"]
            output += f"{i}. **{metadata['title']}** (Article ID: {metadata['article_id']})\n"
            output += f"   Slug: {metadata['slug']}\n"
            output += f"   Relevance Score: {result['score']:.4f}\n"
            output += f"   Excerpt: {result['content'][:200]}...\n\n"
        
        return output
    
    except Exception as e:
        logger.error(f"Error in search_articles_semantic: {e}")
        return f"Error searching articles: {str(e)}"


@tool
def get_article_by_id(article_id: int) -> str:
    """
    Get full details of a blog article by its ID.
    Use this when you need complete article information.
    
    Args:
        article_id: The ID of the article
        
    Returns:
        String containing article details
    """
    try:
        db = get_db_session()
        article = ArticleService.get_article(db, article_id=article_id)
        
        if not article:
            return f"Article with ID {article_id} not found."
        
        output = f"**{article.title}**\n\n"
        output += f"Slug: {article.slug}\n"
        output += f"Author: {article.author.username} ({article.author.email})\n"
        output += f"Published: {article.is_published}\n"
        output += f"Created: {article.created_at}\n"
        
        if article.summary:
            output += f"\nSummary: {article.summary}\n"
        
        output += f"\nContent:\n{article.content}\n"
        
        db.close()
        return output
    
    except Exception as e:
        logger.error(f"Error in get_article_by_id: {e}")
        return f"Error retrieving article: {str(e)}"


@tool
def get_article_by_slug(slug: str) -> str:
    """
    Get full details of a blog article by its slug.
    Use this when you have the article's URL slug.
    
    Args:
        slug: The slug of the article
        
    Returns:
        String containing article details
    """
    try:
        db = get_db_session()
        article = ArticleService.get_article_by_slug(db, slug=slug)
        
        if not article:
            return f"Article with slug '{slug}' not found."
        
        output = f"**{article.title}** (ID: {article.id})\n\n"
        output += f"Slug: {article.slug}\n"
        output += f"Author: {article.author.username}\n"
        output += f"Published: {article.is_published}\n"
        
        if article.summary:
            output += f"\nSummary: {article.summary}\n"
        
        output += f"\nContent:\n{article.content}\n"
        
        db.close()
        return output
    
    except Exception as e:
        logger.error(f"Error in get_article_by_slug: {e}")
        return f"Error retrieving article: {str(e)}"


@tool
def list_recent_articles(limit: int = 10, published_only: bool = True) -> str:
    """
    List recent blog articles.
    Use this to show the latest articles on the platform.
    
    Args:
        limit: Maximum number of articles to return (default: 10)
        published_only: Only show published articles (default: True)
        
    Returns:
        String containing list of articles
    """
    try:
        db = get_db_session()
        articles = ArticleService.get_articles(
            db, skip=0, limit=limit, published_only=published_only
        )
        
        if not articles:
            return "No articles found."
        
        output = f"Recent Articles ({len(articles)}):\n\n"
        
        for i, article in enumerate(articles, 1):
            output += f"{i}. **{article.title}** (ID: {article.id})\n"
            output += f"   Author: {article.author.username}\n"
            output += f"   Slug: {article.slug}\n"
            output += f"   Published: {article.is_published}\n"
            output += f"   Created: {article.created_at}\n"
            
            if article.summary:
                output += f"   Summary: {article.summary[:100]}...\n"
            
            output += "\n"
        
        db.close()
        return output
    
    except Exception as e:
        logger.error(f"Error in list_recent_articles: {e}")
        return f"Error listing articles: {str(e)}"


@tool
def get_article_comments(article_id: int, limit: int = 20) -> str:
    """
    Get comments for a specific article.
    Use this to retrieve discussion on an article.
    
    Args:
        article_id: The ID of the article
        limit: Maximum number of comments to return (default: 20)
        
    Returns:
        String containing comments
    """
    try:
        db = get_db_session()
        comments = CommentService.get_comments_by_article(
            db, article_id=article_id, skip=0, limit=limit
        )
        
        if not comments:
            return f"No comments found for article {article_id}."
        
        output = f"Comments for Article {article_id} ({len(comments)}):\n\n"
        
        for i, comment in enumerate(comments, 1):
            output += f"{i}. **{comment.author.username}** at {comment.created_at}\n"
            output += f"   {comment.content}\n\n"
        
        db.close()
        return output
    
    except Exception as e:
        logger.error(f"Error in get_article_comments: {e}")
        return f"Error retrieving comments: {str(e)}"


@tool
def get_user_articles(username: str, limit: int = 10) -> str:
    """
    Get articles written by a specific user.
    Use this to find all articles from a particular author.
    
    Args:
        username: The username of the author
        limit: Maximum number of articles to return (default: 10)
        
    Returns:
        String containing user's articles
    """
    try:
        db = get_db_session()
        user = UserService.get_user_by_username(db, username=username)
        
        if not user:
            return f"User '{username}' not found."
        
        articles = ArticleService.get_articles_by_author(
            db, author_id=user.id, skip=0, limit=limit
        )
        
        if not articles:
            return f"No articles found for user '{username}'."
        
        output = f"Articles by {username} ({len(articles)}):\n\n"
        
        for i, article in enumerate(articles, 1):
            output += f"{i}. **{article.title}** (ID: {article.id})\n"
            output += f"   Slug: {article.slug}\n"
            output += f"   Published: {article.is_published}\n"
            output += f"   Created: {article.created_at}\n\n"
        
        db.close()
        return output
    
    except Exception as e:
        logger.error(f"Error in get_user_articles: {e}")
        return f"Error retrieving user articles: {str(e)}"


@tool
def search_articles_by_keyword(keyword: str, limit: int = 10) -> str:
    """
    Search articles by keyword in title or content (traditional search).
    Use this for exact keyword matching.
    
    Args:
        keyword: The keyword to search for
        limit: Maximum number of articles to return (default: 10)
        
    Returns:
        String containing search results
    """
    try:
        db = get_db_session()
        articles = ArticleService.search_articles(db, query=keyword, skip=0, limit=limit)
        
        if not articles:
            return f"No articles found matching keyword '{keyword}'."
        
        output = f"Articles matching '{keyword}' ({len(articles)}):\n\n"
        
        for i, article in enumerate(articles, 1):
            output += f"{i}. **{article.title}** (ID: {article.id})\n"
            output += f"   Author: {article.author.username}\n"
            output += f"   Slug: {article.slug}\n"
            
            if article.summary:
                output += f"   Summary: {article.summary[:100]}...\n"
            
            output += "\n"
        
        db.close()
        return output
    
    except Exception as e:
        logger.error(f"Error in search_articles_by_keyword: {e}")
        return f"Error searching articles: {str(e)}"


# List of all tools
BLOG_TOOLS = [
    search_articles_semantic,
    get_article_by_id,
    get_article_by_slug,
    list_recent_articles,
    get_article_comments,
    get_user_articles,
    search_articles_by_keyword,
]
