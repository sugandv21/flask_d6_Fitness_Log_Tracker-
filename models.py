from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    # 255 is safe for bcrypt hash length
    password = db.Column(db.String(255), nullable=False)

    workouts = db.relationship("Workout", backref="author", lazy=True, cascade="all, delete-orphan")

class Workout(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    workout_type = db.Column(db.String(80), nullable=False)   # e.g., Running, Steps, Yoga
    duration     = db.Column(db.String(40), nullable=False)   # e.g., "45 mins" or "10,000 steps"
    user_id      = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
