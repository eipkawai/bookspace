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
            errors.append("Semua kolom wajib diisi.")
        if "@" not in email:
            errors.append("Format email tidak valid.")
        if len(password) < 6:
            errors.append("Password minimal 6 karakter.")
        if password != confirm_password:
            errors.append("Konfirmasi password tidak cocok.")

        # Cek apakah username atau email sudah dipakai
        if not errors:
            conn = get_db_connection()
            existing = conn.execute(
                "SELECT id FROM users WHERE username = ? OR email = ?",
                (username, email),
            ).fetchone()
            if existing:
                errors.append("Username atau email sudah terdaftar.")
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

        flash("Registrasi berhasil. Silakan login.", "success")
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
            flash("Username/email atau password salah.", "danger")
            return render_template("auth/login.html")

        # Simpan identitas pengguna di session sebagai tanda sudah login
        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("Selamat datang, " + user["full_name"] + "!", "success")
        return redirect(url_for("home"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Kamu sudah logout.", "info")
    return redirect(url_for("home"))