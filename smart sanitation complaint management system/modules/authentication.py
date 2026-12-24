
from flask import (
    Blueprint, request, redirect,
    url_for, session, flash, render_template
)
from werkzeug.security import generate_password_hash, check_password_hash
from modules.database import get_db_connection

auth = Blueprint('auth', __name__)


# Student Registration
@auth.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']

        if not name or not email or not password:
            flash("Please fill all fields!", "danger")
            return redirect(url_for('auth.register'))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for('auth.register'))

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, ?)
            """, (name, email, hashed_password, 'student'))

            conn.commit()
            flash("Registration successful! Please login.", "success")

            return redirect(url_for('auth.login'))

        except Exception:
            flash("Email already exists or registration failed.", "danger")

        finally:
            conn.close()

    return render_template('register.html')


# User Login
@auth.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email'].strip().lower()
        password = request.form['password']

        conn = get_db_connection()

        user = conn.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()

        conn.close()

        if user and check_password_hash(user['password'], password):

            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']

            flash("Login successful!", "success")

            if user['role'] == 'head':
                return redirect(url_for('head_dashboard'))

            elif user['role'] == 'staff':
                return redirect(url_for('staff.staff_dashboard'))

            else:
                return redirect(url_for('student.student_dashboard'))

        flash("Invalid email or password!", "danger")

    return render_template('login.html')


# Logout
@auth.route('/logout')
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for('index'))


# Student Authentication
def student_required():

    if 'user_id' not in session:
        return False

    return session.get('role') == 'student'


# Department Head Authentication
def head_required():

    if 'user_id' not in session:
        return False

    return session.get('role') == 'head'


# Staff Authentication
def staff_required():

    if 'user_id' not in session:
        return False

    return session.get('role') == 'staff'
