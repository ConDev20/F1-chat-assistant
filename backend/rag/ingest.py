"""Ingest documents into ChromaDB"""

import sys
import os
sys.path.append('/app')

from rag.vectordb import VectorDB
from utils.pdf_processor import PDFProcessor
from config import get_settings
import uuid

settings = get_settings()

def categorize_regulation(filename: str) -> dict:
    """Determine category from filename"""
    filename_lower = filename.lower()
    
    # Default metadata
    metadata = {
        "type": "regulation",
        "year": 2026,
        "category": "general"
    }
    
    # Categorize based on filename
    if "technical" in filename_lower:
        metadata["category"] = "technical"
        metadata["description"] = "Technical regulations for car design and specifications"
    elif "sporting" in filename_lower:
        metadata["category"] = "sporting"
        metadata["description"] = "Sporting regulations for race procedures and conduct"
    elif "financial" in filename_lower:
        if "power unit" in filename_lower or "pu" in filename_lower:
            metadata["category"] = "financial_pu"
            metadata["description"] = "Financial regulations for power unit manufacturers"
        else:
            metadata["category"] = "financial_teams"
            metadata["description"] = "Financial regulations for F1 teams (cost cap)"
    elif "operational" in filename_lower:
        metadata["category"] = "operational"
        metadata["description"] = "Operational regulations for team operations"
    elif "general" in filename_lower or "regulatory" in filename_lower:
        metadata["category"] = "general_provisions"
        metadata["description"] = "General regulatory provisions"
    
    return metadata

def ingest_regulations():
    """Ingest FIA regulation PDFs into ChromaDB"""
    
    print("🚀 Starting regulation ingestion...")
    print("=" * 60)
    
    # Initialize
    vectordb = VectorDB(persist_directory=settings.chroma_path)
    pdf_processor = PDFProcessor(chunk_size=1000, chunk_overlap=200)
    
    regulations_dir = "/app/data/regulations"
    
    if not os.path.exists(regulations_dir):
        print(f"❌ Regulations directory not found: {regulations_dir}")
        return
    
    # Find all PDFs
    pdf_files = [f for f in os.listdir(regulations_dir) if f.endswith('.pdf')]
    
    if not pdf_files:
        print(f"⚠️ No PDF files found in {regulations_dir}")
        print("📝 Please add FIA regulation PDFs to continue")
        return
    
    print(f"📄 Found {len(pdf_files)} PDF files:")
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"   {i}. {pdf_file}")
    
    print("\n" + "=" * 60)
    
    total_chunks = 0
    successful_files = 0
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(regulations_dir, pdf_file)
        print(f"\n📖 Processing: {pdf_file}")
        
        # Determine category from filename
        metadata = categorize_regulation(pdf_file)
        
        print(f"   Category: {metadata['category']}")
        print(f"   Description: {metadata['description']}")
        
        try:
            # Process PDF
            documents = pdf_processor.process_pdf(pdf_path, metadata)
            
            # Prepare for ChromaDB
            contents = [doc["content"] for doc in documents]
            metadatas = [doc["metadata"] for doc in documents]
            ids = [str(uuid.uuid4()) for _ in documents]
            
            # Add to database
            vectordb.add_documents(
                documents=contents,
                metadatas=metadatas,
                ids=ids
            )
            
            total_chunks += len(documents)
            successful_files += 1
            print(f"   ✅ Added {len(documents)} chunks")
            
        except Exception as e:
            print(f"   ❌ Error processing {pdf_file}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"🎉 Ingestion complete!")
    print(f"   Successful files: {successful_files}/{len(pdf_files)}")
    print(f"   Total chunks: {total_chunks}")
    print(f"\n📊 Database stats: {vectordb.get_stats()}")

if __name__ == "__main__":
    ingest_regulations()