#!/usr/bin/env python3
"""Script to ingest regulations into ChromaDB"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from rag.ingest import ingest_regulations

if __name__ == "__main__":
    ingest_regulations()