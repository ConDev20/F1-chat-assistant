from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_settings
from core.models import HealthResponse
from core.llm_manager import llm_manager
from api import chat

settings = get_settings()

app = FastAPI(
    title="F1 Chat Assistant API",
    description="Backend API for F1 racing chat assistant",
    version="1.0.0"
)

# CORS middleware for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify Streamlit URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)

@app.get("/", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        environment=settings.environment,
        llm_available=llm_manager.is_available(),
        database_connected=False  # Will implement in Phase 3
    )

@app.get("/api/status")
async def get_status():
    """Get detailed system status"""
    # Check RAG status
    try:
        from rag.vectordb import VectorDB
        vectordb = VectorDB(persist_directory=settings.chroma_path)
        rag_stats = vectordb.get_stats()
        rag_available = rag_stats["total_documents"] > 0
        rag_docs = rag_stats["total_documents"]
    except:
        rag_available = False
        rag_docs = 0
    
    return {
        "api_version": "1.0.0",
        "environment": settings.environment,
        "llm": {
            "groq_available": llm_manager.groq_client is not None,
            "gemini_available": llm_manager.gemini_model is not None,
            "default": settings.default_llm
        },
        "features": {
            "chat": True,
            "rag": rag_available,
            "rag_documents": rag_docs,
            "trivia": False,  # Phase 3
            "stats": False  # Phase 3
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)