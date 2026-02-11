from fastapi import APIRouter, HTTPException
from typing import Dict, List
import uuid
from datetime import datetime

from core.models import ChatRequest, ChatResponse, ChatMessage
from core.llm_manager import llm_manager
from core.prompts import F1_CHAT_SYSTEM_PROMPT

# Import RAG components
try:
    from rag.vectordb import VectorDB
    from rag.retriever import DocumentRetriever
    from config import get_settings
    
    settings = get_settings()
    vectordb = VectorDB(persist_directory=settings.chroma_path)
    retriever = DocumentRetriever(vectordb)
    RAG_ENABLED = vectordb.get_stats()["total_documents"] > 0
    print(f"🔍 RAG Status: {'Enabled' if RAG_ENABLED else 'Disabled (no documents)'}")
except Exception as e:
    print(f"⚠️ RAG not available: {e}")
    RAG_ENABLED = False
    retriever = None

router = APIRouter(prefix="/api/chat", tags=["chat"])

# In-memory conversation storage (will add DB in Phase 3)
conversations: Dict[str, List[ChatMessage]] = {}

@router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """
    Send a chat message and get AI response
    """
    try:
        # Get or create conversation
        conv_id = request.conversation_id or str(uuid.uuid4())
        
        if conv_id not in conversations:
            conversations[conv_id] = []
        
        # Add user message to conversation
        user_message = ChatMessage(
            role="user",
            content=request.message,
            timestamp=datetime.now()
        )
        conversations[conv_id].append(user_message)
        
        # RAG: Retrieve relevant documents if available
        sources = []
        enhanced_prompt = F1_CHAT_SYSTEM_PROMPT
        
        if RAG_ENABLED and retriever:
            # Check if query might benefit from RAG
            rag_keywords = ["regulation", "rule", "2026", "technical", "article", "section", "fia"]
            should_use_rag = any(keyword in request.message.lower() for keyword in rag_keywords)
            
            if should_use_rag:
                # Retrieve relevant documents
                relevant_docs = retriever.retrieve(
                    query=request.message,
                    n_results=3
                )
                
                if relevant_docs:
                    # Format context for LLM
                    context = retriever.format_context(relevant_docs)
                    enhanced_prompt = F1_CHAT_SYSTEM_PROMPT + "\n\n" + context
                    
                    # Track sources
                    sources = [doc["metadata"].get("source", "Unknown") for doc in relevant_docs]
        
        # Get LLM response
        llm_result = llm_manager.chat(
            messages=conversations[conv_id],
            system_prompt=enhanced_prompt
        )
        
        # Add assistant response to conversation
        assistant_message = ChatMessage(
            role="assistant",
            content=llm_result["response"],
            timestamp=datetime.now()
        )
        conversations[conv_id].append(assistant_message)
        
        # Keep only last 10 messages to manage memory
        if len(conversations[conv_id]) > 10:
            conversations[conv_id] = conversations[conv_id][-10:]
        
        return ChatResponse(
            response=llm_result["response"],
            conversation_id=conv_id,
            model_used=llm_result["model_used"],
            tokens_used=llm_result.get("tokens_used"),
            sources=sources if sources else None
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/conversation/{conversation_id}")
async def clear_conversation(conversation_id: str):
    """Clear a conversation history"""
    if conversation_id in conversations:
        del conversations[conversation_id]
        return {"status": "success", "message": "Conversation cleared"}
    return {"status": "not_found", "message": "Conversation not found"}

@router.get("/conversations")
async def list_conversations():
    """List all active conversations"""
    return {
        "count": len(conversations),
        "conversations": [
            {
                "id": conv_id,
                "message_count": len(messages),
                "last_updated": messages[-1].timestamp if messages else None
            }
            for conv_id, messages in conversations.items()
        ]
    }

@router.get("/rag/status")
async def rag_status():
    """Get RAG system status"""
    if RAG_ENABLED and vectordb:
        stats = vectordb.get_stats()
        return {
            "enabled": True,
            "documents": stats["total_documents"],
            "persist_directory": stats["persist_directory"]
        }
    return {"enabled": False, "reason": "No documents ingested"}