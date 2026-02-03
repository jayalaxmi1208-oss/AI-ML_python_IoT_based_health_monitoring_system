from flask import Flask, request, render_template, session, redirect, flash
import pickle
import numpy as np
import sqlite3
import warnings
import os

warnings.filterwarnings("ignore")

# Load the trained model
model_file_path = "random_forest_model_virtual_doc.pkl"
with open(model_file_path, "rb") as file:
    model = pickle.load(file)

# Initialize Flask app
app = Flask(name)
app.secret_key = "doctor"

def connect_to_db():
    conn = sqlite3.connect("doctor.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = connect_to_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS login (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );
    """)

    conn.commit()
    conn.close()

# Create the table when the app starts
create_tables()

@app.route("/")
def login():
    return render_template("login.html")

@app.route('/add_users', methods=['POST'])
def add_users():
    name = request.form.get('uname')
    email = request.form.get('uemail')
    password = request.form.get('upassword')

    conn = connect_to_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO login(name, email, password)
        VALUES (?, ?, ?)
    """, (name, email, password))
    conn.commit()

    session['user_id'] = cursor.lastrowid
    session['user_name'] = name
    session['user_email'] = email

    conn.close()
    return render_template("successfull.html")

@app.route('/login_validation', methods=['POST'])
def login_validation():
    email = request.form.get('email')
    password = request.form.get('password')

    conn = connect_to_db()
    cursor = conn.cursor()

    cursor.execute("SELECT user_id, name, email FROM login WHERE email = ? AND password = ?", (email, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        session['user_id'] = user['user_id']
        session['user_name'] = user['name']
        session['user_email'] = user['email']
        return redirect('/starter')
    else:
        flash('Invalid email or password', 'danger')
        return redirect('/')

@app.route("/starter")
def home1():
    return render_template("home.html")

@app.route("/form")
def form():
    return render_template("form.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        heart_rate = float(request.form["heart_rate"])
        ecg_value = float(request.form["ecg_value"])
        temperature = float(request.form["temperature"])
        height = float(request.form["height"])
        age = int(request.form["age"])
        weight = float(request.form["weight"])

        input_data = np.array([[heart_rate, ecg_value, temperature, height, age, weight]])

        prediction = model.predict(input_data)[0]

        severity_mapping = {0: "Low Severity", 1: "Medium Severity", 2: "High Severity"}
        result = severity_mapping.get(prediction, "Unknown")

        return render_template("form.html", prediction_text=f"Predicted Severity: {result}")
    except Exception as e:
        return render_template("form.html", prediction_text=f"Error: {str(e)}")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if name == "main":
    app.run(debug=True, port=8000)