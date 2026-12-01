from flask import Blueprint, abort, render_template, request

from database.db import get_db_connection

renter_bp = Blueprint("renter", __name__)


@renter_bp.route("/books")
def catalog():
    # Data pencarian dan filter dikirim lewat URL (form method GET)
    keyword = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    only_available = request.args.get("available") == "1"

    # Query disusun bertahap: bagian SQL-nya tetap, nilainya lewat tanda ?
    query = (
        "SELECT books.*, users.username AS owner_name "
        "FROM books JOIN users ON books.owner_id = users.id WHERE 1 = 1"
    )
    params = []

    if keyword:
        query += " AND (books.title LIKE ? OR books.author LIKE ?)"
        params.append("%" + keyword + "%")
        params.append("%" + keyword + "%")
    if category:
        query += " AND books.category = ?"
        params.append(category)
    if only_available:
        query += " AND books.status = 'available'"

    query += " ORDER BY books.created_at DESC"

    conn = get_db_connection()
    books = conn.execute(query, params).fetchall()
    categories = conn.execute(
        "SELECT DISTINCT category FROM books "
        "WHERE category IS NOT NULL ORDER BY category"
    ).fetchall()
    conn.close()

    return render_template(
        "renter/catalog.html",
        books=books,
        categories=categories,
        keyword=keyword,
        selected_category=category,
        only_available=only_available,
    )


@renter_bp.route("/books/<int:book_id>")
def book_detail(book_id):
    conn = get_db_connection()
    book = conn.execute(
        "SELECT books.*, users.username AS owner_name, users.city AS owner_city "
        "FROM books JOIN users ON books.owner_id = users.id "
        "WHERE books.id = ?",
        (book_id,),
    ).fetchone()
    conn.close()

    if book is None:
        abort(404)

    return render_template("renter/book_detail.html", book=book)