from flask import Blueprint
from flask import render_template
from flask import session
from flask import redirect
from flask import flash
from flask import request

from models import Trek
from models import User
from models import Booking
from database import db
from datetime import datetime

from werkzeug.security import generate_password_hash

user = Blueprint("user", __name__)


def _require_user():

    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != "User":
        return "Unauthorized"

    return None


def _open_trek_locations():

    rows = (
        Trek.query.filter_by(status="Open")
        .with_entities(Trek.location)
        .distinct()
        .all()
    )
    return sorted({row[0] for row in rows if row[0]})


@user.route("/user")
def dashboard():

    guard = _require_user()
    if guard:
        return guard

    current_user = User.query.get_or_404(session["user_id"])

    open_treks = Trek.query.filter_by(status="Open").count()

    active_bookings = (
        Booking.query.join(Trek)
        .filter(
            Booking.user_id == current_user.id,
            Booking.status == "Booked",
            Trek.status.in_(["Open", "Started", "Closed"]),
        )
        .count()
    )

    completed_treks = (
        Booking.query.join(Trek)
        .filter(
            Booking.user_id == current_user.id,
            Booking.status == "Booked",
            Trek.status == "Completed",
        )
        .count()
    )

    total_treks = Trek.query.filter_by(status="Open").count()

    treks = Trek.query.filter_by(status="Open").order_by(Trek.id.desc()).limit(5).all()

    total_bookings = Booking.query.filter_by(user_id=current_user.id).count()

    bookings = (
        Booking.query.filter_by(user_id=current_user.id)
        .order_by(Booking.id.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "user/dashboard.html",
        user=current_user,
        open_treks=open_treks,
        active_bookings=active_bookings,
        completed_treks=completed_treks,
        treks=treks,
        total_treks=total_treks,
        bookings=bookings,
        total_bookings=total_bookings,
    )


@user.route("/user/treks")
def browse_treks():

    guard = _require_user()
    if guard:
        return guard

    keyword = request.args.get("keyword", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    location = request.args.get("location", "").strip()

    query = Trek.query.filter_by(status="Open")

    if keyword:
        query = query.filter(
            db.or_(
                Trek.name.contains(keyword),
                Trek.location.contains(keyword),
            )
        )

    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    if location:
        query = query.filter_by(location=location)

    treks = query.all()

    return render_template(
        "user/treks.html",
        treks=treks,
        keyword=keyword,
        difficulty=difficulty,
        location=location,
        locations=_open_trek_locations(),
    )


@user.route("/user/treks/<int:id>")
def trek_detail(id):

    guard = _require_user()
    if guard:
        return guard

    trek = Trek.query.get_or_404(id)

    already_booked = (
        Booking.query.filter_by(
            user_id=session["user_id"], trek_id=trek.id, status="Booked"
        ).first()
        is not None
    )

    return render_template(
        "user/trek_detail.html", trek=trek, already_booked=already_booked
    )


@user.route("/user/treks/<int:id>/book", methods=["POST"])
def book_trek(id):

    guard = _require_user()
    if guard:
        return guard

    trek = Trek.query.get_or_404(id)
    user_id = session["user_id"]

    if trek.status != "Open":
        flash("This trek is not open for booking.", "danger")
        return redirect(f"/user/treks/{id}")

    if trek.slots is None or trek.slots <= 0:
        flash("No slots available for this trek.", "danger")
        return redirect(f"/user/treks/{id}")

    duplicate = Booking.query.filter_by(
        user_id=user_id, trek_id=id, status="Booked"
    ).first()

    if duplicate:
        flash("You have already booked this trek.", "danger")
        return redirect(f"/user/treks/{id}")

    booking = Booking(
        user_id=user_id,
        trek_id=trek.id,
        booking_date=datetime.now().strftime("%d %b %Y"),
        status="Booked",
        payment_status="Pending",
    )
    db.session.add(booking)

    trek.slots -= 1
    if trek.slots == 0:
        trek.status = "Closed"

    db.session.commit()

    flash("Trek booked successfully.", "success")
    return redirect("/user/bookings")


@user.route("/user/bookings")
def my_bookings():

    guard = _require_user()
    if guard:
        return guard

    keyword = request.args.get("keyword", "").strip()
    status = request.args.get("status", "").strip()
    trek_status = request.args.get("trek_status", "").strip()

    query = Booking.query.filter_by(user_id=session["user_id"])

    if keyword:
        query = query.filter(Booking.trek.has(Trek.name.contains(keyword)))

    if status:
        query = query.filter_by(status=status)

    if trek_status:
        query = query.filter(Booking.trek.has(Trek.status == trek_status))

    bookings = query.order_by(Booking.id.desc()).all()

    return render_template(
        "user/bookings.html",
        bookings=bookings,
        keyword=keyword,
        status=status,
        trek_status=trek_status,
    )


@user.route("/user/bookings/<int:id>/cancel")
def cancel_booking(id):

    guard = _require_user()
    if guard:
        return guard

    booking = Booking.query.get_or_404(id)

    if booking.user_id != session["user_id"]:
        flash("Unauthorized access.", "danger")
        return redirect("/")

    if booking.status == "Cancelled":
        flash("This booking is already cancelled.", "danger")
        return redirect("/user/bookings")

    if booking.trek and booking.trek.status == "Completed":
        flash("This trek has already been completed and cannot be cancelled.", "danger")
        return redirect("/user/bookings")

    booking.status = "Cancelled"

    if booking.trek:
        booking.trek.slots = (booking.trek.slots or 0) + 1
        if booking.trek.status == "Closed":
            booking.trek.status = "Open"

    db.session.commit()

    flash("Booking cancelled.", "success")
    return redirect("/user/bookings")


@user.route("/user/history")
def history():

    guard = _require_user()
    if guard:
        return guard

    bookings = (
        Booking.query.join(Trek, Booking.trek_id == Trek.id)
        .filter(
            Booking.user_id == session["user_id"],
            Booking.status == "Booked",
            Trek.status == "Completed",
        )
        .order_by(Booking.id.desc())
        .all()
    )

    return render_template("user/history.html", bookings=bookings)


@user.route("/user/profile", methods=["GET", "POST"])
def profile():

    guard = _require_user()
    if guard:
        return guard

    current_user = User.query.get_or_404(session["user_id"])

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        if not name or not email:
            flash("Name and Email are required.", "danger")
            return render_template("user/profile.html", user=current_user)

        existing = User.query.filter(
            User.email == email, User.id != current_user.id
        ).first()
        if existing:
            flash("That email is already in use by another account.", "danger")
            return render_template("user/profile.html", user=current_user)

        if new_password or confirm_password:
            if new_password != confirm_password:
                flash("New password and confirmation do not match.", "danger")
                return render_template("user/profile.html", user=current_user)
            if len(new_password) < 6:
                flash("New password must be at least 6 characters.", "danger")
                return render_template("user/profile.html", user=current_user)
            current_user.password = generate_password_hash(new_password)

        current_user.name = name
        current_user.email = email

        db.session.commit()

        flash("Profile updated successfully.", "success")
        return redirect("/user/profile")

    return render_template("user/profile.html", user=current_user)
