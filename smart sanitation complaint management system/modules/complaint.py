
import sqlite3
from flask import (Blueprint, request, redirect, url_for, flash, session, flash,render_template)
from datetime import datetime

complaint_bp = Blueprint('complaint', __name__)

DATABASE = 'database.db'


# Connect to database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Submit a new complaint
@complaint_bp.route('/submit_complaint', methods=['POST'])
def submit_complaint():

    if 'user_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('auth.login'))

    title = request.form.get('title')
    description = request.form.get('description')
    location = request.form.get('location')
    category = request.form.get('category')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO complaints
        (user_id, title, description, location, category,
         status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        session['user_id'],
        title,
        description,
        location,
        category,
        'Pending',
        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    ))

    conn.commit()
    conn.close()

    flash('Complaint submitted successfully!', 'success')

    return redirect(url_for('user_dashboard'))


# View user's complaints
@complaint_bp.route('/my_complaints')
def my_complaints():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    complaints = conn.execute("""
        SELECT * FROM complaints
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (session['user_id'],)).fetchall()

    conn.close()

    return complaints


# View complaint details
@complaint_bp.route('/complaint_details/<int:complaint_id>')
def complaint_details(complaint_id):

    conn = get_db_connection()

    complaint = conn.execute("""
        SELECT * FROM complaints
        WHERE id = ?
    """, (complaint_id,)).fetchone()

    conn.close()

    if complaint is None:
        flash('Complaint not found!', 'danger')
        return redirect(url_for('user_dashboard'))

    return complaint
