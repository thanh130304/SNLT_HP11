from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "secret_key_here"

DATABASE = 'database.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            year INTEGER,
            school TEXT,
            subject TEXT,
            status TEXT DEFAULT 'Chưa tham gia'
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        conn = get_db()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return render_template('register.html', error="Tên tài khoản đã tồn tại!")
        conn.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            session['user'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Email hoặc mật khẩu không đúng!")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/')
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    students = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    return render_template('dashboard.html', students=students, username=session['user'])

@app.route('/add_student', methods=['POST'])
def add_student():
    if 'user' not in session:
        return redirect(url_for('login'))
    name = request.form['name']
    year = request.form['year']
    school = request.form['school']
    subject = request.form['subject']
    conn = get_db()
    conn.execute('INSERT INTO students (name, year, school, subject) VALUES (?, ?, ?, ?)',
                 (name, year, school, subject))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/update_status', methods=['POST'])
def update_status():
    if 'user' not in session:
        return jsonify({'status': 'error', 'message': 'Chưa đăng nhập'})
    student_id = request.form['id']
    status = request.form['status']
    conn = get_db()
    conn.execute('UPDATE students SET status=? WHERE id=?', (status, student_id))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})

if __name__ == "__main__":
    app.run(debug=True)
