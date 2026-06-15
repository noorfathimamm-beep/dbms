from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from datetime import datetime

app = Flask(__name__)
app.secret_key = "trainproject"

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["train_ticket_system"]

users = db["users"]
bookings = db["bookings"]

# ---------------- HOME ----------------
@app.route('/')
def home():

    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('index.html')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        existing_user = users.find_one({"email": email})

        if existing_user:
            return "User already exists"

        users.insert_one({
            "username": username,
            "email": email,
            "password": password
        })

        return redirect(url_for('login'))

    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = users.find_one({
            "email": email,
            "password": password
        })

        if user:
            session['user'] = user['username']
            return redirect(url_for('home'))

        else:
            return "Invalid Email or Password"

    return render_template('login.html')

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():

    session.pop('user', None)
    return redirect(url_for('login'))

# ---------------- BOOK TICKET ----------------
@app.route('/book', methods=['POST'])
def book_ticket():

    booking_data = {
        "name": request.form['name'],
        "age": request.form['age'],
        "gender": request.form['gender'],
        "train": request.form['train'],
        "source": request.form['source'],
        "destination": request.form['destination'],
        "date": request.form['date'],
        "class_type": request.form['class_type'],
        "timestamp": datetime.now()
    }

    bookings.insert_one(booking_data)

    return redirect(url_for('payment'))

# ---------------- PAYMENT PAGE ----------------
@app.route('/payment')
def payment():

    latest_booking = bookings.find_one(
        sort=[("timestamp", -1)]
    )

    return render_template(
        'payment.html',
        booking=latest_booking
    )

# ---------------- PAYMENT SUCCESS ----------------
@app.route('/payment_success', methods=['POST'])
def payment_success():

    payment_method = request.form['payment']

    return f"Payment Successful using {payment_method}"

# ---------------- VIEW BOOKINGS ----------------
@app.route('/bookings')
def view_bookings():

    all_bookings = bookings.find().sort("timestamp", -1)

    return render_template(
        'bookings.html',
        bookings=all_bookings
    )

# ---------------- DELETE BOOKING ----------------
@app.route('/delete/<name>')
def delete_booking(name):

    bookings.delete_one({"name": name})

    return redirect(url_for('view_bookings'))

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    total_users = users.count_documents({})
    total_bookings = bookings.count_documents({})

    revenue = total_bookings * 575

    return render_template(
        'dashboard.html',
        total_users=total_users,
        total_bookings=total_bookings,
        revenue=revenue
    )

# ---------------- MAIN ----------------
if __name__ == '__main__':
    app.run(debug=True)