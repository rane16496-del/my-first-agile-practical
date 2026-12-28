import database
import sqlite3
from datetime import datetime

def check_room_101():
    print("--- Debugging Room 101 ---")
    conn = database.get_db_connection()
    
    # 1. Get Room ID for '101'
    room = conn.execute("SELECT * FROM rooms WHERE name = '101'").fetchone()
    if not room:
        print("Room 101 not found!")
        return
    
    room_id = room['id']
    print(f"Room 101 has ID: {room_id}")
    
    # 2. Find ALL bookings for this room
    print("\n--- All Bookings for Room 101 ---")
    bookings = conn.execute("SELECT * FROM bookings WHERE room_id = ?", (room_id,)).fetchall()
    
    today = datetime.now().strftime('%Y-%m-%d')
    print(f"Today's Date: {today}")
    
    for b in bookings:
        status = "ACTIVE" if (b['check_in_date'] <= today and b['check_out_date'] > today and b['status'] == 'Confirmed') else "Expired/Inactive"
        print(f"ID: {b['id']} | Dates: {b['check_in_date']} to {b['check_out_date']} | Status: {b['status']} | -> {status}")

    conn.close()

if __name__ == "__main__":
    check_room_101()
