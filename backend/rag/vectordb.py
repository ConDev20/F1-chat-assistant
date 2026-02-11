"""ChromaDB vector database setup"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import os

class VectorDB:
    """ChromaDB wrapper for document storage and retrieval"""
    
    def __init__(self, persist_directory: str = "/app/chroma_data"):
        self.persist_directory = persist_directory
        
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="f1_knowledge",
            metadata={"description": "F1 regulations and knowledge base"}
        )
        
        print(f"✅ ChromaDB initialized at {persist_directory}")
        print(f"📊 Collection has {self.collection.count()} documents")
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ):
        """Add documents to collection"""
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"✅ Added {len(documents)} documents to ChromaDB")
    
    def search(
        self,
        query: str,
        n_results: int = 3,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Search for relevant documents
        
        Returns dict with:
        - documents: List of text chunks
        - metadatas: List of metadata dicts
        - distances: List of similarity scores
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=filter_metadata
        )
        
        return {
            "documents": results["documents"][0] if results["documents"] else [],
            "metadatas": results["metadatas"][0] if results["metadatas"] else [],
            "distances": results["distances"][0] if results["distances"] else []
        }
    
    def clear(self):
        """Clear all documents (use with caution!)"""
        self.client.delete_collection("f1_knowledge")
        self.collection = self.client.create_collection("f1_knowledge")
        print("⚠️ ChromaDB collection cleared")
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        return {
            "total_documents": self.collection.count(),
            "persist_directory": self.persist_directory
        }