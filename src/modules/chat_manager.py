from typing import List, Dict, Optional
from datetime import datetime
import json
import os

class ChatManager:
    """Manages chat conversations and history."""
    
    def __init__(self, gemini_client):
        self.gemini_client = gemini_client
        self.chat_history = []
        self.max_history = 50
    
    def generate_response(self, user_message: str, context: str = "", chat_history: List[Dict] = None) -> str:
        """Generate AI response based on user message and context."""
        try:
            history = chat_history if chat_history is not None else self.chat_history
            
            response = self.gemini_client.chat_response(
                message=user_message,
                context=context,
                chat_history=history
            )
            
            self.add_to_history("user", user_message)
            self.add_to_history("assistant", response)
            
            return response
            
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    def add_to_history(self, role: str, content: str):
        """Add message to chat history."""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        self.chat_history.append(message)
        
        if len(self.chat_history) > self.max_history:
            self.chat_history = self.chat_history[-self.max_history:]
    
    def get_chat_history(self) -> List[Dict]:
        """Get current chat history."""
        return self.chat_history
    
    def clear_history(self):
        """Clear chat history."""
        self.chat_history = []
    
    def get_conversation_stats(self) -> Dict:
        """Get conversation statistics."""
        user_messages = len([msg for msg in self.chat_history if msg["role"] == "user"])
        assistant_messages = len([msg for msg in self.chat_history if msg["role"] == "assistant"])
        
        total_chars = sum(len(msg["content"]) for msg in self.chat_history)
        
        return {
            "total_messages": len(self.chat_history),
            "user_messages": user_messages,
            "assistant_messages": assistant_messages,
            "total_characters": total_chars,
            "average_message_length": total_chars / len(self.chat_history) if self.chat_history else 0
        }
