"""PDF processing utilities for regulations"""

from pypdf import PdfReader
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os

class PDFProcessor:
    """Process PDF documents into chunks for RAG"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def extract_text(self, pdf_path: str) -> str:
        """Extract all text from PDF"""
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    def process_pdf(self, pdf_path: str, metadata: Dict = None) -> List[Dict]:
        """
        Process PDF into chunks with metadata
        
        Returns list of dicts: {content: str, metadata: dict}
        """
        # Extract text
        full_text = self.extract_text(pdf_path)
        
        # Split into chunks
        chunks = self.text_splitter.split_text(full_text)
        
        # Add metadata
        filename = os.path.basename(pdf_path)
        base_metadata = metadata or {}
        base_metadata["source"] = filename
        
        documents = []
        for i, chunk in enumerate(chunks):
            doc_metadata = base_metadata.copy()
            doc_metadata["chunk_id"] = i
            doc_metadata["total_chunks"] = len(chunks)
            
            documents.append({
                "content": chunk,
                "metadata": doc_metadata
            })
        
        return documents