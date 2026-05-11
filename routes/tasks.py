from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from extensions import db, socketio
from models.task import Task

tasks_bp = Blueprint("tasks", __name__)

VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"pending", "in_progress", "completed"}


# ─── Dashboard (HTML) ────────────────────────────────────────────────────────

@tasks_bp.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)


# ─── REST API ─────────────────────────────────────────────────────────────────

@tasks_bp.route("/tasks", methods=["GET"])
@login_required
def get_tasks():
    """Return all tasks for the currently logged-in user."""
    status_filter = request.args.get("status")
    priority_filter = request.args.get("priority")

    query = Task.query.filter_by(user_id=current_user.id)

    if status_filter and status_filter in VALID_STATUSES:
        query = query.filter_by(status=status_filter)

    if priority_filter and priority_filter in VALID_PRIORITIES:
        query = query.filter_by(priority=priority_filter)

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({"tasks": [t.to_dict() for t in tasks], "count": len(tasks)}), 200


@tasks_bp.route("/tasks", methods=["POST"])
@login_required
def add_task():
    """Create a new task."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "Title is required."}), 400

    priority = data.get("priority", "medium").lower()
    status = data.get("status", "pending").lower()

    if priority not in VALID_PRIORITIES:
        return jsonify({"error": f"Priority must be one of: {', '.join(VALID_PRIORITIES)}."}), 400

    if status not in VALID_STATUSES:
        return jsonify({"error": f"Status must be one of: {', '.join(VALID_STATUSES)}."}), 400

    task = Task(
        title=title,
        description=data.get("description", "").strip(),
        priority=priority,
        status=status,
        user_id=current_user.id
    )
    db.session.add(task)
    db.session.commit()

    task_data = task.to_dict()

    # Broadcast real-time update via WebSocket
    socketio.emit("task_created", task_data, room=str(current_user.id))

    return jsonify({"message": "Task created successfully.", "task": task_data}), 201


@tasks_bp.route("/tasks/<int:task_id>", methods=["GET"])
@login_required
def get_task(task_id):
    """Fetch a single task by ID."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({"error": "Task not found."}), 404
    return jsonify({"task": task.to_dict()}), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@login_required
def update_task(task_id):
    """Update an existing task."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({"error": "Task not found."}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Title cannot be empty."}), 400
        task.title = title

    if "description" in data:
        task.description = data["description"].strip()

    if "priority" in data:
        priority = data["priority"].lower()
        if priority not in VALID_PRIORITIES:
            return jsonify({"error": f"Priority must be one of: {', '.join(VALID_PRIORITIES)}."}), 400
        task.priority = priority

    if "status" in data:
        status = data["status"].lower()
        if status not in VALID_STATUSES:
            return jsonify({"error": f"Status must be one of: {', '.join(VALID_STATUSES)}."}), 400
        task.status = status

    db.session.commit()
    task_data = task.to_dict()

    # Broadcast real-time update via WebSocket
    socketio.emit("task_updated", task_data, room=str(current_user.id))

    return jsonify({"message": "Task updated successfully.", "task": task_data}), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def delete_task(task_id):
    """Delete a task."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({"error": "Task not found."}), 404

    task_data = task.to_dict()
    db.session.delete(task)
    db.session.commit()

    # Broadcast real-time update via WebSocket
    socketio.emit("task_deleted", {"id": task_id}, room=str(current_user.id))

    return jsonify({"message": "Task deleted successfully.", "task": task_data}), 200
