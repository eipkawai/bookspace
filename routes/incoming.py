from flask import Blueprint, flash, redirect, render_template, session, url_for

from database.db import get_db_connection
from helpers import login_required

incoming_bp = Blueprint("incoming", __name__, url_prefix="/incoming")


def is_transaction_paid(row):
    """Mengembalikan True jika transaksi gratis atau sudah dibayar."""
    if row["total_price"] == 0:
        return True
    keys = row.keys()
    if "payment_status" in keys:
        return row["payment_status"] == "paid"
    if "is_paid" in keys:
        return bool(row["is_paid"])
    if "payment_method" in keys:
        return bool(row["payment_method"])
    return False


@incoming_bp.route("/")
@login_required
def list_requests():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT transactions.*, books.title AS book_title, "
        "users.username AS borrower_name "
        "FROM transactions "
        "JOIN books ON transactions.book_id = books.id "
        "JOIN users ON transactions.borrower_id = users.id "
        "WHERE transactions.owner_id = ? "
        "ORDER BY transactions.created_at DESC",
        (session["user_id"],),
    ).fetchall()

    pending_extensions = conn.execute(
        "SELECT e.*, t.id AS transaction_id, t.duration_weeks, "
        "b.title AS book_title, u.username AS borrower_name "
        "FROM extensions e "
        "JOIN transactions t ON e.transaction_id = t.id "
        "JOIN books b ON t.book_id = b.id "
        "JOIN users u ON t.borrower_id = u.id "
        "WHERE t.owner_id = ? AND e.status = 'pending' "
        "ORDER BY e.created_at DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()

    pending = [row for row in rows if row["status"] == "pending"]
    handled = [row for row in rows if row["status"] != "pending"]
    paid_ids = {row["id"] for row in rows if is_transaction_paid(row)}

    return render_template(
        "incoming/requests.html",
        pending=pending,
        handled=handled,
        pending_extensions=pending_extensions,
        paid_ids=paid_ids,
    )


def get_pending_request(conn, transaction_id):
    """Mengambil permintaan hanya jika milik pemilik yang login dan masih pending."""
    return conn.execute(
        "SELECT * FROM transactions "
        "WHERE id = ? AND owner_id = ? AND status = 'pending'",
        (transaction_id, session["user_id"]),
    ).fetchone()


@incoming_bp.route("/<int:transaction_id>/approve", methods=["POST"])
@login_required
def approve(transaction_id):
    conn = get_db_connection()
    transaction = get_pending_request(conn, transaction_id)
    if transaction is None:
        conn.close()
        flash("Request not found or already handled.", "danger")
        return redirect(url_for("incoming.list_requests"))

    book = conn.execute(
        "SELECT status FROM books WHERE id = ?", (transaction["book_id"],)
    ).fetchone()
    if book["status"] != "available":
        conn.close()
        flash("This book is no longer available.", "danger")
        return redirect(url_for("incoming.list_requests"))

    conn.execute(
        "UPDATE transactions SET status = 'approved' WHERE id = ?",
        (transaction_id,),
    )
    conn.execute(
        "UPDATE books SET status = 'borrowed' WHERE id = ?",
        (transaction["book_id"],),
    )
    conn.execute(
        "UPDATE transactions SET status = 'rejected' "
        "WHERE book_id = ? AND status = 'pending' AND id <> ?",
        (transaction["book_id"], transaction_id),
    )
    conn.commit()
    conn.close()

    flash("Request approved. The book is now marked as borrowed.", "success")
    return redirect(url_for("incoming.list_requests"))


@incoming_bp.route("/<int:transaction_id>/reject", methods=["POST"])
@login_required
def reject(transaction_id):
    conn = get_db_connection()
    transaction = get_pending_request(conn, transaction_id)
    if transaction is None:
        conn.close()
        flash("Request not found or already handled.", "danger")
        return redirect(url_for("incoming.list_requests"))

    conn.execute(
        "UPDATE transactions SET status = 'rejected' WHERE id = ?",
        (transaction_id,),
    )
    conn.commit()
    conn.close()

    flash("Request rejected.", "info")
    return redirect(url_for("incoming.list_requests"))


@incoming_bp.route("/<int:transaction_id>/handover", methods=["POST"])
@login_required
def confirm_handover(transaction_id):
    conn = get_db_connection()
    transaction = conn.execute(
        "SELECT * FROM transactions "
        "WHERE id = ? AND owner_id = ? AND status = 'approved'",
        (transaction_id, session["user_id"]),
    ).fetchone()
    if transaction is None:
        conn.close()
        flash("Transaction not found or not ready for handover.", "danger")
        return redirect(url_for("incoming.list_requests"))

    if not is_transaction_paid(transaction):
        conn.close()
        flash("Cannot confirm handover yet. The borrower must complete payment first.", "danger")
        return redirect(url_for("incoming.list_requests"))

    conn.execute(
        "UPDATE transactions SET status = 'ongoing' WHERE id = ?",
        (transaction_id,),
    )
    conn.commit()
    conn.close()
    flash("Book handover confirmed. Borrowing is now ongoing.", "success")
    return redirect(url_for("incoming.list_requests"))


@incoming_bp.route("/<int:transaction_id>/return", methods=["POST"])
@login_required
def confirm_return(transaction_id):
    conn = get_db_connection()
    transaction = conn.execute(
        "SELECT * FROM transactions "
        "WHERE id = ? AND owner_id = ? AND status = 'ongoing'",
        (transaction_id, session["user_id"]),
    ).fetchone()
    if transaction is None:
        conn.close()
        flash("Transaction not found or not currently ongoing.", "danger")
        return redirect(url_for("incoming.list_requests"))

    conn.execute(
        "UPDATE transactions SET status = 'completed' WHERE id = ?",
        (transaction_id,),
    )
    conn.execute(
        "UPDATE books SET status = 'available' WHERE id = ?",
        (transaction["book_id"],),
    )
    conn.commit()
    conn.close()
    flash("Book return confirmed! The book is available again.", "success")
    return redirect(url_for("incoming.list_requests"))


@incoming_bp.route("/extensions/<int:extension_id>/approve", methods=["POST"])
@login_required
def approve_extension(extension_id):
    conn = get_db_connection()
    ext = conn.execute(
        "SELECT e.*, t.owner_id, t.id AS transaction_id "
        "FROM extensions e "
        "JOIN transactions t ON e.transaction_id = t.id "
        "WHERE e.id = ? AND t.owner_id = ? AND e.status = 'pending'",
        (extension_id, session["user_id"]),
    ).fetchone()

    if ext is None:
        conn.close()
        flash("Extension request not found or already handled.", "danger")
        return redirect(url_for("incoming.list_requests"))

    conn.execute(
        "UPDATE extensions SET status = 'approved' WHERE id = ?",
        (extension_id,),
    )
    conn.execute(
        "UPDATE transactions "
        "SET duration_weeks = duration_weeks + ?, total_price = total_price + ? "
        "WHERE id = ?",
        (ext["extra_weeks"], ext["extra_price"], ext["transaction_id"]),
    )
    conn.commit()
    conn.close()
    flash("Extension approved! Duration and total price updated.", "success")
    return redirect(url_for("incoming.list_requests"))


@incoming_bp.route("/extensions/<int:extension_id>/reject", methods=["POST"])
@login_required
def reject_extension(extension_id):
    conn = get_db_connection()
    ext = conn.execute(
        "SELECT e.* FROM extensions e "
        "JOIN transactions t ON e.transaction_id = t.id "
        "WHERE e.id = ? AND t.owner_id = ? AND e.status = 'pending'",
        (extension_id, session["user_id"]),
    ).fetchone()

    if ext is None:
        conn.close()
        flash("Extension request not found or already handled.", "danger")
        return redirect(url_for("incoming.list_requests"))

    conn.execute(
        "UPDATE extensions SET status = 'rejected' WHERE id = ?",
        (extension_id,),
    )
    conn.commit()
    conn.close()
    flash("Extension request rejected.", "info")
    return redirect(url_for("incoming.list_requests"))