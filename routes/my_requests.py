from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from database.db import get_db_connection
from helpers import login_required

my_requests_bp = Blueprint("my_requests", __name__, url_prefix="/my-requests")

PAYMENT_METHODS = [
    "QRIS",
    "Bank Transfer",
    "E-Wallet (GoPay / OVO / DANA)",
    "Cash on Handover",
]


def fetch_borrower_transactions(conn, user_id):
    return conn.execute(
        "SELECT t.*, b.title AS book_title, b.price_per_week, "
        "u.username AS owner_name, "
        "(SELECT p.status FROM payments p WHERE p.transaction_id = t.id "
        " ORDER BY p.id DESC LIMIT 1) AS payment_status, "
        "(SELECT p.method FROM payments p WHERE p.transaction_id = t.id "
        " ORDER BY p.id DESC LIMIT 1) AS payment_method, "
        "(SELECT e.status FROM extensions e WHERE e.transaction_id = t.id "
        " ORDER BY e.id DESC LIMIT 1) AS extension_status, "
        "(SELECT e.extra_weeks FROM extensions e WHERE e.transaction_id = t.id "
        " ORDER BY e.id DESC LIMIT 1) AS extension_weeks "
        "FROM transactions t "
        "JOIN books b ON t.book_id = b.id "
        "JOIN users u ON t.owner_id = u.id "
        "WHERE t.borrower_id = ? "
        "ORDER BY t.created_at DESC",
        (user_id,),
    ).fetchall()


@my_requests_bp.route("/")
@login_required
def list_requests():
    conn = get_db_connection()
    rows = fetch_borrower_transactions(conn, session["user_id"])
    conn.close()

    active_items = [r for r in rows if r["status"] in ("pending", "approved", "ongoing")]
    history_items = [r for r in rows if r["status"] not in ("pending", "approved", "ongoing")]

    return render_template(
        "my_requests/list.html",
        active_items=active_items,
        history_items=history_items,
        active_tab="active",
    )


@my_requests_bp.route("/history")
@login_required
def history():
    conn = get_db_connection()
    rows = fetch_borrower_transactions(conn, session["user_id"])
    conn.close()

    active_items = [r for r in rows if r["status"] in ("pending", "approved", "ongoing")]
    history_items = [r for r in rows if r["status"] not in ("pending", "approved", "ongoing")]

    return render_template(
        "my_requests/list.html",
        active_items=active_items,
        history_items=history_items,
        active_tab="history",
    )


@my_requests_bp.route("/<int:transaction_id>/pay", methods=["GET", "POST"])
@login_required
def pay(transaction_id):
    conn = get_db_connection()
    transaction = conn.execute(
        "SELECT t.*, b.title AS book_title, u.username AS owner_name "
        "FROM transactions t "
        "JOIN books b ON t.book_id = b.id "
        "JOIN users u ON t.owner_id = u.id "
        "WHERE t.id = ? AND t.borrower_id = ? AND t.status IN ('approved', 'ongoing')",
        (transaction_id, session["user_id"]),
    ).fetchone()

    if transaction is None:
        conn.close()
        flash("Transaction not found or not eligible for payment.", "danger")
        return redirect(url_for("my_requests.list_requests"))

    existing_paid = conn.execute(
        "SELECT * FROM payments WHERE transaction_id = ? AND status = 'paid'",
        (transaction_id,),
    ).fetchone()

    if existing_paid or transaction["total_price"] == 0:
        conn.close()
        flash("This transaction is already paid or free.", "info")
        return redirect(url_for("my_requests.list_requests"))

    if request.method == "POST":
        method = request.form.get("method", "").strip()
        if method not in PAYMENT_METHODS:
            conn.close()
            flash("Please select a valid payment method.", "danger")
            return redirect(url_for("my_requests.pay", transaction_id=transaction_id))

        conn.execute(
            "INSERT INTO payments (transaction_id, amount, method, status, paid_at) "
            "VALUES (?, ?, ?, 'paid', CURRENT_TIMESTAMP)",
            (transaction_id, transaction["total_price"], method),
        )
        conn.commit()
        conn.close()
        flash(f"Simulated payment via {method} confirmed!", "success")
        return redirect(url_for("my_requests.list_requests"))

    conn.close()
    return render_template(
        "my_requests/pay.html",
        transaction=transaction,
        methods=PAYMENT_METHODS,
    )


@my_requests_bp.route("/<int:transaction_id>/extend", methods=["GET", "POST"])
@login_required
def extend(transaction_id):
    conn = get_db_connection()
    transaction = conn.execute(
        "SELECT t.*, b.title AS book_title, b.price_per_week, u.username AS owner_name "
        "FROM transactions t "
        "JOIN books b ON t.book_id = b.id "
        "JOIN users u ON t.owner_id = u.id "
        "WHERE t.id = ? AND t.borrower_id = ? AND t.status = 'ongoing'",
        (transaction_id, session["user_id"]),
    ).fetchone()

    if transaction is None:
        conn.close()
        flash("Only ongoing loans can be extended.", "danger")
        return redirect(url_for("my_requests.list_requests"))

    pending_ext = conn.execute(
        "SELECT id FROM extensions WHERE transaction_id = ? AND status = 'pending'",
        (transaction_id,),
    ).fetchone()

    if pending_ext:
        conn.close()
        flash("You already have a pending extension request for this book.", "warning")
        return redirect(url_for("my_requests.list_requests"))

    if request.method == "POST":
        try:
            extra_weeks = int(request.form.get("extra_weeks", 0))
        except ValueError:
            extra_weeks = 0

        if extra_weeks < 1 or extra_weeks > 4:
            conn.close()
            flash("Extension duration must be between 1 and 4 weeks.", "danger")
            return redirect(url_for("my_requests.extend", transaction_id=transaction_id))

        extra_price = extra_weeks * transaction["price_per_week"]
        conn.execute(
            "INSERT INTO extensions (transaction_id, extra_weeks, extra_price, status) "
            "VALUES (?, ?, ?, 'pending')",
            (transaction_id, extra_weeks, extra_price),
        )
        conn.commit()
        conn.close()
        flash("Extension request sent! Waiting for owner approval.", "success")
        return redirect(url_for("my_requests.list_requests"))

    conn.close()
    return render_template("my_requests/extend.html", transaction=transaction)


@my_requests_bp.route("/<int:transaction_id>/cancel", methods=["POST"])
@login_required
def cancel(transaction_id):
    conn = get_db_connection()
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

    if transaction["status"] == "approved":
        conn.execute(
            "UPDATE books SET status = 'available' WHERE id = ?",
            (transaction["book_id"],),
        )

    conn.commit()
    conn.close()
    flash("Request cancelled.", "info")
    return redirect(url_for("my_requests.list_requests"))