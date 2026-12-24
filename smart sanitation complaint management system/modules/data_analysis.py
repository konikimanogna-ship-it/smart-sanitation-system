from flask import Blueprint

analysis_bp = Blueprint('analysis', __name__)
import sqlite3
from flask import Blueprint, render_template, session, redirect, url_for

data_analysis_bp = Blueprint('data_analysis', __name__)

DATABASE = 'database.db'


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Complaint Analysis Dashboard
@data_analysis_bp.route('/head/analysis')
def complaint_analysis():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()

    # Total complaints
    total = conn.execute("""
        SELECT COUNT(*) FROM complaints
    """).fetchone()[0]

    # Pending complaints
    pending = conn.execute("""
        SELECT COUNT(*) FROM complaints
        WHERE status = 'Pending'
    """).fetchone()[0]

    # In progress complaints
    in_progress = conn.execute("""
        SELECT COUNT(*) FROM complaints
        WHERE status = 'In Progress'
    """).fetchone()[0]

    # Completed complaints
    completed = conn.execute("""
        SELECT COUNT(*) FROM complaints
        WHERE status = 'Completed'
    """).fetchone()[0]

    # Category wise analysis
    categories = conn.execute("""
        SELECT category, COUNT(*) AS count
        FROM complaints
        GROUP BY category
    """).fetchall()

    # Location wise analysis
    locations = conn.execute("""
        SELECT location, COUNT(*) AS count
        FROM complaints
        GROUP BY location
    """).fetchall()

    conn.close()

    return render_template(
        'report.html',
        total=total,
        pending=pending,
        in_progress=in_progress,
        completed=completed,
        categories=categories,
        locations=locations
    )
