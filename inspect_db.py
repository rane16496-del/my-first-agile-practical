import sqlite3

def inspect():
    db_path = 'hotel.db'
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    tables = ['users', 'hotels', 'rooms', 'customers', 'bookings']
    
    for table in tables:
        print(f"\n{'='*20} Table: {table.upper()} {'='*20}")
        try:
            # Get column names
            cursor.execute(f"SELECT * FROM {table} LIMIT 1")
            names = [description[0] for description in cursor.description]
            print(f"COLUMNS: { ' | '.join(names) }")
            print("-" * 60)
            
            # Get data
            rows = cursor.execute(f"SELECT * FROM {table}").fetchall()
            if not rows:
                print("(No data found)")
            else:
                for row in rows:
                    # Convert row elements to string for printing
                    print(" | ".join(str(item) for item in row))
        except sqlite3.OperationalError as e:
            print(f"Table not found or error: {e}")
            
    conn.close()
    print(f"\n{'='*50}")

if __name__ == "__main__":
    inspect()
