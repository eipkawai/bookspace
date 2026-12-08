from flask import Blueprint, flash, redirect, render_template, session, url_for

from database.db import get_db_connection
from helpers import login_required

my_requests_bp = Blueprint("my_requests", __name__, url_prefix="/my-requests")


@my_requests_bp.route("/")
@login_required
def list_requests():
    conn = get_db_connection()
    items = conn.execute(
        "SELECT transactions.*, books.title AS book_title, "
        "users.username AS owner_name "
        "FROM transactions "
        "JOIN books ON transactions.book_id = books.id "
        "JOIN users ON transactions.owner_id = users.id "
        "WHERE transactions.borrower_id = ? "
        "ORDER BY transactions.created_at DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    return render_template("my_requests/list.html", items=items)


@my_requests_bp.route("/<int:transaction_id>/cancel", methods=["POST"])
@login_required
def cancel(transaction_id):
    conn = get_db_connection()

    # Hanya peminjam yang bersangkutan yang boleh membatalkan,
    # dan hanya saat status masih pending atau approved
    transaction = conn.execute(
        "SELECT * FROM transactions "
        "WHERE id = ? AND borrower_id = ? AND status IN ('pending', 'approved')",
        (transaction_id, session["user_id"]),
    ).fetchone()

    if transaction is None:
        conn.close()
        flash("Request not found or can no longer be cancelled.", "danger")
        return redirect(url_for("my_requests.list_requests"))

    conn.execute(
        "UPDATE transactions SET status = 'cancelled', cancel_reason = ? WHERE id = ?",
        ("Cancelled by borrower", transaction_id),
    )

    # Kalau sudah disetujui, buku sudah ditandai borrowed oleh Owner,
    # jadi harus dikembalikan menjadi available
    if transaction["status"] == "approved":
        conn.execute(
            "UPDATE books SET status = 'available' WHERE id = ?",
            (transaction["book_id"],),
        )

    conn.commit()
    conn.close()

    flash("Request cancelled.", "info")
    return redirect(url_for("my_requests.list_requests"))