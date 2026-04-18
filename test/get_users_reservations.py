import models
from app import app

# with app.app_context():
#     models.db.drop_all()
#     models.db.create_all()

with app.app_context():
    users = models.User.query.all()
    for u in users:
        print(u.name, u.email)

with app.app_context():
    reservations = models.Reservation.query.all()
    for r in reservations:
        print(r.date, r.time, r.user_id)