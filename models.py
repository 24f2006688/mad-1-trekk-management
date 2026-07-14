from database import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(255))
    role = db.Column(db.String(20))
    approved = db.Column(db.Boolean, default=False)
    blacklisted = db.Column(db.Boolean, default=False)

    treks = db.relationship("Trek", backref="staff", foreign_keys="Trek.staff_id")
    bookings = db.relationship("Booking", back_populates="user")


class Trek(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    location = db.Column(db.String(100))
    difficulty = db.Column(db.String(30))
    duration = db.Column(db.Integer)
    slots = db.Column(db.Integer)
    status = db.Column(db.String(30))
    start_date = db.Column(db.String(20))
    end_date = db.Column(db.String(20))
    staff_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    description = db.Column(db.Text)

    bookings = db.relationship("Booking", back_populates="trek")


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_date = db.Column(db.String(30))
    status = db.Column(db.String(30))
    payment_status = db.Column(db.String(30))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    trek_id = db.Column(db.Integer, db.ForeignKey("trek.id"))

    user = db.relationship("User", back_populates="bookings")
    trek = db.relationship("Trek", back_populates="bookings")


class StaffProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(20))
    experience = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
