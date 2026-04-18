from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import models
from flask import Flask, render_template, request, redirect, url_for, session
app = Flask(__name__)
app.config["SECRET_KEY"] = "secret123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///restaurant.db"
from datetime import datetime, time

# Restaurant configuration
TABLES = [1, 2]  # 6 tables, each seats max 6 people

TIME_SLOTS = [
    "11:00-12:00",
    "12:00-13:00",
    "13:00-14:00"
]

models.db.init_app(app)

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/")
def home():
    return "Restaurant App is running ✅"


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    next_page = request.args.get("next")

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = models.User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.id
            session["user_name"] = user.name

            if next_page:
                return redirect(url_for(next_page))
            return redirect(url_for("dashboard"))

        else:
            error = "Invalid email or password"

    return render_template("login.html", error=error)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        mobile = request.form["mobile"]
        email = request.form["email"]
        password = request.form["password"]

        user = models.User(
            name=name,
            mobile=mobile,
            email=email,
            password=password
        )

        models.db.session.add(user)
        models.db.session.commit()

        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")

@app.route("/reserve", methods=["GET", "POST"])
def reserve():
    if "user_id" not in session:
        return redirect(url_for("login", next="reserve"))

    date = request.form.get("date")
    selected_table = request.form.get("table")
    selected_slot = request.form.get("time_slot")

    availability = {}
    message = None
    no_availability = False

    if date:
        booked = models.Reservation.query.filter_by(date=date).all()
        booked_pairs = {(r.table_number, r.time_slot) for r in booked}

        availability = {
            slot: [
                table for table in TABLES
                if (table, slot) not in booked_pairs
            ]
            for slot in TIME_SLOTS
        }

        # ✅ NEW: check if everything is booked
        if all(len(tables) == 0 for tables in availability.values()):
            no_availability = True

    if request.method == "POST" and selected_table and selected_slot:
        reservation = models.Reservation(
            date=date,
            time_slot=selected_slot,
            table_number=int(selected_table),
            user_id=session["user_id"]
        )
        models.db.session.add(reservation)
        models.db.session.commit()
        message = "Reservation confirmed ✅"

    return render_template(
        "reserve.html",
        availability=availability,
        date=date,
        message=message,
        no_availability=no_availability
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/menu")
def menu():
    return render_template("menu.html")


@app.route("/my-reservations")
def my_reservations():
    if "user_id" not in session:
        return redirect(url_for("login"))

    reservations = models.Reservation.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template(
        "my_reservations.html",
        reservations=reservations
    )

# app.run(debug=True)
if __name__ == "__main__":
    with app.app_context():
        models.db.create_all()
    app.run(debug=True)