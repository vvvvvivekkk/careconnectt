import sqlite3
import os
import sys

# Absolute path to the database
# Based on the user's environment: C:\Users\chunk\Desktop\Viv\Proj\backend\healthsync.db
BASE_DIR = r"C:\Users\chunk\Desktop\Viv\Proj\backend"
DB_PATH = os.path.join(BASE_DIR, "healthsync.db")

def run_migration():
    print(f"Checking database at: {DB_PATH}")
    if not os.path.exists(DB_PATH):
        print("ERROR: Database file not found!")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get current columns
        cursor.execute("PRAGMA table_info(consultations)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"Current columns in 'consultations': {columns}")
        
        # Columns to add if they don't exist
        to_add = [
            ("reason", "VARCHAR(255) DEFAULT ''"),
            ("diagnosis", "TEXT DEFAULT ''"),
            ("treatment_plan", "TEXT DEFAULT ''")
        ]
        
        for col_name, col_def in to_add:
            if col_name not in columns:
                print(f"Adding column: {col_name}...")
                cursor.execute(f"ALTER TABLE consultations ADD COLUMN {col_name} {col_def}")
                conn.commit()
                print(f"Successfully added {col_name}")
            else:
                print(f"Column {col_name} already exists.")
                
        # Verify final state
        cursor.execute("PRAGMA table_info(consultations)")
        final_columns = [row[1] for row in cursor.fetchall()]
        print(f"Final columns: {final_columns}")
        
        conn.close()
        print("Migration process completed.")
        
    except Exception as e:
        print(f"FATAL ERROR during migration: {e}")

if __name__ == "__main__":
    run_migration()
