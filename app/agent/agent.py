"""Main LangChain agent implementation."""

from typing import AsyncIterator, Optional

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from loguru import logger

from app.agent.memory import get_memory_manager
from app.agent.tools import BLOG_TOOLS
from app.core.config import settings


class BlogPlatformAgent:
    """LangChain agent for blog platform management."""

    def __init__(self):
        """Initialize the blog platform agent."""
        self.tools = BLOG_TOOLS
        self.memory_manager = get_memory_manager()
        
        # Initialize LLM based on configuration
        if settings.LLM_PROVIDER == "openai":
            self.llm = ChatOpenAI(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                openai_api_key=settings.OPENAI_API_KEY,
                streaming=True,
            )
        elif settings.LLM_PROVIDER == "anthropic":
            self.llm = ChatAnthropic(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                anthropic_api_key=settings.ANTHROPIC_API_KEY,
                streaming=True,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")
        
        # Create prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        logger.info(f"BlogPlatformAgent initialized with {settings.LLM_PROVIDER} ({settings.LLM_MODEL})")

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the agent."""
        return """You are an intelligent AI assistant for a blog platform. Your role is to help users interact with the blog platform, find articles, get information about content, and answer questions about the blog.

Your capabilities:
1. **Semantic Search**: Search for articles using natural language queries and semantic understanding
2. **Article Retrieval**: Get full article details by ID or slug
3. **Article Listing**: List recent articles and filter by various criteria
4. **Comment Retrieval**: Access comments and discussions on articles
5. **Author Information**: Find articles by specific authors
6. **Keyword Search**: Traditional keyword-based article search

Guidelines:
- Always be helpful, accurate, and concise in your responses
- When searching for articles, use semantic search for conceptual queries and keyword search for exact matches
- Provide article IDs and slugs when referring to specific articles
- Format your responses in a clear, readable manner using markdown
- If you're unsure about something, ask clarifying questions
- Cite specific articles and authors when providing information
- Be conversational and friendly while maintaining professionalism

Remember: You have access to the blog platform's database through tools. Use them effectively to provide accurate information."""

    def create_agent_executor(self, session_id: str) -> AgentExecutor:
        """
        Create an agent executor for a specific session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Configured agent executor
        """
        memory = self.memory_manager.get_memory(session_id)
        
        # Create the agent
        agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt,
        )
        
        # Create agent executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=memory,
            verbose=settings.DEBUG,
            handle_parsing_errors=True,
            max_iterations=5,
        )
        
        return agent_executor

    async def run(self, query: str, session_id: str = "default") -> str:
        """
        Run the agent with a query.
        
        Args:
            query: User query
            session_id: Session identifier for conversation memory
            
        Returns:
            Agent response
        """
        try:
            agent_executor = self.create_agent_executor(session_id)
            
            result = await agent_executor.ainvoke({"input": query})
            
            return result["output"]
        
        except Exception as e:
            logger.error(f"Error in agent execution: {e}")
            return f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question."

    async def stream(self, query: str, session_id: str = "default") -> AsyncIterator[str]:
        """
        Stream agent responses.
        
        Args:
            query: User query
            session_id: Session identifier for conversation memory
            
        Yields:
            Response chunks
        """
        try:
            agent_executor = self.create_agent_executor(session_id)
            
            # Stream the response
            async for chunk in agent_executor.astream({"input": query}):
                if "output" in chunk:
                    yield chunk["output"]
                elif "intermediate_step" in chunk:
                    # Optionally yield tool usage information
                    if settings.DEBUG:
                        action, observation = chunk["intermediate_step"][0]
                        yield f"\n[Using tool: {action.tool}]\n"
        
        except Exception as e:
            logger.error(f"Error in agent streaming: {e}")
            yield f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question."

    def clear_session(self, session_id: str) -> None:
        """
        Clear conversation history for a session.
        
        Args:
            session_id: Session identifier
        """
        self.memory_manager.clear_memory(session_id)
        logger.info(f"Cleared session: {session_id}")

    def get_conversation_history(self, session_id: str) -> str:
        """
        Get conversation history for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Formatted conversation history
        """
        return self.memory_manager.get_conversation_history(session_id)


# Global agent instance
_agent: Optional[BlogPlatformAgent] = None


def get_agent() -> BlogPlatformAgent:
    """Get or create the global agent instance."""
    global _agent
    if _agent is None:
        _agent = BlogPlatformAgent()
    return _agent
