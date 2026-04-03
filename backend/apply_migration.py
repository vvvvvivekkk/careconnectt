import sys
import os

# Add the current directory to sys.path to import local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import engine
from sqlalchemy import text

def migrate():
    print("Starting database migration...")
    try:
        with engine.connect() as conn:
            # Check current columns
            result = conn.execute(text("PRAGMA table_info(consultations)"))
            columns = [row[1] for row in result.fetchall()]
            print(f"Current columns: {columns}")
            
            if 'reason' not in columns:
                print("Adding 'reason' column...")
                conn.execute(text("ALTER TABLE consultations ADD COLUMN reason VARCHAR(255) DEFAULT ''"))
                conn.commit()
                print("Migration successful: added 'reason' column.")
            else:
                print("'reason' column already exists.")
                
            # Verify update
            result = conn.execute(text("PRAGMA table_info(consultations)"))
            columns = [row[1] for row in result.fetchall()]
            print(f"Verified columns: {columns}")
            
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate()
