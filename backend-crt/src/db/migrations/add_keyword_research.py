"""
Database migration script to add keyword_research column to posts table
Run this script to update existing database schema
"""

import sys
import os

# Add parent directory to path to import models
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from sqlalchemy import text
from db.models import engine

def migrate():
    """Add keyword_research column to posts table if it doesn't exist"""

    print("Starting migration: add_keyword_research")

    with engine.connect() as conn:
        # Check if column already exists
        result = conn.execute(text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name='post' AND column_name='keyword_research';
        """))

        if result.fetchone():
            print("Column 'keyword_research' already exists. Skipping migration.")
            return

        # Add the column
        print("Adding 'keyword_research' column to 'post' table...")
        conn.execute(text("""
            ALTER TABLE post
            ADD COLUMN keyword_research JSON DEFAULT NULL;
        """))
        conn.commit()

        print("Migration completed successfully!")

if __name__ == "__main__":
    try:
        migrate()
    except Exception as e:
        print(f"Migration failed: {e}")
        sys.exit(1)
