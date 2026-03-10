import sqlite3
import os
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def check_db():
    print("Checking database...")
    if not os.path.exists('phishing_detection.db'):
        print("Database file NOT found!")
        return
    
    conn = sqlite3.connect('phishing_detection.db')
    cursor = conn.cursor()
    
    # Check tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"Tables found: {[t[0] for t in tables]}")
    
    # Check users
    try:
        cursor.execute("SELECT id, username, email, role, hashed_password FROM users")
        users = cursor.fetchall()
        print(f"Total users: {len(users)}")
        for u in users:
            print(f"User: {u[1]}, Email: {u[2]}, Role: {u[3]}")
    except Exception as e:
        print(f"Error querying users: {e}")
        
    conn.close()

def create_test_user():
    print("\nAttempting to create test user...")
    conn = sqlite3.connect('phishing_detection.db')
    cursor = conn.cursor()
    
    hashed = pwd_context.hash("test123456")
    try:
        cursor.execute(
            "INSERT INTO users (username, email, hashed_password, role) VALUES (?, ?, ?, ?)",
            ("DebugUser", "debug@test.com", hashed, "user")
        )
        conn.commit()
        print("Successfully created DebugUser")
    except sqlite3.IntegrityError as e:
        print(f"Integrity Error (User likely exists): {e}")
    except Exception as e:
        print(f"Insert Error: {e}")
        
    conn.close()

if __name__ == "__main__":
    check_db()
    create_test_user()
    check_db()
