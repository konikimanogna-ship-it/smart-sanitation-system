
import sqlite3
from flask import Blueprint, request, redirect, url_for, flash, session

staff_bp = Blueprint('staff', __name__)

DATABASE = 'database.db'


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# View all assigned complaints
@staff_bp.route('/staff/complaints')
def staff_complaints():

    if 'staff_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))

    conn = get_db_connection()

    complaints = conn.execute("""
        SELECT * FROM complaints
        WHERE assigned_staff = ?
        ORDER BY created_at DESC
    """, (session['staff_id'],)).fetchall()

    conn.close()

    return complaints


# View staff dashboard
@staff_bp.route('/staff/dashboard')
def staff_dashboard():

    if 'staff_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    total = conn.execute("""
        SELECT COUNT(*) FROM complaints
        WHERE assigned_staff = ?
    """, (session['staff_id'],)).fetchone()[0]

    pending = conn.execute("""
        SELECT COUNT(*) FROM complaints
        WHERE assigned_staff = ? AND status = 'Pending'
    """, (session['staff_id'],)).fetchone()[0]

    completed = conn.execute("""
        SELECT COUNT(*) FROM complaints
        WHERE assigned_staff = ? AND status = 'Completed'
    """, (session['staff_id'],)).fetchone()[0]

    conn.close()

    return {
        'total': total,
        'pending': pending,
        'completed': completed
    }


# Update complaint status
@staff_bp.route('/staff/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):

    if 'staff_id' not in session:
        flash('Please login first!', 'warning')
        return redirect(url_for('login'))

    status = request.form.get('status')

    allowed_status = ['Pending', 'In Progress', 'Completed']

    if status not in allowed_status:
        flash('Invalid status!', 'danger')
        return redirect(url_for('staff.staff_complaints'))

    conn = get_db_connection()

    complaint = conn.execute("""
        SELECT id FROM complaints
        WHERE id = ? AND assigned_staff = ?
    """, (complaint_id, session['staff_id'])).fetchone()

    if complaint is None:
        conn.close()
        flash('Complaint not assigned to you!', 'danger')
        return redirect(url_for('staff.staff_complaints'))

    conn.execute("""
        UPDATE complaints
        SET status = ?
        WHERE id = ?
    """, (status, complaint_id))

    conn.commit()
    conn.close()

    flash('Complaint status updated successfully!', 'success')

    return redirect(url_for('staff.staff_complaints'))


# Staff logout
@staff_bp.route('/staff/logout')
def staff_logout():

    session.pop('staff_id', None)
    flash('Logged out successfully!', 'success')

    return redirect(url_for('login'))
