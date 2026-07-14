from flask import Blueprint

from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

from flask import render_template
from flask import request
from flask import redirect
from flask import url_for
from flask import flash

from database import db
from models import User

from flask import session

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        user = User.query.filter_by(email=email).first()

        if user:
            flash("Email already exists", "danger")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)

        approved = False

        if role == "User":
            approved = True

        new_user = User(
            name=name,
            email=email,
            password=hashed_password,
            role=role,
            approved=approved,
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user is None:
            flash("Invalid Email", "danger")
            return render_template("login.html")

        if not check_password_hash(user.password, password):
            flash("Wrong Password", "danger")
            return render_template("login.html")

        if user.blacklisted:
            flash("Account blacklisted", "danger")
            return render_template("login.html")

        if user.role == "Staff" and not user.approved:
            flash("Waiting for Admin Approval", "danger")
            return render_template("login.html")

        session["user_id"] = user.id
        session["role"] = user.role

        if user.role == "Admin":
            return redirect("/admin")

        elif user.role == "Staff":
            return redirect("/staff")

        else:
            return redirect("/user")

    return render_template("login.html")


@auth.route("/logout")
def logout():

    session.clear()

    return redirect("/login")
