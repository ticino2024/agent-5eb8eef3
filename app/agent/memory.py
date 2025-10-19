"""Conversation memory management for the agent."""

from typing import Dict, Optional

from langchain.memory import ConversationBufferWindowMemory
from langchain_community.chat_message_histories import ChatMessageHistory


class ConversationMemoryManager:
    """Manage conversation memories for different sessions."""

    def __init__(self, window_size: int = 10):
        """
        Initialize memory manager.
        
        Args:
            window_size: Number of conversation turns to remember
        """
        self.window_size = window_size
        self.memories: Dict[str, ConversationBufferWindowMemory] = {}

    def get_memory(self, session_id: str) -> ConversationBufferWindowMemory:
        """
        Get or create memory for a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Memory instance for the session
        """
        if session_id not in self.memories:
            self.memories[session_id] = ConversationBufferWindowMemory(
                k=self.window_size,
                memory_key="chat_history",
                return_messages=True,
                chat_memory=ChatMessageHistory(),
            )
        
        return self.memories[session_id]

    def clear_memory(self, session_id: str) -> None:
        """
        Clear memory for a session.
        
        Args:
            session_id: Session identifier
        """
        if session_id in self.memories:
            self.memories[session_id].clear()

    def delete_session(self, session_id: str) -> None:
        """
        Delete a session completely.
        
        Args:
            session_id: Session identifier
        """
        if session_id in self.memories:
            del self.memories[session_id]

    def get_conversation_history(self, session_id: str) -> str:
        """
        Get formatted conversation history for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Formatted conversation history
        """
        if session_id not in self.memories:
            return "No conversation history."
        
        memory = self.memories[session_id]
        messages = memory.chat_memory.messages
        
        if not messages:
            return "No conversation history."
        
        history = []
        for msg in messages:
            role = "User" if msg.type == "human" else "Assistant"
            history.append(f"{role}: {msg.content}")
        
        return "\n".join(history)


# Global memory manager
memory_manager = ConversationMemoryManager()


def get_memory_manager() -> ConversationMemoryManager:
    """Get the global memory manager instance."""
    return memory_manager
