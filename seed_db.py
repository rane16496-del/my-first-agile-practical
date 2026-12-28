from database import get_db_connection

def seed_rooms():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Image URLs from Unsplash (High quality, reliable)
    img_luxury = "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?ixlib=rb-4.0.3&auto=format&fit=crop&w=1470&q=80"
    img_vineyard = "https://images.unsplash.com/photo-1524312814326-bdd6780708cb?ixlib=rb-4.0.3&auto=format&fit=crop&w=1470&q=80" # Actually a nature/vineyard vibe
    img_modern = "https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1470&q=80"
    img_resort = "https://images.unsplash.com/photo-1582719508461-905c673771fd?ixlib=rb-4.0.3&auto=format&fit=crop&w=1450&q=80"
    img_budget = "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?ixlib=rb-4.0.3&auto=format&fit=crop&w=1470&q=80"

    # 10 Nashik hotels
    rooms = [
        ("The Gateway Hotel Ambad", 7500, img_luxury, "Surrounded by lush gardens, this premium hotel offers a blend of modern luxury and traditional hospitality. Features a pool and fine dining."),
        ("The Source at Sula", 12000, img_vineyard, "Stay in the heart of the vineyards. India's first heritage winery resort with Tuscan-themed architecture and wine tours."),
        ("Express Inn Nashik", 5500, img_modern, "A luxury hotel overlooking the Pandavlena Caves. Offers spacious rooms, a spa, and easy access to the city center."),
        ("Radisson Blu Hotel & Spa", 8000, img_resort, "Contemporary design meets comfort. Enjoy the extensive spa, outdoor pool, and multiple dining options."),
        ("Courtyard by Marriott", 6500, img_modern, "Modern hotel with well-appointed rooms, a fitness center, and an outdoor pool. Located conveniently near industrial hubs."),
        ("Ibis Nashik", 3500, img_budget, "Vibrant economy hotel offering modern rooms, a 24-hour restaurant, and a bar. Great for business and leisure travelers."),
        ("Ginger Nashik", 3000, img_budget, "Smart basics hotel providing clean, safe, and affordable accommodation. Features a fitness center and multi-cuisine restaurant."),
        ("Regenta Resort Soma Vine Village", 7000, img_vineyard, "Scenic resort located within Soma Vine Village. Offers vineyard views, wine tasting, and a relaxing infinity pool."),
        ("GP Farm Hotel & Resort", 4000, img_resort, "Nature-centric resort perfect for family getaways. Features lush lawns, an adventure park, and comfortable cottages."),
        ("Hotel Seven Heaven", 2500, img_budget, "Budget-friendly hotel with modern amenities and comfortable rooms. Conveniently located for exploring the city.")
    ]
    
    print("Clearing old room data...")
    cursor.execute("DELETE FROM rooms")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='rooms'") 
    
    print("Seeding 10 Nashik hotels with Unsplash images...")
    for room in rooms:
        cursor.execute("INSERT INTO rooms (name, price, image_url, description) VALUES (?, ?, ?, ?)", room)
        print(f"Added: {room[0]}")
            
    conn.commit()
    conn.close()
    print("Room seeding completed.")

if __name__ == "__main__":
    seed_rooms()
