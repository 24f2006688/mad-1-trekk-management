from flask import Flask, render_template
from config import Config
from database import db
from models import User
from werkzeug.security import generate_password_hash

from routes.auth import auth
from routes.admin import admin
from routes.staff import staff
from routes.user import user


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(auth)
app.register_blueprint(admin)
app.register_blueprint(staff)
app.register_blueprint(user)

with app.app_context():
    db.create_all()

    admin_user = User.query.filter_by(email="admin@trek.com").first()
    """
    print("Admin user exists:", bool(admin))
    print("Admin user details:", admin)
    print("Admin user type:", type(admin))"""

    if not admin_user:
        admin_user  = User(
            name="Administrator",
            email="admin@trek.com",
            password=generate_password_hash("admin123"),
            role="Admin",
            approved=True,
        )

        db.session.add(admin_user)
        db.session.commit()


@app.route("/")
def index():
    return render_template("index.html")



if __name__ == "__main__":
    app.run(debug=True)