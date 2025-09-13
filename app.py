from flask import Flask, render_template, request, redirect, session
import mysql.connector
import hashlib

app = Flask(__name__)
app.secret_key = "your_secret_key"

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="4022",
    database="health_tracker"
)
cursor = db.cursor(dictionary=True)

# ---------- Routes ----------
@app.route('/')
def home():
    return render_template("login.html")

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = hashlib.sha256(request.form['password'].encode()).hexdigest()

        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", 
                       (name, email, password))
        db.commit()
        return redirect('/')
    return render_template("signup.html")

@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = hashlib.sha256(request.form['password'].encode()).hexdigest()

    cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
    user = cursor.fetchone()

    if user:
        session['user_id'] = user['id']
        return redirect('/dashboard')
    else:
        return "Invalid Credentials!"

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/')
    
    if request.method == 'POST':
        weight = float(request.form.get('weight', 0))
        height = float(request.form.get('height', 0)) / 100
        steps = int(request.form.get('steps', 0))
        sleep = float(request.form.get('sleep', 0))
        calories = float(request.form.get('calories', 0))

        bmi = round(weight / (height * height), 2) if height > 0 else 0

        cursor.execute("""
            INSERT INTO health_data (user_id, weight, height, steps, sleep_hours, calories_burned, bmi)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (session['user_id'], weight, height, steps, sleep, calories, bmi))
        db.commit()


    cursor.execute("SELECT * FROM health_data WHERE user_id=%s ORDER BY id DESC LIMIT 1", (session['user_id'],))
    data = cursor.fetchone()
    return render_template("dashboard.html", data=data)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')
    
if __name__ == "__main__":
    app.run(debug=True)
