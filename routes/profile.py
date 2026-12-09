import random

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

def make_code():
    """Membuat kode verifikasi 6 digit (simulasi, tanpa server email)."""
    return str(random.randint(100000, 999999))


@profile_bp.route("/")
@login_required
def view_profile():
    conn = get_db_connection()
    user = get_current_user(conn)
    book_count = conn.execute(
        "SELECT COUNT(*) AS total FROM books WHERE owner_id = ?",
        (session["user_id"],),
    ).fetchone()["total"]

    reviews = conn.execute(
        """SELECT r.rating, r.comment, u.full_name AS reviewer_name, b.title AS book_title
           FROM reviews r
           JOIN users u ON r.reviewer_id = u.id
           LEFT JOIN transactions t ON r.transaction_id = t.id
           LEFT JOIN books b ON t.book_id = b.id
           WHERE r.reviewee_id = ?
           ORDER BY r.id DESC""",
        (session["user_id"],),
    ).fetchall()

    avg_rating = (
        round(sum(r["rating"] for r in reviews) / len(reviews), 1)
        if reviews else None
    )
    conn.close()

    if user is None:
        session.clear()
        flash("Account not found. Please sign in again.", "warning")
        return redirect(url_for("auth.login"))

    return render_template(
        "profile/view.html",
        user=user,
        book_count=book_count,
        reviews=reviews,
        avg_rating=avg_rating,
    )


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

@profile_bp.route("/verify", methods=["GET", "POST"])
@login_required
def verify_email():
    conn = get_db_connection()
    user = get_current_user(conn)
 
    if user["is_verified"]:
        conn.close()
        flash("Your email is already verified.", "info")
        return redirect(url_for("profile.view_profile"))
 
    # Akun lama (dibuat sebelum fitur ini) belum punya kode, jadi dibuatkan
    if user["verification_code"] is None:
        conn.execute(
            "UPDATE users SET verification_code = ? WHERE id = ?",
            (make_code(), user["id"]),
        )
        conn.commit()
        user = get_current_user(conn)
 
    if request.method == "POST":
        code = request.form["code"].strip()
        if code == user["verification_code"]:
            conn.execute(
                "UPDATE users SET is_verified = 1, verification_code = NULL "
                "WHERE id = ?",
                (user["id"],),
            )
            conn.commit()
            conn.close()
            flash("Email verified. Thank you!", "success")
            return redirect(url_for("profile.view_profile"))
 
        conn.close()
        flash("Invalid verification code.", "danger")
        return redirect(url_for("profile.verify_email"))
 
    # Mode simulasi: kode juga dicetak di terminal seolah-olah "dikirim"
    print("Verification code for", user["email"], "is", user["verification_code"])
    conn.close()
    return render_template("profile/verify.html", user=user)
 
 
@profile_bp.route("/verify/resend", methods=["POST"])
@login_required
def resend_code():
    conn = get_db_connection()
    conn.execute(
        "UPDATE users SET verification_code = ? WHERE id = ? AND is_verified = 0",
        (make_code(), session["user_id"]),
    )
    conn.commit()
    conn.close()
    flash("A new verification code has been generated.", "info")
    return redirect(url_for("profile.verify_email"))

