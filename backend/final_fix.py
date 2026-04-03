import sqlite3
import os

# Absolute path to the database
db_path = r'c:\Users\chunk\Desktop\Viv\Proj\backend\healthsync.db'
log_path = r'c:\Users\chunk\Desktop\Viv\Proj\migration_final_check.txt'

def migrate():
    if not os.path.exists(db_path):
        with open(log_path, 'w') as f:
            f.write(f"ERROR: DB not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    results = []
    try:
        # Columns to add
        cols = [('reason', 'VARCHAR(255)'), ('diagnosis', 'TEXT'), ('treatment_plan', 'TEXT')]
        for name, type_ in cols:
            try:
                cursor.execute(f"ALTER TABLE consultations ADD COLUMN {name} {type_} DEFAULT ''")
                results.append(f"Added {name}")
            except Exception as e:
                results.append(f"Failed to add {name}: {e}")
        
        conn.commit()
        
        # Verify
        cursor.execute("PRAGMA table_info(consultations)")
        final_cols = [row[1] for row in cursor.fetchall()]
        results.append(f"Final columns: {final_cols}")
        
    except Exception as e:
        results.append(f"FATAL ERROR: {e}")
    finally:
        conn.close()
        
    with open(log_path, 'w') as f:
        f.write("\n".join(results))

if __name__ == "__main__":
    migrate()
