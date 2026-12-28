import database
import sqlite3

def fix_orphans():
    print("--- Cleaning up Ghost Bookings ---")
    conn = database.get_db_connection()
    
    # Check for orphans
    orphans = conn.execute('''
        SELECT * FROM bookings 
        WHERE customer_id NOT IN (SELECT id FROM customers)
    ''').fetchall()
    
    if not orphans:
        print("No ghost bookings found.")
    else:
        print(f"Found {len(orphans)} ghost bookings. Deleting them now...")
        for o in orphans:
             print(f"Deleting Booking ID {o['id']} (Linked to missing Customer ID {o['customer_id']})")
             
        # Delete them
        conn.execute('''
            DELETE FROM bookings 
            WHERE customer_id NOT IN (SELECT id FROM customers)
        ''')
        conn.commit()
        print("Cleanup complete!")
        
    conn.close()

if __name__ == "__main__":
    fix_orphans()
