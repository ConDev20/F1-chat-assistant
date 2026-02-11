import os
from typing import List, Optional, Dict, Any
from groq import Groq
import google.generativeai as genai
from .models import ChatMessage
from .prompts import F1_CHAT_SYSTEM_PROMPT
from config import get_settings

settings = get_settings()

class LLMManager:
    """Manages LLM API calls with fallback support"""
    
    def __init__(self):
        self.groq_client = None
        self.gemini_model = None
        
        # Initialize Groq if API key available
        if settings.groq_api_key:
            try:
                self.groq_client = Groq(api_key=settings.groq_api_key)
                print("✅ Groq client initialized")
            except Exception as e:
                print(f"⚠️ Groq initialization failed: {e}")
        
        # Initialize Gemini if API key available
        if settings.gemini_api_key:
            try:
                genai.configure(api_key=settings.gemini_api_key)
                self.gemini_model = genai.GenerativeModel(settings.gemini_model)
                print("✅ Gemini client initialized")
            except Exception as e:
                print(f"⚠️ Gemini initialization failed: {e}")
    
    def chat(
        self,
        messages: List[ChatMessage],
        system_prompt: str = F1_CHAT_SYSTEM_PROMPT,
        use_llm: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send chat request to LLM with fallback
        
        Args:
            messages: List of ChatMessage objects
            system_prompt: System prompt to use
            use_llm: Force specific LLM ("groq" or "gemini"), None for auto
        
        Returns:
            Dict with response, model_used, tokens_used
        """
        preferred_llm = use_llm or settings.default_llm
        
        # Try preferred LLM first
        if preferred_llm == "groq" and self.groq_client:
            result = self._call_groq(messages, system_prompt)
            if result:
                return result
        
        if preferred_llm == "gemini" and self.gemini_model:
            result = self._call_gemini(messages, system_prompt)
            if result:
                return result
        
        # Fallback to other LLM
        if preferred_llm == "groq" and self.gemini_model:
            print("⚠️ Groq failed, falling back to Gemini")
            result = self._call_gemini(messages, system_prompt)
            if result:
                return result
        
        if preferred_llm == "gemini" and self.groq_client:
            print("⚠️ Gemini failed, falling back to Groq")
            result = self._call_groq(messages, system_prompt)
            if result:
                return result
        
        raise Exception("No LLM available - check API keys")
    
    def _call_groq(
        self,
        messages: List[ChatMessage],
        system_prompt: str
    ) -> Optional[Dict[str, Any]]:
        """Call Groq API"""
        try:
            # Convert to Groq format
            groq_messages = [{"role": "system", "content": system_prompt}]
            groq_messages.extend([
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ])
            
            response = self.groq_client.chat.completions.create(
                model=settings.groq_model,
                messages=groq_messages,
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
            )
            
            return {
                "response": response.choices[0].message.content,
                "model_used": f"groq/{settings.groq_model}",
                "tokens_used": response.usage.total_tokens
            }
        
        except Exception as e:
            print(f"❌ Groq API error: {e}")
            return None
    
    def _call_gemini(
        self,
        messages: List[ChatMessage],
        system_prompt: str
    ) -> Optional[Dict[str, Any]]:
        """Call Gemini API"""
        try:
            # Combine system prompt with first user message
            conversation = f"{system_prompt}\n\n"
            for msg in messages:
                conversation += f"{msg.role.upper()}: {msg.content}\n\n"
            
            response = self.gemini_model.generate_content(
                conversation,
                generation_config={
                    "temperature": settings.temperature,
                    "max_output_tokens": settings.max_tokens,
                }
            )
            
            return {
                "response": response.text,
                "model_used": f"gemini/{settings.gemini_model}",
                "tokens_used": None  # Gemini doesn't return this easily
            }
        
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            return None
    
    def is_available(self) -> bool:
        """Check if any LLM is available"""
        return self.groq_client is not None or self.gemini_model is not None


# Singleton instance
llm_manager = LLMManager()