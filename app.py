from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import models
from flask import Flask, render_template, request, redirect, url_for, session
app = Flask(__name__)
app.config["SECRET_KEY"] = "secret123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///restaurant.db"
from datetime import datetime, time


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

    return f"""
    <h2>Welcome, {session['user_name']} 👋</h2>
    
    <a href="/reserve">Make Reservation</a><br><br>
    <a href="/my-reservations">My Reservations</a><br><br>
    <a href="/menu">View Menu</a><br><br>
    <a href="/logout">Logout</a>
    """

@app.route("/reserve", methods=["GET", "POST"])
def reserve():
    if "user_id" not in session:
        return redirect(url_for("login", next="reserve"))

    error = None
    success = None

    if request.method == "POST":
        date = request.form["date"]
        time_str = request.form["time"]

        from datetime import datetime, time as t
        selected_time = datetime.strptime(time_str, "%H:%M").time()

        if t(11, 0) <= selected_time <= t(20, 0):
            reservation = models.Reservation(
                date=date,
                time=time_str,
                user_id=session["user_id"]
            )
            models.db.session.add(reservation)
            models.db.session.commit()
            success = "Reservation successful ✅"
        else:
            error = "Reservations allowed only between 11 AM and 8 PM"

    return render_template("reserve.html", error=error, success=success)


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
    app.run()