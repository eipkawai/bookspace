from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)

from database.db import get_db_connection
from helpers import login_required

borrow_bp = Blueprint("borrow", __name__)

MAX_WEEKS = 4


def get_book(conn, book_id):
    """Mengambil satu buku beserta username pemiliknya."""
    return conn.execute(
        "SELECT books.*, users.username AS owner_name "
        "FROM books JOIN users ON books.owner_id = users.id "
        "WHERE books.id = ?",
        (book_id,),
    ).fetchone()


def check_can_borrow(conn, book):
    """Mengembalikan pesan error (string) kalau buku tidak boleh dipinjam, atau None."""
    if book is None:
        return "Book not found."
    if book["owner_id"] == session["user_id"]:
        return "You cannot borrow your own book."
    if book["status"] != "available":
        return "This book is currently borrowed."

    active = conn.execute(
        "SELECT id FROM transactions "
        "WHERE book_id = ? AND borrower_id = ? "
        "AND status IN ('pending', 'approved', 'ongoing')",
        (book["id"], session["user_id"]),
    ).fetchone()
    if active:
        return "You already have an active request for this book."
    return None


@borrow_bp.route("/books/<int:book_id>/borrow", methods=["GET", "POST"])
@login_required
def request_borrow(book_id):
    conn = get_db_connection()
    book = get_book(conn, book_id)

    error = check_can_borrow(conn, book)
    if error:
        conn.close()
        flash(error, "danger")
        if book is None:
            return redirect(url_for("renter.catalog"))
        return redirect(url_for("renter.book_detail", book_id=book_id))

    if request.method == "POST":
        try:
            weeks = int(request.form.get("duration_weeks", ""))
        except ValueError:
            weeks = 0

        if weeks < 1 or weeks > MAX_WEEKS:
            conn.close()
            flash(f"Duration must be between 1 and {MAX_WEEKS} weeks.", "danger")
            return redirect(url_for("borrow.request_borrow", book_id=book_id))

        # Total harga dihitung di server, bukan dipercaya dari browser
        total_price = weeks * book["price_per_week"]

        conn.execute(
            "INSERT INTO transactions "
            "(book_id, borrower_id, owner_id, duration_weeks, total_price) "
            "VALUES (?, ?, ?, ?, ?)",
            (book_id, session["user_id"], book["owner_id"], weeks, total_price),
        )
        conn.commit()
        conn.close()
        flash("Request sent. Please wait for the owner's response.", "success")
        return redirect(url_for("renter.book_detail", book_id=book_id))

    conn.close()
    return render_template("borrow/request_form.html", book=book,
                           max_weeks=MAX_WEEKS)