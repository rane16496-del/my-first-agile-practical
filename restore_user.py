import sqlite3
from werkzeug.security import generate_password_hash

def restore_user():
    db_path = 'hotel.db'
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    email = 'admin@easystay.com'
    password = 'password123'
    name = 'Dhananjay Rane'
    password_hash = generate_password_hash(password)

    # Check if user exists (just in case)
    user = c.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    
    if user:
        print(f"User {email} already exists. Updating password...")
        c.execute("UPDATE users SET password_hash = ? WHERE email = ?", (password_hash, email))
        user_id = user[0]
    else:
        print(f"Creating new user {email}...")
        c.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)", (name, email, password_hash))
        user_id = c.lastrowid
        print(f"Created user with ID: {user_id}")

    # Link functionality: Update ANY hotel that was previously 'orphaned' (or specifically ID 1) to this user
    # Since we saw Hotel ID 1 had User ID 1, and User ID 1 is gone, let's update Hotel 1.
    c.execute("UPDATE hotels SET user_id = ? WHERE id = 1", (user_id,))
    
    # Also update 'rooms', 'customers' if they use user_id directly?
    # No, rooms link to hotel_id (which is 1). Customers link to hotel_id (which is 1).
    # So fixing the Hotel->User link is sufficient.
    
    conn.commit()
    print("Database updated successfully.")
    conn.close()

if __name__ == "__main__":
    restore_user()
