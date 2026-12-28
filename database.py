import sqlite3
import os

DB_NAME = "hotel.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Create Users Table (Owner/Staff)
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')

    # Create Hotels Table (1 User -> 1 Hotel)
    c.execute('''
        CREATE TABLE IF NOT EXISTS hotels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            image_url TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Create Rooms Table (Linked to Hotel)
    c.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hotel_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            image_url TEXT,
            description TEXT,
            FOREIGN KEY (hotel_id) REFERENCES hotels (id)
        )
    ''')
    
    # Create Customers Table (Linked to Hotel)
    c.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hotel_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT,
            id_proof_number TEXT,
            FOREIGN KEY (hotel_id) REFERENCES hotels (id)
        )
    ''')

    # Create Bookings Table (Linked to Room/Customer)
    c.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL,
            check_in_date TEXT NOT NULL,
            check_out_date TEXT NOT NULL,
            status TEXT DEFAULT 'Confirmed',
            total_amount REAL,
            FOREIGN KEY (customer_id) REFERENCES customers (id),
            FOREIGN KEY (room_id) REFERENCES rooms (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

# --- User Functions ---
def create_user(name, email, password_hash):
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)',
                     (name, email, password_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_by_email(email):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    return user

# --- Hotel Functions ---
def create_hotel(user_id, name, location, image_url=None):
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO hotels (user_id, name, location, image_url) VALUES (?, ?, ?, ?)',
                     (user_id, name, location, image_url))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_hotel_by_user_id(user_id):
    conn = get_db_connection()
    hotel = conn.execute('SELECT * FROM hotels WHERE user_id = ?', (user_id,)).fetchone()
    conn.close()
    return hotel

def get_hotel_stats(hotel_id):
    conn = get_db_connection()
    # Helper to get quick stats
    room_count = conn.execute('SELECT COUNT(*) FROM rooms WHERE hotel_id = ?', (hotel_id,)).fetchone()[0]
    customer_count = conn.execute('SELECT COUNT(*) FROM customers WHERE hotel_id = ?', (hotel_id,)).fetchone()[0]
    conn.close()
    return room_count, customer_count

# --- Room Functions (Scoped by Hotel) ---
def create_room(hotel_id, name, price, image_url, description):
    conn = get_db_connection()
    conn.execute('INSERT INTO rooms (hotel_id, name, price, image_url, description) VALUES (?, ?, ?, ?, ?)',
                 (hotel_id, name, price, image_url, description))
    conn.commit()
    conn.close()

def get_rooms(hotel_id):
    conn = get_db_connection()
    rooms = conn.execute('SELECT * FROM rooms WHERE hotel_id = ?', (hotel_id,)).fetchall()
    conn.close()
    return rooms

def get_room_by_id(room_id):
    conn = get_db_connection()
    room = conn.execute('SELECT * FROM rooms WHERE id = ?', (room_id,)).fetchone()
    conn.close()
    return room

# --- Customer Functions (Scoped by Hotel) ---
def create_customer(hotel_id, name, phone, email, address, id_proof):
    conn = get_db_connection()
    cursor = conn.execute(
        'INSERT INTO customers (hotel_id, name, phone, email, address, id_proof_number) VALUES (?, ?, ?, ?, ?, ?)',
        (hotel_id, name, phone, email, address, id_proof)
    )
    customer_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return customer_id

def get_customers(hotel_id):
    conn = get_db_connection()
    customers = conn.execute('SELECT * FROM customers WHERE hotel_id = ? ORDER BY id DESC', (hotel_id,)).fetchall()
    conn.close()
    return customers

# --- Booking Functions (Scoped by Hotel implied via Room) ---
def create_booking(customer_id, room_id, check_in, check_out, total_amount):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO bookings (customer_id, room_id, check_in_date, check_out_date, total_amount) VALUES (?, ?, ?, ?, ?)',
        (customer_id, room_id, check_in, check_out, total_amount)
    )
    conn.commit()
    conn.close()

def get_all_bookings(hotel_id):
    conn = get_db_connection()
    # Join Rooms to filter by hotel_id
    bookings = conn.execute('''
        SELECT b.*, c.name as customer_name, r.name as room_name 
        FROM bookings b
        JOIN customers c ON b.customer_id = c.id
        JOIN rooms r ON b.room_id = r.id
        WHERE r.hotel_id = ?
        ORDER BY b.id DESC
    ''', (hotel_id,)).fetchall()
    conn.close()
    return bookings

def get_booking_by_id(booking_id):
    conn = get_db_connection()
    booking = conn.execute('''
        SELECT b.*, c.name as customer_name, c.phone, c.address, r.name as room_name, r.price
        FROM bookings b
        JOIN customers c ON b.customer_id = c.id
        JOIN rooms r ON b.room_id = r.id
        WHERE b.id = ?
    ''', (booking_id,)).fetchone()
    conn.close()
    return booking

def get_active_booking_room_ids(current_date, hotel_id):
    conn = get_db_connection()
    # Find rooms where the stay overlaps with current_date AND belongs to hotel
    # AND status is Confirmed (ignore Checked Out)
    rows = conn.execute('''
        SELECT b.room_id 
        FROM bookings b
        JOIN rooms r ON b.room_id = r.id
        WHERE b.check_in_date <= ? AND b.check_out_date > ? AND r.hotel_id = ? AND b.status = 'Confirmed'
    ''', (current_date, current_date, hotel_id)).fetchall()
    conn.close()
    return [row['room_id'] for row in rows]

def delete_booking(booking_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM bookings WHERE id = ?', (booking_id,))
    conn.commit()
    conn.close()

def delete_customer(customer_id):
    conn = get_db_connection()
    # CASCADE DELETE: Remove bookings first
    conn.execute('DELETE FROM bookings WHERE customer_id = ?', (customer_id,))
    conn.execute('DELETE FROM customers WHERE id = ?', (customer_id,))
    conn.commit()
    conn.close()

def check_out_booking(booking_id):
    conn = get_db_connection()
    conn.execute("UPDATE bookings SET status = 'Checked Out' WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
