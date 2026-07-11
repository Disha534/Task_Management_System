"""
Run once after creating the database tables:

    python seed_admin.py

Default credentials:
Username: admin
Password: admin123
"""

import os
from werkzeug.security import generate_password_hash

from app import app
from models import db, Login

# Default admin credentials
ADMIN_USERNAME = os.environ.get("SEED_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("SEED_ADMIN_PASS", "admin123")


with app.app_context():

    # Make sure all tables exist
    db.create_all()

    # Check if admin already exists
    existing = Login.query.filter_by(username=ADMIN_USERNAME).first()

    if existing:
        print(f"Admin user '{ADMIN_USERNAME}' already exists.")
    else:
        admin = Login(
            username=ADMIN_USERNAME,
            password_hash=generate_password_hash(ADMIN_PASSWORD),
            role="admin",
            employee_id=None
        )

        db.session.add(admin)
        db.session.commit()

        print("\n====================================")
        print(" Admin account created successfully!")
        print("====================================")
        print(f"Username : {ADMIN_USERNAME}")
        print(f"Password : {ADMIN_PASSWORD}")
        print("====================================")