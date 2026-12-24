from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from modules.authentication import auth

from modules.database import init_db, get_db
from modules.authentication import register_user, login_user
from modules.complaint import (
    create_complaint,
    user_complaints,
    all_complaints,
    get_complaint,
    assign_complaint,
    update_complaint_status
)
from modules.staff import get_staff, assigned_complaints
from modules.data_analysis import complaint_summary

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

init_db()


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please login first")
                return redirect(url_for("auth .login"))

            if role and session.get("role") != role:
                flash("Access denied")
                return redirect(url_for("dashboard"))

            return view(*args, **kwargs)
        return wrapped
    return decorator


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        ok, message = register_user(
            request.form["name"],
            request.form["email"],
            request.form["password"]
        )
        flash(message)

        if ok:
            return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = login_user(
            request.form["email"],
            request.form["password"]
        )

        if user:
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required()
def dashboard():
    role = session["role"]

    if role == "head":
        return redirect(url_for("head_dashboard"))

    if role == "staff":
        return redirect(url_for("staff_dashboard"))

    return redirect(url_for("user_dashboard"))


@app.route("/user-dashboard")
@login_required("user")
def user_dashboard():
    complaints = user_complaints(session["user_id"])
    return render_template(
        "user_dashboard.html",
        complaints=complaints
    )


@app.route("/submit-complaint", methods=["GET", "POST"])
@login_required("user")
def submit_complaint():
    if request.method == "POST":
        create_complaint(
            session["user_id"],
            request.form["title"],
            request.form["description"],
            request.form["category"]
        )

        flash("Complaint submitted successfully")
        return redirect(url_for("my_complaints"))

    return render_template("submit_complaint.html")


@app.route("/my-complaints")
@login_required("user")
def my_complaints():
    complaints = user_complaints(session["user_id"])
    return render_template(
        "my_complaints.html",
        complaints=complaints
    )


@app.route("/complaint-status/<int:complaint_id>")
@login_required("user")
def complaint_status(complaint_id):
    complaint = get_complaint(complaint_id)

    if not complaint or complaint["user_id"] != session["user_id"]:
        flash("Complaint not found")
        return redirect(url_for("my_complaints"))

    return render_template(
        "complaint_status.html",
        complaint=complaint
    )


@app.route("/head-dashboard")
@login_required("head")
def head_dashboard():
    total, summary = complaint_summary()

    return render_template(
        "head_dashboard.html",
        total=total,
        summary=summary
    )


@app.route("/manage-complaints")
@login_required("head")
def manage_complaints():
    complaints = all_complaints()

    return render_template(
        "manage_complaints.html",
        complaints=complaints
    )


@app.route("/assign-staff/<int:complaint_id>", methods=["GET", "POST"])
@login_required("head")
def assign_staff(complaint_id):
    complaint = get_complaint(complaint_id)

    if not complaint:
        flash("Complaint not found")
        return redirect(url_for("manage_complaints"))

    if request.method == "POST":
        assign_complaint(
            complaint_id,
            request.form["staff_id"]
        )
        flash("Staff assigned successfully")
        return redirect(url_for("manage_complaints"))

    return render_template(
        "assign_staff.html",
        complaint=complaint,
        staff=get_staff()
    )


@app.route("/staff-dashboard")
@login_required("staff")
def staff_dashboard():
    complaints = assigned_complaints(session["user_id"])

    return render_template(
        "staff_dashboard.html",
        complaints=complaints
    )


@app.route("/update-status/<int:complaint_id>", methods=["GET", "POST"])
@login_required("staff")
def update_status(complaint_id):
    complaint = get_complaint(complaint_id)

    if not complaint or complaint["assigned_staff"] != session["user_id"]:
        flash("Complaint not assigned to you")
        return redirect(url_for("staff_dashboard"))

    if request.method == "POST":
        update_complaint_status(
            complaint_id,
            request.form["status"]
        )
        flash("Status updated successfully")
        return redirect(url_for("staff_dashboard"))

    return render_template(
        "update_status.html",
        complaint=complaint
    )


@app.route("/reports")
@login_required("head")
def reports():
    total, summary = complaint_summary()

    return render_template(
        "reports.html",
        total=total,
        summary=summary
    )


@app.route("/feedback", methods=["GET", "POST"])
@login_required("user")
def feedback():
    if request.method == "POST":
        message = request.form["message"].strip()

        if message:
            con = get_db()
            con.execute(
                "INSERT INTO feedback(user_id, message) VALUES (?, ?)",
                (session["user_id"], message)
            )
            con.commit()
            con.close()

            flash("Feedback submitted successfully")
            return redirect(url_for("user_dashboard"))

    return render_template("feedback.html")


if __name__ == "__main__":
    app.run(debug=True)
    from authentication import auth

app.register_blueprint(auth)
from modules.database import init_db, get_db

from modules.complaint import complaint_bp

from modules.complaint import complaint_bp
from modules.staff import staff_bp
from modules.data_analysis import data_analysis_bp

app.register_blueprint(complaint_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(data_analysis_bp)
