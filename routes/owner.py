from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)

from database.db import get_db_connection
from helpers import login_required

owner_bp = Blueprint("owner", __name__, url_prefix="/owner")

CATEGORIES = ["Fiction", "Non-Fiction", "Academic", "Comics", "Science", "Others"]
CONDITIONS = ["New", "Good", "Fair"]

# Harga sewa per minggu ditentukan sistem. Pemilik hanya memilih dari daftar ini.
PRICE_OPTIONS = [0, 2000, 5000]


def render_book_form(book, mode):
    """Menampilkan form buku (dipakai untuk mode 'add' dan 'edit')."""
    return render_template("owner/book_form.html", book=book,
                           categories=CATEGORIES, conditions=CONDITIONS,
                           price_options=PRICE_OPTIONS, mode=mode)


def read_book_form(form):
    """Membaca dan memvalidasi isian form buku. Mengembalikan (data, errors)."""
    data = {
        "title": form["title"].strip(),
        "author": form["author"].strip(),
        "category": form["category"],
        "condition": form["condition"],
        "description": form["description"].strip(),
        "price_per_week": form["price_per_week"].strip(),
    }

    errors = []
    if data["title"] == "" or data["author"] == "":
        errors.append("Title and author are required.")
    if data["category"] not in CATEGORIES:
        errors.append("Invalid category.")
    if data["condition"] not in CONDITIONS:
        errors.append("Invalid book condition.")

    # Harga harus angka DAN salah satu dari pilihan yang ditentukan sistem
    try:
        price = int(data["price_per_week"])
    except ValueError:
        errors.append("Invalid rental price.")
    else:
        if price in PRICE_OPTIONS:
            data["price_per_week"] = price
        else:
            errors.append("Rental price must be one of the available options.")

    return data, errors


def get_own_book(conn, book_id):
    """Mengambil buku hanya jika milik pengguna yang sedang login."""
    return conn.execute(
        "SELECT * FROM books WHERE id = ? AND owner_id = ?",
        (book_id, session["user_id"]),
    ).fetchone()


@owner_bp.route("/books")
@login_required
def my_books():
    conn = get_db_connection()
    books = conn.execute(
        "SELECT * FROM books WHERE owner_id = ? ORDER BY created_at DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    return render_template("owner/my_books.html", books=books)


@owner_bp.route("/books/add", methods=["GET", "POST"])
@login_required
def add_book():
    if request.method == "POST":
        data, errors = read_book_form(request.form)
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_book_form(data, "add")

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO books (owner_id, title, author, category, description, "
            "condition, price_per_week) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (session["user_id"], data["title"], data["author"], data["category"],
             data["description"], data["condition"], data["price_per_week"]),
        )
        conn.commit()
        conn.close()
        flash("Book added successfully.", "success")
        return redirect(url_for("owner.my_books"))

    return render_book_form({}, "add")


@owner_bp.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    conn = get_db_connection()
    book = get_own_book(conn, book_id)
    if book is None:
        conn.close()
        flash("Book not found or you do not own this book.", "danger")
        return redirect(url_for("owner.my_books"))

    if request.method == "POST":
        data, errors = read_book_form(request.form)
        if errors:
            conn.close()
            for error in errors:
                flash(error, "danger")
            return render_book_form(data, "edit")

        conn.execute(
            "UPDATE books SET title = ?, author = ?, category = ?, "
            "description = ?, condition = ?, price_per_week = ? WHERE id = ?",
            (data["title"], data["author"], data["category"],
             data["description"], data["condition"], data["price_per_week"],
             book_id),
        )
        conn.commit()
        conn.close()
        flash("Book updated successfully.", "success")
        return redirect(url_for("owner.my_books"))

    conn.close()
    return render_book_form(dict(book), "edit")


@owner_bp.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
def delete_book(book_id):
    conn = get_db_connection()
    book = get_own_book(conn, book_id)
    if book is None:
        conn.close()
        flash("Book not found or you do not own this book.", "danger")
        return redirect(url_for("owner.my_books"))

    # Buku yang sudah punya riwayat transaksi tidak boleh dihapus
    used = conn.execute(
        "SELECT COUNT(*) AS total FROM transactions WHERE book_id = ?",
        (book_id,),
    ).fetchone()
    if used["total"] > 0:
        conn.close()
        flash("This book cannot be deleted because it has transaction history.",
              "warning")
        return redirect(url_for("owner.my_books"))

    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    flash("Book deleted successfully.", "success")
    return redirect(url_for("owner.my_books"))

@owner_bp.route("/dashboard")
@login_required
def dashboard():
    conn = get_db_connection()
    user_id = session["user_id"]

    stats = {
        "total_books": conn.execute(
            "SELECT COUNT(*) FROM books WHERE owner_id = ?", (user_id,)
        ).fetchone()[0],
        "available_books": conn.execute(
            "SELECT COUNT(*) FROM books WHERE owner_id = ? AND status = 'available'",
            (user_id,),
        ).fetchone()[0],
        "borrowed_books": conn.execute(
            "SELECT COUNT(*) FROM books WHERE owner_id = ? AND status = 'borrowed'",
            (user_id,),
        ).fetchone()[0],
        "pending_requests": conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE owner_id = ? AND status = 'pending'",
            (user_id,),
        ).fetchone()[0],
        "ongoing_loans": conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE owner_id = ? AND status = 'ongoing'",
            (user_id,),
        ).fetchone()[0],
        "completed_loans": conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE owner_id = ? AND status = 'completed'",
            (user_id,),
        ).fetchone()[0],
        "total_earnings": conn.execute(
            "SELECT COALESCE(SUM(total_price), 0) FROM transactions "
            "WHERE owner_id = ? AND status = 'completed'",
            (user_id,),
        ).fetchone()[0],
    }

    active_loans = conn.execute(
        "SELECT t.*, b.title AS book_title, u.username AS borrower_name, "
        "(SELECT p.status FROM payments p WHERE p.transaction_id = t.id "
        " ORDER BY p.id DESC LIMIT 1) AS payment_status "
        "FROM transactions t "
        "JOIN books b ON t.book_id = b.id "
        "JOIN users u ON t.borrower_id = u.id "
        "WHERE t.owner_id = ? AND t.status IN ('approved', 'ongoing') "
        "ORDER BY t.created_at DESC",
        (user_id,),
    ).fetchall()

    books = conn.execute(
        "SELECT * FROM books WHERE owner_id = ? ORDER BY created_at DESC LIMIT 5",
        (user_id,),
    ).fetchall()

    conn.close()
    return render_template(
        "owner/dashboard.html",
        stats=stats,
        active_loans=active_loans,
        books=books,
    )