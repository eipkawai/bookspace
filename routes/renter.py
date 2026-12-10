from flask import Blueprint, abort, render_template, request

from database.db import get_db_connection

renter_bp = Blueprint("renter", __name__)


def get_book_reader_stamps(conn, book_id):
    """Mengambil jejak pembaca buku beserta catatan ulasan jika tersedia."""
    stamps = conn.execute(
        """SELECT t.id AS transaction_id, t.status, t.duration_weeks, t.created_at,
                  u.id AS borrower_id, u.username AS borrower_name, u.city AS borrower_city
           FROM transactions t
           JOIN users u ON t.borrower_id = u.id
           WHERE t.book_id = ?
             AND t.status IN ('ongoing', 'returned', 'completed')
           ORDER BY t.created_at ASC""",
        (book_id,),
    ).fetchall()

    review_map = {}
    try:
        cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(reviews)").fetchall()
        }
        text_col = next(
            (c for c in ("comment", "body", "review", "content", "note") if c in cols),
            None,
        )
        rating_col = "rating" if "rating" in cols else None

        if "transaction_id" in cols and "reviewer_id" in cols:
            select_parts = ["transaction_id", "reviewer_id"]
            if text_col:
                select_parts.append(f"{text_col} AS note_text")
            if rating_col:
                select_parts.append(f"{rating_col} AS rating_val")

            rev_rows = conn.execute(
                f"SELECT {', '.join(select_parts)} FROM reviews"
            ).fetchall()
            for r in rev_rows:
                review_map[(r["transaction_id"], r["reviewer_id"])] = {
                    "note": r["note_text"] if text_col and r["note_text"] else None,
                    "rating": r["rating_val"] if rating_col and r["rating_val"] else None,
                }
    except Exception:
        review_map = {}

    enriched = []
    for idx, s in enumerate(stamps, start=1):
        rev = review_map.get((s["transaction_id"], s["borrower_id"]), {})
        enriched.append(
            {
                "stamp_no": idx,
                "transaction_id": s["transaction_id"],
                "borrower_id": s["borrower_id"],
                "borrower_name": s["borrower_name"],
                "borrower_city": s["borrower_city"],
                "status": s["status"],
                "duration_weeks": s["duration_weeks"],
                "date": s["created_at"][:10] if s["created_at"] else "",
                "note": rev.get("note"),
                "rating": rev.get("rating"),
            }
        )
    return enriched


@renter_bp.route("/books")
def catalog():
    keyword = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    only_available = request.args.get("available") == "1"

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

    if book is None:
        conn.close()
        abort(404)

    reader_stamps = get_book_reader_stamps(conn, book_id)
    conn.close()

    return render_template(
        "renter/book_detail.html",
        book=book,
        reader_stamps=reader_stamps,
    )


@renter_bp.route("/readers/<username>")
def reader_profile(username):
    conn = get_db_connection()
    reader = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if reader is None:
        conn.close()
        abort(404)

    shelf_books = conn.execute(
        """SELECT books.*, users.username AS owner_name
           FROM books
           JOIN users ON books.owner_id = users.id
           WHERE books.owner_id = ?
           ORDER BY books.created_at DESC""",
        (reader["id"],),
    ).fetchall()

    shared_count = conn.execute(
        """SELECT COUNT(*) AS total FROM transactions
           WHERE owner_id = ? AND status IN ('ongoing', 'returned', 'completed')""",
        (reader["id"],),
    ).fetchone()["total"]

    read_count = conn.execute(
        """SELECT COUNT(*) AS total FROM transactions
           WHERE borrower_id = ? AND status IN ('ongoing', 'returned', 'completed')""",
        (reader["id"],),
    ).fetchone()["total"]

    free_books_count = sum(1 for b in shelf_books if b["price_per_week"] == 0)
    conn.close()

    badges = [{"label": "Community Reader", "color": "yellow"}]
    if free_books_count > 0:
        badges.append({"label": "Generous Librarian", "color": "green"})
    if len(shelf_books) >= 2:
        badges.append({"label": "Shelf Curator", "color": "blue"})
    if read_count >= 1:
        badges.append({"label": "Avid Reader", "color": "pink"})

    joined_date = (
        reader["created_at"][:10]
        if "created_at" in reader.keys() and reader["created_at"]
        else None
    )

    return render_template(
        "renter/reader_profile.html",
        reader=reader,
        shelf_books=shelf_books,
        shared_count=shared_count,
        read_count=read_count,
        badges=badges,
        joined_date=joined_date,
    )