import sqlite3
import os

db_path = r'c:\Users\chunk\Desktop\Viv\Proj\backend\healthsync.db'

def migrate():
    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check current columns
        cursor.execute("PRAGMA table_info(consultations)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"Current columns in 'consultations': {columns}")
        
        if 'reason' not in columns:
            print("Adding 'reason' column...")
            cursor.execute("ALTER TABLE consultations ADD COLUMN reason VARCHAR(255) DEFAULT ''")
            conn.commit()
            print("Successfully added 'reason' column.")
        else:
            print("'reason' already exists.")

        # Ensure other new status is supported
        # (Already handled by schema update in models, but good to check)
            
    except Exception as e:
        print(f"Error during migration: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
