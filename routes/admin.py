from flask import Blueprint

admin = Blueprint("admin", __name__)

from flask import session
from flask import redirect
from flask import render_template
from flask import request
from flask import flash


from models import User
from models import Trek
from models import Booking

from database import db
from sqlalchemy import or_, cast, String
from werkzeug.security import generate_password_hash


@admin.route("/admin")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "Admin":
        return "Unauthorized"

    total_users = User.query.filter_by(role="User").count()

    total_staff = User.query.filter_by(role="Staff").count()

    total_treks = Trek.query.count()

    total_bookings = Booking.query.count()

    return render_template(
        "admin/dashboard.html",
        users=total_users,
        staff=total_staff,
        treks=total_treks,
        bookings=total_bookings,
    )


@admin.route("/admin/add_trek", methods=["GET", "POST"])
def add_trek():

    if session.get("role") != "Admin":
        return redirect("/login")

    staff_list = User.query.filter_by(role="Staff", approved=True).all()
    
    if request.method == "POST":
        try:
            duration = int(request.form["duration"])
            slots = int(request.form["slots"])
        except (ValueError, KeyError):
            flash("Duration and Slots must be whole numbers.", "danger")
            return render_template("admin/add_trek.html", staff_list=staff_list)

        staff_id = request.form.get("staff_id") or None

        trek = Trek(
            name=request.form["name"],
            location=request.form["location"],
            difficulty=request.form["difficulty"],
            duration=duration,
            slots=slots,
            status=request.form.get("status", "Pending"),
            start_date=request.form.get("start_date"),
            end_date=request.form.get("end_date"),
            staff_id=staff_id,
            description=request.form.get("description"),
        )
        db.session.add(trek)

        db.session.commit()

        return redirect("/admin/treks")

    return render_template("admin/add_trek.html", staff_list=staff_list)


@admin.route("/admin/treks")
def treks():

    if session.get("role") != "Admin":
        return redirect("/login")

    keyword = request.args.get("keyword", "").strip()
    query = Trek.query
    if keyword:
        query = query.filter(
            or_(
                Trek.name.contains(keyword),
                Trek.location.contains(keyword),
                Trek.difficulty.contains(keyword),
                Trek.staff.has(User.name.contains(keyword)),
            )
        )
    all_treks = query.all()
    return render_template("admin/treks.html", treks=all_treks, keyword=keyword)


@admin.route("/admin/edit_trek/<int:id>", methods=["GET", "POST"])
def edit_trek(id):

    if session.get("role") != "Admin":
        return redirect("/login")

    trek = Trek.query.get_or_404(id)
    staff_list = User.query.filter_by(role="Staff", approved=True).all()

    if request.method == "POST":
        try:
            duration = int(request.form["duration"])
            slots = int(request.form["slots"])
        except (ValueError, KeyError):
            flash("Duration and Slots must be whole numbers.", "danger")
            return render_template("admin/edit_trek.html", trek=trek, staff_list=staff_list)

        trek.name = request.form["name"]
        trek.location = request.form["location"]
        trek.difficulty = request.form["difficulty"]
        trek.duration = duration
        trek.slots = slots
        trek.status = request.form["status"]
        trek.start_date = request.form.get("start_date")
        trek.end_date = request.form.get("end_date")
        trek.staff_id = request.form.get("staff_id") or None
        trek.description = request.form.get("description")

        db.session.commit()

        return redirect("/admin/treks")

    return render_template("admin/edit_trek.html", trek=trek, staff_list=staff_list)


@admin.route("/admin/delete_trek/<int:id>")
def delete_trek(id):

    if session.get("role") != "Admin":
        return redirect("/login")

    trek = Trek.query.get_or_404(id)

    db.session.delete(trek)

    db.session.commit()

    return redirect("/admin/treks")


@admin.route("/admin/staff")
def staff():
    if session.get("role") != "Admin":
        return redirect("/login")

    keyword = request.args.get("keyword", "").strip()

    query = User.query.filter_by(role="Staff")

    if keyword:
        query = query.filter(
            or_(
                User.name.contains(keyword),
                User.email.contains(keyword),
                cast(User.id, String).contains(keyword),
            )
        )

    staff = query.all()

    return render_template("admin/staff.html", staff=staff, keyword=keyword)


@admin.route("/admin/approve/<int:id>")
def approve_staff(id):

    if session.get("role") != "Admin":
        return redirect("/login")

    selected_user = User.query.get_or_404(id)

    selected_user.approved = True

    selected_user.blacklisted = False

    db.session.commit()

    if selected_user.role == "Staff":
        return redirect("/admin/staff")
    else:
        return redirect("/admin/users")


@admin.route("/admin/blacklist/<int:id>")
def blacklist(id):

    if session.get("role") != "Admin":
        return redirect("/login")

    selected_user = User.query.get_or_404(id)

    selected_user.blacklisted = True

    selected_user.approved = False

    db.session.commit()

    if selected_user.role == "Staff":
        return redirect("/admin/staff")
    else:
        return redirect("/admin/users")


@admin.route("/admin/users")
def users():

    if session.get("role") != "Admin":
        return redirect("/login")

    keyword = request.args.get("keyword", "").strip()
    query = User.query.filter_by(role="User")
    if keyword:
        query = query.filter(
            or_(
                User.name.contains(keyword),
                User.email.contains(keyword),
                cast(User.id, String).contains(keyword),
            )
        )
    users = query.all()
    return render_template("admin/users.html", users=users, keyword=keyword)



@admin.route("/admin/bookings")
def bookings():

    if session.get("role") != "Admin":
        return redirect("/login")

    keyword = request.args.get("keyword", "").strip()
    query = Booking.query
    if keyword:
        query = query.filter(
            or_(
                cast(Booking.id, String).contains(keyword),
                Booking.status.contains(keyword),
                Booking.payment_status.contains(keyword),
                Booking.user.has(User.name.contains(keyword)),
                Booking.trek.has(Trek.name.contains(keyword)),
            )
        )
    bookings = query.order_by(Booking.booking_date.desc()).all()
    return render_template("admin/bookings.html", bookings=bookings, keyword=keyword)


@admin.route("/admin/assign_staff/<int:trek_id>", methods=["GET", "POST"])
def assign_staff(trek_id):

    if session.get("role") != "Admin":          
        return redirect("/login")
    

    trek = Trek.query.get_or_404(trek_id)
    staff_list = User.query.filter_by(role="Staff", approved=True).all()

    if request.method == "POST":
        selected = request.form.get("staff_id") or None
        trek.staff_id = int(selected) if selected else None
        db.session.commit()
        return redirect("/admin/treks")

    return render_template("admin/assign_staff.html", trek=trek, staff_list=staff_list)


@admin.route("/admin/profile", methods=["GET", "POST"])
def profile():

    if session.get("role") != "Admin":
        return redirect("/login")

    admin = User.query.get_or_404(session["user_id"])

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        new_password = request.form.get("new_password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        
        existing_user = User.query.filter(
            User.email == email,
            User.id != admin.id
        ).first()

        if existing_user:
            flash("Email already exists.", "danger")
            return render_template("admin/profile.html", admin=admin)

        
        admin.name = name
        admin.email = email

        
        if new_password:

            if new_password != confirm_password:
                flash("Passwords do not match.", "danger")
                return render_template("admin/profile.html", admin=admin)

            admin.password = generate_password_hash(new_password)

        db.session.commit()

        flash("Profile updated successfully.", "success")

        return redirect("/admin/profile")

    return render_template(
        "admin/profile.html",
        admin=admin,
    )