#!/usr/bin/env python3
"""
Initialize the database with tables and extensions
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import init_db, engine
from sqlalchemy import text

def main():
    print("Initializing database...")
    
    try:
        # Initialize tables
        init_db()
        
        # Verify pgvector extension
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM pg_extension WHERE extname = 'vector'"))
            if result.fetchone():
                print("✓ pgvector extension is enabled")
            else:
                print("⚠ Warning: pgvector extension may not be installed")
        
        print("✓ Database initialized successfully!")
        
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

