import database
import sqlite3

def verify_delete():
    print("--- 1. Creating a Test Booking ---")
    # Setup test data (assuming user_id 1 and hotel_id 1 exist from previous steps)
    # If not, we handle gracefully.
    conn = database.get_db_connection()
    user = conn.execute('SELECT * FROM users LIMIT 1').fetchone()
    if not user:
        print("No users found. Cannot run test.")
        return

    # Create dummy booking
    # bookings table: id, customer_id, room_id, ...
    # We need a customer and room.
    customer = conn.execute('SELECT * FROM customers LIMIT 1').fetchone()
    room = conn.execute('SELECT * FROM rooms LIMIT 1').fetchone()
    
    if not customer or not room:
         print("Need at least 1 customer and 1 room to test booking delete.")
         return

    database.create_booking(customer['id'], room['id'], '2025-01-01', '2025-01-02', 100.0)
    
    # Get the ID of the new booking
    booking = conn.execute('SELECT * FROM bookings ORDER BY id DESC LIMIT 1').fetchone()
    booking_id = booking['id']
    print(f"Created Booking ID: {booking_id}")
    
    print("\n--- 2. Verifying it exists in DB ---")
    b = database.get_booking_by_id(booking_id)
    if b:
        print(f"Booking {booking_id} found in DB.")
    else:
        print("Error: Booking not found!")
        
    print("\n--- 3. Executing Delete ---")
    database.delete_booking(booking_id)
    print("Delete command executed.")
    
    print("\n--- 4. Verifying it is GONE from DB ---")
    b_after = conn.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    if b_after:
        print(f"Error: Booking {booking_id} STILL exists!")
    else:
        print(f"Success: Booking {booking_id} was deleted from the database.")
    
    conn.close()

if __name__ == "__main__":
    verify_delete()
