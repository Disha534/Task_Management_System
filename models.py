from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Employee(db.Model):
    __tablename__ = "employee"

    employee_id = db.Column(db.Integer, primary_key=True)
    employee_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True)
    department = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    tasks = db.relationship(
        "Task",
        backref="employee",
        cascade="all, delete-orphan"
    )

    logins = db.relationship(
        "Login",
        backref="employee"
    )

    def to_dict(self):
        return {
            "employee_id": self.employee_id,
            "employee_name": self.employee_name,
            "email": self.email,
            "department": self.department
        }


class Login(db.Model):
    __tablename__ = "login"

    login_id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.Enum("admin", "manager", "employee", name="role_enum"),
        nullable=False,
        default="employee"
    )

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employee.employee_id")
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Task(db.Model):
    __tablename__ = "task"

    task_id = db.Column(
        db.Integer,
        primary_key=True
    )

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employee.employee_id"),
        nullable=False
    )

    task_title = db.Column(
        db.String(100),
        nullable=False
    )

    completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    assigned_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "employee_id": self.employee_id,
            "employee_name": self.employee.employee_name if self.employee else None,
            "task_title": self.task_title,
            "completed": self.completed,
            "assigned_date": self.assigned_date.isoformat() if self.assigned_date else None
        }