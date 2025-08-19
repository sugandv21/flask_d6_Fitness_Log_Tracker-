from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Workout
from forms import RegistrationForm, LoginForm, WorkoutForm, UpdateProfileForm

app = Flask(__name__)
app.config["SECRET_KEY"] = "secret-key"  # change in production
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Ensure tables exist on startup (Flask 3.x replacement for before_first_request)
with app.app_context():
    db.create_all()

# ---------------- Routes ----------------

# Show login form at browser load
@app.route("/", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip()).first()
        if user:
            if bcrypt.check_password_hash(user.password, form.password.data):
                login_user(user, remember=False)
                flash("Login successful!", "success")
                return redirect(url_for("dashboard"))
            else:
                flash("Invalid password", "danger")
        else:
            flash("No account found. Please register.", "warning")
            # redirect user to register form automatically
            return redirect(url_for("register"))
    return render_template("login.html", form=form)

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_pw = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
        user = User(username=form.username.data.strip(),
                    email=form.email.data.strip(),
                    password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out", "info")
    return redirect(url_for("login"))

@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    form = WorkoutForm()
    if form.validate_on_submit():
        workout = Workout(
            workout_type=form.workout_type.data.strip(),
            duration=form.duration.data.strip(),
            user_id=current_user.id
        )
        db.session.add(workout)
        db.session.commit()
        # Remember last workout type in session
        session["last_workout"] = workout.workout_type
        flash("Workout logged successfully!", "success")
        return redirect(url_for("history"))
    last = session.get("last_workout")
    return render_template("dashboard.html", form=form, last=last)

@app.route("/history")
@login_required
def history():
    workouts = Workout.query.filter_by(user_id=current_user.id).order_by(Workout.id.desc()).all()
    return render_template("history.html", workouts=workouts)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = UpdateProfileForm()
    if form.validate_on_submit():
        # verify current password
        if bcrypt.check_password_hash(current_user.password, form.current_password.data):
            current_user.username = form.username.data.strip()
            current_user.email = form.email.data.strip()
            if form.new_password.data:
                current_user.password = bcrypt.generate_password_hash(form.new_password.data).decode("utf-8")
            db.session.commit()
            flash("Profile updated!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Current password incorrect", "danger")
    elif request.method == "GET":
        form.username.data = current_user.username
        form.email.data = current_user.email
    return render_template("profile.html", form=form)

if __name__ == "__main__":
    app.run(debug=False)

