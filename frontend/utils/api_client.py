import requests
import os
from typing import Optional, Dict, Any

class F1APIClient:
    """Client for F1 Chat Assistant backend API"""
    
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or os.getenv("BACKEND_URL", "http://localhost:8000")
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = requests.get(f"{self.base_url}/")
        response.raise_for_status()
        return response.json()
    
    def get_status(self) -> Dict[str, Any]:
        """Get detailed system status"""
        response = requests.get(f"{self.base_url}/api/status")
        response.raise_for_status()
        return response.json()
    
    def send_message(
        self,
        message: str,
        conversation_id: Optional[str] = None,
        mode: str = "chat"
    ) -> Dict[str, Any]:
        """Send a chat message"""
        payload = {
            "message": message,
            "conversation_id": conversation_id,
            "mode": mode
        }
        response = requests.post(
            f"{self.base_url}/api/chat/message",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    def clear_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """Clear conversation history"""
        response = requests.delete(
            f"{self.base_url}/api/chat/conversation/{conversation_id}"
        )
        response.raise_for_status()
        return response.json()