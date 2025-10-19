"""Vector store management for RAG."""

from typing import List, Optional

import chromadb
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from loguru import logger
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.article import Article


class VectorStoreManager:
    """Manage vector store for article embeddings."""

    def __init__(self):
        """Initialize vector store manager."""
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        # Initialize Chroma client
        self.client = chromadb.Client(
            Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
            )
        )
        
        self.vectorstore = Chroma(
            client=self.client,
            collection_name=settings.CHROMA_COLLECTION_NAME,
            embedding_function=self.embeddings,
            persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
        )
        
        logger.info("Vector store initialized")

    def add_article(self, article: Article) -> None:
        """
        Add or update article in vector store.
        
        Args:
            article: Article to add to vector store
        """
        try:
            # Only index published articles
            if not article.is_published:
                logger.info(f"Skipping unpublished article {article.id}")
                return

            # Combine title and content for better context
            full_text = f"Title: {article.title}\n\n{article.content}"
            if article.summary:
                full_text = f"Title: {article.title}\nSummary: {article.summary}\n\n{article.content}"

            # Split text into chunks
            chunks = self.text_splitter.split_text(full_text)

            # Create metadata
            metadatas = [
                {
                    "article_id": article.id,
                    "title": article.title,
                    "slug": article.slug,
                    "author_id": article.author_id,
                    "chunk_index": i,
                }
                for i in range(len(chunks))
            ]

            # Create unique IDs
            ids = [f"article_{article.id}_chunk_{i}" for i in range(len(chunks))]

            # Add to vector store
            self.vectorstore.add_texts(texts=chunks, metadatas=metadatas, ids=ids)
            
            logger.info(f"Added article {article.id} to vector store with {len(chunks)} chunks")

        except Exception as e:
            logger.error(f"Error adding article {article.id} to vector store: {e}")

    def remove_article(self, article_id: int) -> None:
        """
        Remove article from vector store.
        
        Args:
            article_id: ID of article to remove
        """
        try:
            # Query for all chunks of this article
            collection = self.client.get_collection(settings.CHROMA_COLLECTION_NAME)
            results = collection.get(where={"article_id": article_id})
            
            if results and results["ids"]:
                collection.delete(ids=results["ids"])
                logger.info(f"Removed article {article_id} from vector store")
        
        except Exception as e:
            logger.error(f"Error removing article {article_id} from vector store: {e}")

    def search_articles(
        self, query: str, top_k: int = 5, filter_dict: Optional[dict] = None
    ) -> List[dict]:
        """
        Search articles using semantic similarity.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter_dict: Optional metadata filters
            
        Returns:
            List of search results with metadata
        """
        try:
            results = self.vectorstore.similarity_search_with_score(
                query, k=top_k, filter=filter_dict
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": score,
                })
            
            return formatted_results
        
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []

    def sync_database(self, db: Session) -> None:
        """
        Sync all published articles from database to vector store.
        
        Args:
            db: Database session
        """
        try:
            articles = db.query(Article).filter(Article.is_published == True).all()
            
            logger.info(f"Syncing {len(articles)} articles to vector store")
            
            for article in articles:
                self.add_article(article)
            
            logger.info("Vector store sync completed")
        
        except Exception as e:
            logger.error(f"Error syncing vector store: {e}")


# Global vector store instance
vector_store_manager: Optional[VectorStoreManager] = None


def get_vector_store() -> VectorStoreManager:
    """Get or create vector store manager instance."""
    global vector_store_manager
    if vector_store_manager is None:
        vector_store_manager = VectorStoreManager()
    return vector_store_manager
