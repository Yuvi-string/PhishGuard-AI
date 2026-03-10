import sqlite3
import os

def reset_users():
    db_path = 'phishing_detection.db'
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    users_to_delete = ['pujansukhadia', 'DebugUser']
    emails_to_delete = ['pujansukhadia304@gmail.com', 'debug@test.com']
    
    deleted_count = 0
    
    # Delete by username
    for u in users_to_delete:
        cursor.execute("DELETE FROM users WHERE username = ?", (u,))
        deleted_count += cursor.rowcount
        
    # Delete by email
    for e in emails_to_delete:
        cursor.execute("DELETE FROM users WHERE email = ?", (e,))
        deleted_count += cursor.rowcount
        
    conn.commit()
    print(f"Deleted {deleted_count} rows/users from database.")
    
    # Verify deletion
    cursor.execute("SELECT username, email FROM users")
    remaining = cursor.fetchall()
    print("Remaining users:", remaining)
    
    conn.close()

if __name__ == "__main__":
    reset_users()
