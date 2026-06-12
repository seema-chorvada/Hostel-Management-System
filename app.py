from flask import Flask, render_template, request, redirect, url_for
import mysql.connector  
import os

app = Flask(__name__)


UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# my sql connection function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",                      
        password="123@sima",   
        database="hostel_db"              
    )

# data base initialization function
def init_db():
    # fristly we need to create database if not exists
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="123@sima"
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS hostel_db")
    conn.commit()
    cursor.close()
    conn.close()

#    teble main function
    conn = get_db_connection()
    cursor = conn.cursor()
    
    #  rooms table
    cursor.execute('''CREATE TABLE IF NOT EXISTS rooms (
                        room_no VARCHAR(50) PRIMARY KEY, 
                        room_type VARCHAR(50), 
                        capacity INT)''')
                        
    #  students table
    cursor.execute('''CREATE TABLE IF NOT EXISTS students (
                        id INT AUTO_INCREMENT PRIMARY KEY, 
                        name VARCHAR(100), 
                        room_no VARCHAR(50), 
                        document_path VARCHAR(255))''')
                        
    #  fees table
    cursor.execute('''CREATE TABLE IF NOT EXISTS fees (
                        id INT AUTO_INCREMENT PRIMARY KEY, 
                        student_id INT, 
                        amount DECIMAL(10, 2), 
                        status VARCHAR(50), 
                        month VARCHAR(50))''')
    conn.commit()
    cursor.close()
    conn.close()

# application start that time we need to create database and tables
init_db()

# ---- ROUTES ----

#  Dashboard
@app.route('/')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # of total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    
    # of vacant rooms
    cursor.execute("SELECT COUNT(*) FROM rooms")
    total_rooms = cursor.fetchone()[0]
    vacant_rooms = total_rooms - total_students if total_rooms > total_students else 0
    
    # of pending payments
    cursor.execute("SELECT COUNT(*) FROM fees WHERE status='Pending'")
    pending_payments = cursor.fetchone()[0]
    
    cursor.close()
    conn.close()
    
    return render_template('dashboard.html', total_students=total_students, vacant_rooms=vacant_rooms, pending_payments=pending_payments)

#  Room Management
@app.route('/rooms', methods=['GET', 'POST'])
def rooms():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        room_no = request.form['room_no']
        room_type = request.form['room_type']
        capacity = request.form['capacity']
        
        try:
            
            cursor.execute("INSERT INTO rooms (room_no, room_type, capacity) VALUES (%s, %s, %s)", (room_no, room_type, capacity))
            conn.commit()
        except Exception as e:
            print("Room already exists or Error:", e)
            
        cursor.close()
        conn.close()
        return redirect(url_for('rooms'))
        
    cursor.execute("SELECT * FROM rooms")
    all_rooms = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('rooms.html', rooms=all_rooms)

# Student Management
@app.route('/students', methods=['GET', 'POST'])
def students():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form['name']
        room_no = request.form['room_no']
        file = request.files['document']
        
        filename = ""
        if file:
            filename = file.filename
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
        cursor.execute("INSERT INTO students (name, room_no, document_path) VALUES (%s, %s, %s)", (name, room_no, filename))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('students'))
        
    cursor.execute("SELECT * FROM students")
    all_students = cursor.fetchall()
    
    cursor.execute("SELECT room_no FROM rooms")
    all_rooms = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('students.html', students=all_students, rooms=all_rooms)

#  Fee Management
@app.route('/fees', methods=['GET', 'POST'])
def fees():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        student_id = request.form['student_id']
        amount = request.form['amount']
        month = request.form['month']
        status = request.form['status']
        
        cursor.execute("INSERT INTO fees (student_id, amount, status, month) VALUES (%s, %s, %s, %s)", (student_id, amount, status, month))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('fees'))
        
    cursor.execute('''SELECT fees.id, students.name, fees.amount, fees.month, fees.status 
                      FROM fees JOIN students ON fees.student_id = students.id''')
    all_fees = cursor.fetchall()
    
    cursor.execute("SELECT id, name FROM students")
    all_students = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('fees.html', fees=all_fees, students=all_students)

if __name__ == '__main__':
    app.run(debug=True)