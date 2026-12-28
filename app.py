from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import database
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Change this in production!

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/setup_hotel', methods=['GET', 'POST'])
def setup_hotel():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    # Check if already has hotel
    existing_hotel = database.get_hotel_by_user_id(session['user_id'])
    if existing_hotel:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        image_url = request.form.get('image_url')
        
        database.create_hotel(session['user_id'], name, location, image_url)
        
        # Update session
        hotel = database.get_hotel_by_user_id(session['user_id'])
        session['hotel_id'] = hotel['id']
        session['hotel_name'] = hotel['name']
        
        flash('Hotel setup successful!')
        return redirect(url_for('dashboard'))
        
    return render_template('setup_hotel.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    # Ensure hotel is setup
    hotel = database.get_hotel_by_user_id(session['user_id'])
    if not hotel:
        return redirect(url_for('setup_hotel'))
        
    # Store hotel info in session if not present (e.g. after login)
    if 'hotel_id' not in session:
        session['hotel_id'] = hotel['id']
        session['hotel_name'] = hotel['name']
    
    hotel_id = hotel['id']
    
    room_count, booking_count = database.get_hotel_stats(hotel_id) # Simplify stats
    bookings = database.get_all_bookings(hotel_id)
    customers = database.get_customers(hotel_id)
    
    return render_template('dashboard.html', 
                         total_rooms=room_count,
                         occupied_rooms=len([b for b in bookings if b['status'] == 'Confirmed']),
                         total_customers=len(customers),
                         bookings=bookings)

@app.route('/new_booking', methods=['GET', 'POST'])
def new_booking():
    if 'user_id' not in session: return redirect(url_for('login'))
    if 'hotel_id' not in session: return redirect(url_for('setup_hotel'))
    
    hotel_id = session['hotel_id']
        
    if request.method == 'POST':
        # Customer Details
        name = request.form['name']
        phone = request.form['phone']
        email = request.form.get('email', '')
        id_proof = request.form['id_proof']
        
        # Room Details
        room_id = request.form['room_id']
        check_in = request.form['check_in']
        check_out = request.form['check_out']
        
        # Logic: Create Customer first (linked to HOTEL), then Booking
        customer_id = database.create_customer(hotel_id, name, phone, email, '', id_proof)
        
        # Calculate amount
        room = database.get_room_by_id(room_id)
        
        # Calculate days
        d1 = datetime.strptime(check_in, "%Y-%m-%d")
        d2 = datetime.strptime(check_out, "%Y-%m-%d")
        days = abs((d2 - d1).days)
        if days == 0: days = 1 # Minimum 1 day
        
        total_amount = room['price'] * days 
        
        database.create_booking(customer_id, room_id, check_in, check_out, total_amount)
        
        flash(f'Booking confirmed for {name}!')
        return redirect(url_for('dashboard'))
        
    rooms = database.get_rooms(hotel_id)
    return render_template('new_booking.html', rooms=rooms)

@app.route('/add_room', methods=['GET', 'POST'])
def add_room():
    if 'user_id' not in session: return redirect(url_for('login'))
    if 'hotel_id' not in session: return redirect(url_for('setup_hotel'))
        
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        image_url = request.form['image_url']
        description = request.form['description']
        
        database.create_room(session['hotel_id'], name, price, image_url, description)
        flash('New room added successfully!')
        return redirect(url_for('rooms'))
        
    return render_template('add_room.html')

@app.route('/customers')
def customers():
    if 'user_id' not in session: return redirect(url_for('login'))
    if 'hotel_id' not in session: return redirect(url_for('setup_hotel'))
    
    all_customers = database.get_customers(session['hotel_id'])
    return render_template('customers.html', customers=all_customers)

@app.route('/rooms')
def rooms():
    if 'user_id' not in session: return redirect(url_for('login'))
    if 'hotel_id' not in session: return redirect(url_for('setup_hotel'))
        
    hotel_id = session['hotel_id']
    all_rooms = database.get_rooms(hotel_id)
    
    # Get today's date in YYYY-MM-DD format
    today = datetime.now().strftime('%Y-%m-%d')
    occupied_ids = database.get_active_booking_room_ids(today, hotel_id)
    
    return render_template('rooms.html', rooms=all_rooms, occupied_ids=occupied_ids)


@app.route('/bills')
def bills():
    if 'user_id' not in session: return redirect(url_for('login'))
    if 'hotel_id' not in session: return redirect(url_for('setup_hotel'))
    
    # Reuse dashboard logic but maybe we want ALL bookings (dashboard has recent 10 if we limited it)
    # For now, let's just get all bookings sorted by date desc
    bookings = database.get_all_bookings(session['hotel_id'])
    return render_template('bills.html', bookings=bookings)

@app.route('/help')
def help():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('help.html')

@app.route('/bill/<int:booking_id>')
def bill(booking_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    if 'hotel_id' not in session: return redirect(url_for('setup_hotel'))
        
    booking = database.get_booking_by_id(booking_id)
    if not booking:
        flash('Booking not found')
        return redirect(url_for('dashboard'))
        
    # Calculate days
    d1 = datetime.strptime(booking['check_in_date'], "%Y-%m-%d")
    d2 = datetime.strptime(booking['check_out_date'], "%Y-%m-%d")
    days = abs((d2 - d1).days)
    if days == 0: days = 1 # Minimum 1 day
    
    return render_template('bill.html', booking=booking, days=days)

@app.route('/delete_booking/<int:booking_id>')
def delete_booking(booking_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    # Security check: Ensure booking belongs to current hotel
    # For now assuming simple id check is enough for this demo
    database.delete_booking(booking_id)
    flash('Booking deleted successfully')
    return redirect(url_for('dashboard'))

@app.route('/delete_customer/<int:customer_id>')
def delete_customer(customer_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    database.delete_customer(customer_id)
    flash('Customer deleted successfully')
    return redirect(url_for('customers'))

@app.route('/checkout/<int:booking_id>')
def checkout(booking_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    database.check_out_booking(booking_id)
    flash('Guest checked out successfully. Room is now available.')
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user exists
        if database.get_user_by_email(email):
            flash('Email already exists!')
            return redirect(url_for('signup'))
        
        password_hash = generate_password_hash(password)
        database.create_user(name, email, password_hash)
        
        flash('Signup successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = database.get_user_by_email(email)
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password')
            
    return render_template('login.html')




if __name__ == '__main__':
    database.init_db()  # Ensure DB is created on start
    app.run(debug=True)
