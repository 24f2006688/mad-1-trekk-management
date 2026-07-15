from flask import Blueprint

from flask import session
from flask import redirect
from flask import render_template
from flask import flash
from flask import request
from werkzeug.security import generate_password_hash

from models import Trek
from models import User
from models import StaffProfile
from models import Booking

from database import db

staff = Blueprint("staff", __name__)


def _require_staff():

    if "user_id" not in session:
        return redirect("/login")
    if session.get("role") != "Staff":
        return "Unauthorized"
    return None


@staff.route("/staff")
def dashboard():

    guard = _require_staff()
    if guard:
        return guard

    assigned_treks = Trek.query.filter_by(staff_id=session["user_id"]).all()

    for trek in assigned_treks:
        trek.participant_count = Booking.query.filter_by(
            trek_id=trek.id, status="Booked"
        ).count()

    return render_template("staff/dashboard.html", treks=assigned_treks)


@staff.route("/staff/edit/<int:id>", methods=["GET", "POST"])
def edit_trek(id):

    guard = _require_staff()
    if guard:
        return guard

    trek = Trek.query.get_or_404(id)

    if trek.staff_id != session["user_id"]:
        flash("Unauthorized access.", "danger")
        return redirect("/")

    if request.method == "POST":

        try:
            slots = int(request.form["slots"])
        except (ValueError, KeyError):
            flash("Slots must be a whole number.", "danger")
            return render_template("staff/edit_trek.html", trek=trek)

        trek.slots = slots
        trek.status = request.form["status"]

        db.session.commit()

        flash("Trek updated successfully.", "success")
        return redirect("/staff")

    return render_template("staff/edit_trek.html", trek=trek)


@staff.route("/staff/participants/<int:trek_id>")
def participants(trek_id):

    guard = _require_staff()
    if guard:
        return guard

    trek = Trek.query.get_or_404(trek_id)

    if trek.staff_id != session["user_id"]:
        flash("Unauthorized access.", "danger")
        return redirect("/")

    bookings = Booking.query.filter_by(trek_id=trek_id).all()

    return render_template("staff/participants.html", trek=trek, bookings=bookings)


@staff.route("/staff/complete/<int:id>")
def complete(id):

    guard = _require_staff()
    if guard:
        return guard

    trek = Trek.query.get_or_404(id)

    if trek.staff_id != session["user_id"]:
        flash("Unauthorized access.", "danger")
        return redirect("/")
    trek.status = "Completed"

    db.session.commit()

    flash("Trek marked as completed.", "success")
    return redirect("/staff")


@staff.route("/staff/profile", methods=["GET", "POST"])
def profile():

    guard = _require_staff()
    if guard:
        return guard

    user_id = session["user_id"]
    user = User.query.get_or_404(user_id)
    profile = StaffProfile.query.filter_by(user_id=user_id).first()
    assigned_treks = Trek.query.filter_by(staff_id=user_id).all()

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        phone = request.form.get("phone")
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        if not email:
            flash(" Email is required ", "danger")
            return render_template(
                "staff/profile.html", user=user, profile=profile, treks=assigned_treks
            )

        try:
            experience = int(request.form.get("experience") or 0)
        except ValueError:
            flash("Experience must be a whole number.", "danger")
            return render_template(
                "staff/profile.html", user=user, profile=profile, treks=assigned_treks
            )

        existing = User.query.filter(User.email == email, User.id != user_id).first()
        if existing:
            flash("That email is already in use by another account.", "danger")
            return render_template(
                "staff/profile.html", user=user, profile=profile, treks=assigned_treks
            )

        if new_password or confirm_password:
            if new_password != confirm_password:
                flash("New password and confirmation do not match.", "danger")
                return render_template(
                    "staff/profile.html",
                    user=user,
                    profile=profile,
                    treks=assigned_treks,
                )
            if len(new_password) < 6:
                flash("New password must be at least 6 characters.", "danger")
                return render_template(
                    "staff/profile.html",
                    user=user,
                    profile=profile,
                    treks=assigned_treks,
                )
            user.password = generate_password_hash(new_password)

        user.email = email

        if profile is None:
            profile = StaffProfile(
                user_id=user_id,
                phone=phone,
                experience=experience,
            )
            db.session.add(profile)
        else:
            profile.phone = phone
            profile.experience = experience

        db.session.commit()

        flash("Profile updated successfully.", "success")
        return redirect("/staff/profile")

    return render_template(
        "staff/profile.html", user=user, profile=profile, treks=assigned_treks
    )