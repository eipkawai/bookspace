import random

from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from database.db import get_db_connection

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # Validasi input: kumpulkan semua pesan error ke dalam list
        errors = []
        if full_name == "" or username == "" or email == "" or password == "":
            errors.append("All fields are required.")
        if "@" not in email:
            errors.append("Invalid email format.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        # Cek apakah username atau email sudah dipakai
        if not errors:
            conn = get_db_connection()
            existing = conn.execute(
                "SELECT id FROM users WHERE username = ? OR email = ?",
                (username, email),
            ).fetchone()
            if existing:
                errors.append("Username or email is already registered.")
            else:
                verification_code = str(random.randint(100000, 999999))
                conn.execute(
                    "INSERT INTO users (username, email, password_hash, full_name, verification_code) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (username, email, generate_password_hash(password), full_name, verification_code),
                )
                conn.commit()
            conn.close()

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("auth/register.html", form=request.form)

        flash("Registration successful. Please sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identifier = request.form["identifier"].strip()
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (identifier, identifier.lower()),
        ).fetchone()
        conn.close()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Incorrect username/email or password.", "danger")
            return render_template("auth/login.html")

        # Simpan identitas pengguna di session sebagai tanda sudah login
        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("Welcome, " + user["full_name"] + "!", "success")
        return redirect(url_for("home"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have signed out.", "info")
    return redirect(url_for("home"))