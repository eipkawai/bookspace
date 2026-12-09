from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from database.db import get_db_connection
from helpers import login_required

bookmarks_bp = Blueprint("bookmarks", __name__, url_prefix="/bookmarks")


@bookmarks_bp.route("/")
@login_required
def list_bookmarks():
    conn = get_db_connection()
    items = conn.execute(
        "SELECT b.*, books.title, books.author, books.category "
        "FROM bookmarks b "
        "JOIN books ON b.book_id = books.id "
        "WHERE b.user_id = ? "
        "ORDER BY b.updated_at DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    reading = [i for i in items if i["status"] == "reading"]
    completed = [i for i in items if i["status"] == "completed"]
    return render_template("bookmarks/list.html", reading=reading, completed=completed)


@bookmarks_bp.route("/add/<int:book_id>", methods=["POST"])
@login_required
def add_bookmark(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT id FROM books WHERE id = ?", (book_id,)).fetchone()
    if book is None:
        conn.close()
        flash("Book not found.", "danger")
        return redirect(url_for("renter.catalog"))

    existing = conn.execute(
        "SELECT id FROM bookmarks WHERE user_id = ? AND book_id = ?",
        (session["user_id"], book_id),
    ).fetchone()
    if existing:
        conn.close()
        flash("This book is already in your Reading list.", "info")
        return redirect(url_for("bookmarks.list_bookmarks"))

    tx = conn.execute(
        "SELECT id FROM transactions "
        "WHERE book_id = ? AND borrower_id = ? "
        "AND status IN ('approved', 'ongoing', 'returned', 'completed') "
        "ORDER BY created_at DESC LIMIT 1",
        (book_id, session["user_id"]),
    ).fetchone()

    conn.execute(
        "INSERT INTO bookmarks (user_id, book_id, transaction_id, current_page, status) "
        "VALUES (?, ?, ?, 0, 'reading')",
        (session["user_id"], book_id, tx["id"] if tx else None),
    )
    conn.commit()
    conn.close()
    flash("Book added to your Reading bookmarks!", "success")
    return redirect(url_for("bookmarks.list_bookmarks"))


@bookmarks_bp.route("/<int:bookmark_id>/update", methods=["POST"])
@login_required
def update_progress(bookmark_id):
    try:
        page = int(request.form.get("current_page", 0))
        if page < 0:
            page = 0
    except ValueError:
        page = 0

    conn = get_db_connection()
    conn.execute(
        "UPDATE bookmarks SET current_page = ?, updated_at = CURRENT_TIMESTAMP "
        "WHERE id = ? AND user_id = ?",
        (page, bookmark_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    flash(f"Reading progress updated to page {page}.", "success")
    return redirect(url_for("bookmarks.list_bookmarks"))


@bookmarks_bp.route("/<int:bookmark_id>/complete", methods=["POST"])
@login_required
def complete_reading(bookmark_id):
    try:
        rating = int(request.form.get("rating", 5))
    except ValueError:
        rating = 5
    if rating < 1 or rating > 5:
        flash("Rating must be between 1 and 5.", "danger")
        return redirect(url_for("bookmarks.list_bookmarks"))

    review_text = request.form.get("review", "").strip()
    conn = get_db_connection()
    conn.execute(
        "UPDATE bookmarks "
        "SET status = 'completed', rating = ?, review = ?, updated_at = CURRENT_TIMESTAMP "
        "WHERE id = ? AND user_id = ?",
        (rating, review_text, bookmark_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    flash("Marked as finished! Your book rating and review have been saved.", "success")
    return redirect(url_for("bookmarks.list_bookmarks"))


@bookmarks_bp.route("/book/<int:book_id>")
def book_reviews(book_id):
    conn = get_db_connection()
    book = conn.execute(
        "SELECT books.*, users.username AS owner_name "
        "FROM books JOIN users ON books.owner_id = users.id "
        "WHERE books.id = ?",
        (book_id,),
    ).fetchone()
    if book is None:
        conn.close()
        flash("Book not found.", "danger")
        return redirect(url_for("renter.catalog"))

    stats = conn.execute(
        "SELECT COUNT(*) AS total, AVG(rating) AS average "
        "FROM bookmarks WHERE book_id = ? AND status = 'completed' AND rating IS NOT NULL",
        (book_id,),
    ).fetchone()
    reviews = conn.execute(
        "SELECT b.rating, b.review, b.current_page, b.updated_at, users.username "
        "FROM bookmarks b JOIN users ON b.user_id = users.id "
        "WHERE b.book_id = ? AND b.status = 'completed' AND b.rating IS NOT NULL "
        "ORDER BY b.updated_at DESC",
        (book_id,),
    ).fetchall()
    conn.close()
    return render_template(
        "bookmarks/book_reviews.html",
        book=book,
        stats=stats,
        reviews=reviews,
    )
