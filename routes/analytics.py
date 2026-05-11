from flask import Blueprint, jsonify
from flask_login import login_required, current_user
import pandas as pd
import numpy as np
from models.task import Task

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/summary", methods=["GET"])
@login_required
def get_summary():
    """
    Compute task analytics for the logged-in user using Pandas and NumPy.
    Returns total, completed, pending, in-progress counts and completion percentage.
    """
    tasks = Task.query.filter_by(user_id=current_user.id).all()

    if not tasks:
        return jsonify({
            "total_tasks": 0,
            "completed_tasks": 0,
            "pending_tasks": 0,
            "in_progress_tasks": 0,
            "completion_percentage": 0.0,
            "priority_breakdown": {"low": 0, "medium": 0, "high": 0},
            "average_tasks_per_priority": 0.0
        }), 200

    # Build a DataFrame from task records
    records = [t.to_dict() for t in tasks]
    df = pd.DataFrame(records)

    # Core counts using Pandas value_counts
    status_counts = df["status"].value_counts()
    priority_counts = df["priority"].value_counts()

    total = int(len(df))
    completed = int(status_counts.get("completed", 0))
    pending = int(status_counts.get("pending", 0))
    in_progress = int(status_counts.get("in_progress", 0))

    # Completion percentage using NumPy for the division
    completion_pct = float(np.round((completed / total) * 100, 2)) if total > 0 else 0.0

    # Priority breakdown
    priority_breakdown = {
        "low": int(priority_counts.get("low", 0)),
        "medium": int(priority_counts.get("medium", 0)),
        "high": int(priority_counts.get("high", 0))
    }

    # Average tasks per priority level (NumPy mean)
    priority_values = np.array(list(priority_breakdown.values()))
    avg_per_priority = float(np.round(np.mean(priority_values), 2))

    return jsonify({
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "in_progress_tasks": in_progress,
        "completion_percentage": completion_pct,
        "priority_breakdown": priority_breakdown,
        "average_tasks_per_priority": avg_per_priority
    }), 200
