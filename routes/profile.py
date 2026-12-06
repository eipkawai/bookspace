from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)

from database.db import get_db_connection
from helpers import login_required

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


def get_current_user(conn):
    """Mengambil data pengguna yang sedang login dari database."""
    return conn.execute(
        "SELECT * FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()


@profile_bp.route("/")
@login_required
def view_profile():
    conn = get_db_connection()
    user = get_current_user(conn)
    book_count = conn.execute(
        "SELECT COUNT(*) AS total FROM books WHERE owner_id = ?",
        (session["user_id"],),
    ).fetchone()["total"]
    conn.close()

    if user is None:
        session.clear()
        flash("Account not found. Please sign in again.", "warning")
        return redirect(url_for("auth.login"))

    return render_template("profile/view.html", user=user, book_count=book_count)


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    conn = get_db_connection()
    user = get_current_user(conn)

    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        city = request.form["city"].strip()
        bio = request.form["bio"].strip()

        errors = []
        if full_name == "":
            errors.append("Full name is required.")
        if len(full_name) > 60:
            errors.append("Full name must not exceed 60 characters.")
        if len(city) > 40:
            errors.append("City must not exceed 40 characters.")
        if len(bio) > 300:
            errors.append("Bio must not exceed 300 characters.")

        if errors:
            conn.close()
            for error in errors:
                flash(error, "danger")
            form = {"full_name": full_name, "city": city, "bio": bio}
            return render_template("profile/edit.html", form=form)

        # Kolom kosong disimpan sebagai NULL (None di Python)
        conn.execute(
            "UPDATE users SET full_name = ?, city = ?, bio = ? WHERE id = ?",
            (full_name, city or None, bio or None, session["user_id"]),
        )
        conn.commit()
        conn.close()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile.view_profile"))

    conn.close()
    return render_template("profile/edit.html", form=dict(user))