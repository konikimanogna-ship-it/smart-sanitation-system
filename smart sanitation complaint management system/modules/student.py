import os
import uuid

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

from modules.database import get_db_connection


student_bp = Blueprint("student", __name__)
ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


def _is_student():
    return session.get("role") == "student" and "user_id" in session


@student_bp.route("/student/dashboard")
def student_dashboard():
    if not _is_student():
        flash("Please log in with a student account.", "warning")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    status_rows = conn.execute(
        "SELECT status, COUNT(*) AS count FROM complaints "
        "WHERE user_id = ? GROUP BY status",
        (session["user_id"],),
    ).fetchall()
    conn.close()

    status_counts = {row["status"]: row["count"] for row in status_rows}
    counts = {
        "Pending": status_counts.get("Pending", 0),
        "In Progress": status_counts.get("In Progress", 0),
        "Resolved": status_counts.get("Resolved", 0)
        + status_counts.get("Completed", 0),
    }
    return render_template("user_dashboard.html", counts=counts)


@student_bp.route("/student/complaint/new", methods=["GET", "POST"])
def complaint_form():
    if not _is_student():
        flash("Please log in with a student account.", "warning")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()

        if not category or not location or not description:
            flash("Please complete all complaint details.", "danger")
            return render_template("submit_complaint.html")

        image = request.files.get("complaint_image")
        image_filename = None
        if image and image.filename:
            safe_name = secure_filename(image.filename)
            extension = safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
            if extension not in ALLOWED_IMAGE_EXTENSIONS:
                flash("Upload a JPG, PNG, or WEBP image.", "danger")
                return render_template("submit_complaint.html")

            image_filename = f"{uuid.uuid4().hex}_{safe_name}"
            upload_folder = current_app.config.get(
                "UPLOAD_FOLDER", os.path.join("static", "uploads", "complaint_images")
            )
            os.makedirs(upload_folder, exist_ok=True)
            image.save(os.path.join(upload_folder, image_filename))

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO complaints "
            "(user_id, category, location, description, image_filename, status) "
            "VALUES (?, ?, ?, ?, ?, 'Pending')",
            (session["user_id"], category, location, description, image_filename),
        )
        conn.commit()
        conn.close()

        flash("Complaint submitted successfully.", "success")
        return redirect(url_for("student.student_dashboard"))

    return render_template("submit_complaint.html")


@student_bp.route("/student/complaints")
def my_complaints():
    if not _is_student():
        flash("Please log in with a student account.", "warning")
        return redirect(url_for("auth.login"))

    conn = get_db_connection()
    complaints = conn.execute(
        "SELECT * FROM complaints WHERE user_id = ? ORDER BY created_at DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    return render_template("my_complaints.html", complaints=complaints)