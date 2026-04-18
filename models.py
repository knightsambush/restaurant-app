from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    mobile = db.Column(db.String(15))
    email = db.Column(db.String(50))
    password = db.Column(db.String(50))


class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20), nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    table_number = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, nullable=False)