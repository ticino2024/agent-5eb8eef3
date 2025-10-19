"""Agent API routes."""

from typing import Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.agent.agent import get_agent
from loguru import logger

router = APIRouter(prefix="/agent", tags=["AI Agent"])


class QueryRequest(BaseModel):
    """Query request model."""

    query: str
    session_id: Optional[str] = "default"
    stream: bool = False


class QueryResponse(BaseModel):
    """Query response model."""

    response: str
    session_id: str


class ClearSessionRequest(BaseModel):
    """Clear session request model."""

    session_id: str = "default"


@router.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """
    Query the AI agent.
    
    Args:
        request: Query request containing the user's question
        
    Returns:
        Agent's response
    """
    try:
        agent = get_agent()
        
        if request.stream:
            # Return streaming response
            async def generate():
                async for chunk in agent.stream(request.query, request.session_id):
                    yield chunk
            
            return StreamingResponse(generate(), media_type="text/plain")
        
        # Non-streaming response
        response = await agent.run(request.query, request.session_id)
        
        return QueryResponse(response=response, session_id=request.session_id)
    
    except Exception as e:
        logger.error(f"Error in query_agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def stream_agent(request: QueryRequest):
    """
    Stream agent responses.
    
    Args:
        request: Query request containing the user's question
        
    Returns:
        Streaming response
    """
    try:
        agent = get_agent()
        
        async def generate():
            async for chunk in agent.stream(request.query, request.session_id):
                yield chunk
        
        return StreamingResponse(generate(), media_type="text/plain")
    
    except Exception as e:
        logger.error(f"Error in stream_agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear-session")
async def clear_session(request: ClearSessionRequest):
    """
    Clear conversation history for a session.
    
    Args:
        request: Clear session request
        
    Returns:
        Success message
    """
    try:
        agent = get_agent()
        agent.clear_session(request.session_id)
        
        return {"message": f"Session '{request.session_id}' cleared successfully"}
    
    except Exception as e:
        logger.error(f"Error in clear_session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}")
async def get_conversation_history(session_id: str = "default"):
    """
    Get conversation history for a session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Conversation history
    """
    try:
        agent = get_agent()
        history = agent.get_conversation_history(session_id)
        
        return {"session_id": session_id, "history": history}
    
    except Exception as e:
        logger.error(f"Error in get_conversation_history: {e}")
        raise HTTPException(status_code=500, detail=str(e))
