from flask import Flask, render_template
from config import Config
from database import db
from models import User
from werkzeug.security import generate_password_hash
from routes.auth import auth

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(auth)


with app.app_context():
    db.create_all()

    admin = User.query.filter_by(email="admin@trek.com").first()
    """
    print("Admin user exists:", bool(admin))
    print("Admin user details:", admin)
    print("Admin user type:", type(admin))"""

    if not admin:
        admin = User(
            name="Administrator",
            email="admin@trek.com",
            password=generate_password_hash("admin123"),
            role="Admin",
            approved=True,
        )

        db.session.add(admin)
        db.session.commit()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/admin")
def admin():
    return "Admin Dashboard"


@app.route("/staff")
def staff():
    return "Staff Dashboard"


@app.route("/user")
def user():
    return "User Dashboard"


if __name__ == "__main__":
    app.run(debug=True)