"""Document retrieval for RAG"""

from typing import List, Dict, Optional
from .vectordb import VectorDB

class DocumentRetriever:
    """Retrieve relevant documents for queries"""
    
    def __init__(self, vectordb: VectorDB):
        self.vectordb = vectordb
    
    def retrieve(
        self,
        query: str,
        n_results: int = 3,
        filter_type: Optional[str] = None
    ) -> List[Dict]:
        """
        Retrieve relevant documents
        
        Args:
            query: User question
            n_results: Number of documents to return
            filter_type: Filter by document type (e.g., "regulation", "trivia")
        
        Returns:
            List of dicts with content, metadata, and score
        """
        # Build filter
        filter_metadata = None
        if filter_type:
            filter_metadata = {"type": filter_type}
        
        # Search
        results = self.vectordb.search(
            query=query,
            n_results=n_results,
            filter_metadata=filter_metadata
        )
        
        # Format results
        documents = []
        for i, (content, metadata, distance) in enumerate(zip(
            results["documents"],
            results["metadatas"],
            results["distances"]
        )):
            documents.append({
                "content": content,
                "metadata": metadata,
                "score": 1 - distance,  # Convert distance to similarity
                "rank": i + 1
            })
        
        return documents
    
    def format_context(self, documents: List[Dict]) -> str:
        """Format retrieved documents for LLM context"""
        if not documents:
            return ""
        
        context = "Here is relevant information from the knowledge base:\n\n"
        
        for doc in documents:
            source = doc["metadata"].get("source", "Unknown")
            doc_type = doc["metadata"].get("type", "document")
            
            context += f"[Source: {source}]\n"
            context += f"{doc['content']}\n\n"
        
        context += "Please use this information to answer the question accurately and cite your sources.\n"
        
        return context