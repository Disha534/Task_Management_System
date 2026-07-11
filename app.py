from flask import Flask, request, jsonify, session, render_template
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

from config import Config
from models import db, Employee, Login, Task

app = Flask(__name__)
app.config.from_object(Config)
CORS(app, supports_credentials=True)
db.init_app(app)
with app.app_context():
    db.create_all()

# Allowed task titles, mirrors the dropdown in the wireframe.
# Extend this list (or move it to the DB) as real task types are defined.
TASK_TITLE_OPTIONS = ["task1", "task2", "task3"]


# ------------------------------------------------------------------
# Auth helpers
# ------------------------------------------------------------------
def login_required(roles=None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "login_id" not in session:
                return jsonify({"error": "Not authenticated"}), 401
            if roles and session.get("role") not in roles:
                return jsonify({"error": "Not authorized"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# ------------------------------------------------------------------
# Auth routes
# ------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("Login.html")


@app.route("/dashboard")
@login_required()
def dashboard():
    return render_template("Dashboard.html")

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = Login.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid username or password"}), 401

    session["login_id"] = user.login_id
    session["role"] = user.role
    session["employee_id"] = user.employee_id

    return jsonify({
        "message": "Login successful",
        "role": user.role,
        "employee_id": user.employee_id,
    })


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


@app.route("/api/register", methods=["POST"])
@login_required(roles=["admin", "manager"])
def register():
    """Admin/manager creates a login for an employee."""
    data = request.get_json(force=True)
    username = data.get("username", "").strip()
    password = data.get("password", "")
    role = data.get("role", "employee")
    employee_id = data.get("employee_id")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400
    if Login.query.filter_by(username=username).first():
        return jsonify({"error": "username already exists"}), 409

    new_login = Login(
        username=username,
        password_hash=generate_password_hash(password),
        role=role,
        employee_id=employee_id,
    )
    db.session.add(new_login)
    db.session.commit()
    return jsonify({"message": "User created", "login_id": new_login.login_id}), 201


# ------------------------------------------------------------------
# Employee routes
# ------------------------------------------------------------------
@app.route("/api/employees", methods=["GET"])
@login_required()
def list_employees():
    employees = Employee.query.order_by(Employee.employee_name).all()
    return jsonify([e.to_dict() for e in employees])


@app.route("/api/employees", methods=["POST"])
@login_required(roles=["admin", "manager"])
def create_employee():
    data = request.get_json(force=True)
    name = data.get("employee_name", "").strip()
    if not name:
        return jsonify({"error": "employee_name is required"}), 400

    employee = Employee(
        employee_name=name,
        email=data.get("email"),
        department=data.get("department"),
    )
    db.session.add(employee)
    db.session.commit()
    return jsonify(employee.to_dict()), 201


# ------------------------------------------------------------------
# Task routes  (mirrors the wireframe: task id, employee, title
# dropdown, completed dropdown, submit)
# ------------------------------------------------------------------
@app.route("/api/tasks", methods=["GET"])
@login_required()
def list_tasks():
    query = Task.query
    # Employees only see their own tasks; admins/managers see all.
    if session.get("role") == "employee":
        query = query.filter_by(employee_id=session.get("employee_id"))
    tasks = query.order_by(Task.assigned_date.desc()).all()
    return jsonify([t.to_dict() for t in tasks])


@app.route("/api/tasks", methods=["POST"])
@login_required(roles=["admin", "manager"])
def create_task():
    data = request.get_json(force=True)
    employee_id = data.get("employee_id")
    task_title = data.get("task_title")
    completed = data.get("completed", False)

    if not employee_id or not task_title:
        return jsonify({"error": "employee_id and task_title are required"}), 400
    if task_title not in TASK_TITLE_OPTIONS:
        return jsonify({"error": f"task_title must be one of {TASK_TITLE_OPTIONS}"}), 400
    if not Employee.query.get(employee_id):
        return jsonify({"error": "employee not found"}), 404

    task = Task(employee_id=employee_id, task_title=task_title, completed=bool(completed))
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
@login_required()
def update_task(task_id):
    task = Task.query.get_or_404(task_id)

    # Employees may only update the completed status on their own tasks.
    if session.get("role") == "employee":
        if task.employee_id != session.get("employee_id"):
            return jsonify({"error": "Not authorized"}), 403
        data = request.get_json(force=True)
        if "completed" in data:
            task.completed = bool(data["completed"])
    else:
        data = request.get_json(force=True)
        if "task_title" in data:
            if data["task_title"] not in TASK_TITLE_OPTIONS:
                return jsonify({"error": f"task_title must be one of {TASK_TITLE_OPTIONS}"}), 400
            task.task_title = data["task_title"]
        if "completed" in data:
            task.completed = bool(data["completed"])
        if "employee_id" in data:
            task.employee_id = data["employee_id"]

    db.session.commit()
    return jsonify(task.to_dict())


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@login_required(roles=["admin", "manager"])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"})


@app.route("/api/task-title-options", methods=["GET"])
@login_required()
def task_title_options():
    return jsonify(TASK_TITLE_OPTIONS)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)