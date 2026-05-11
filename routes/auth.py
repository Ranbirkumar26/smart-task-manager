from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("tasks.dashboard"))

    if request.method == "POST":
        # Support both JSON (API) and form submissions
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        username = data.get("username", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        # Basic validation
        if not username or not email or not password:
            error = "All fields are required."
            if request.is_json:
                return jsonify({"error": error}), 400
            flash(error, "danger")
            return render_template("register.html")

        if len(password) < 6:
            error = "Password must be at least 6 characters."
            if request.is_json:
                return jsonify({"error": error}), 400
            flash(error, "danger")
            return render_template("register.html")

        if User.query.filter_by(username=username).first():
            error = "Username already taken."
            if request.is_json:
                return jsonify({"error": error}), 409
            flash(error, "danger")
            return render_template("register.html")

        if User.query.filter_by(email=email).first():
            error = "Email already registered."
            if request.is_json:
                return jsonify({"error": error}), 409
            flash(error, "danger")
            return render_template("register.html")

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        if request.is_json:
            return jsonify({"message": "Registration successful.", "user": user.to_dict()}), 201

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("tasks.dashboard"))

    if request.method == "POST":
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            if request.is_json:
                return jsonify({"message": "Login successful.", "user": user.to_dict()}), 200
            return redirect(url_for("tasks.dashboard"))

        error = "Invalid email or password."
        if request.is_json:
            return jsonify({"error": error}), 401
        flash(error, "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    if request.is_json:
        return jsonify({"message": "Logged out successfully."}), 200
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
