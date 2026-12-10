from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from database.db import get_db_connection
from helpers import login_required

chat_bp = Blueprint("chat", __name__, url_prefix="/chat")
CHAT_STATUSES = {"pending", "approved", "ongoing", "returned", "completed"}

def get_participant_transaction(conn, transaction_id):
    return conn.execute(
        """SELECT t.*, b.title AS book_title,
                  borrower.username AS borrower_name,
                  owner.username AS owner_name
                  FROM transactions t
           JOIN books b ON b.id = t.book_id
           JOIN users borrower ON borrower.id = t.borrower_id
           JOIN users owner ON owner.id = t.owner_id
           WHERE t.id = ?
             AND (t.borrower_id = ? OR t.owner_id = ?)""",
        (transaction_id, session["user_id"], session["user_id"]),
    ).fetchone()


@chat_bp.route("/")
@login_required
def conversations():
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT t.id AS transaction_id, t.status, b.title AS book_title,
                  CASE WHEN t.borrower_id = ? THEN owner.username
                       ELSE borrower.username END AS other_user,
                  (SELECT m.body FROM messages m
                   WHERE m.transaction_id = t.id
                   ORDER BY m.id DESC LIMIT 1) AS last_message,
                  (SELECT m.created_at FROM messages m
                   WHERE m.transaction_id = t.id
                   ORDER BY m.id DESC LIMIT 1) AS last_message_at
           FROM transactions t
           JOIN books b ON b.id = t.book_id
           JOIN users borrower ON borrower.id = t.borrower_id
           JOIN users owner ON owner.id = t.owner_id
           WHERE (t.borrower_id = ? OR t.owner_id = ?)
             AND t.status IN ('pending', 'approved', 'ongoing', 'returned', 'completed')
           ORDER BY COALESCE(last_message_at, t.created_at) DESC""",
        (session["user_id"], session["user_id"], session["user_id"]),
    ).fetchall()
    conn.close()
    return render_template("chat/conversations.html", conversations=rows)


@chat_bp.route("/<int:transaction_id>", methods=["GET", "POST"])
@login_required
def room(transaction_id):
    conn = get_db_connection()
    transaction = get_participant_transaction(conn, transaction_id)

    if transaction is None or transaction["status"] not in CHAT_STATUSES:
        conn.close()
        flash("Chat is unavailable for this transaction.", "warning")
        return redirect(url_for("chat.conversations"))

    if request.method == "POST":
        body = request.form.get("body", "").strip()
        if not body or len(body) > 1000:
            conn.close()
            flash("Message must contain 1–1000 characters.", "danger")
            return redirect(url_for("chat.room", transaction_id=transaction_id))

        conn.execute(
            "INSERT INTO messages (transaction_id, sender_id, body) VALUES (?, ?, ?)",
            (transaction_id, session["user_id"], body),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("chat.room", transaction_id=transaction_id))

    conn.execute(
        """UPDATE messages
           SET is_read = 1
           WHERE transaction_id = ? AND sender_id != ? AND is_read = 0""",
        (transaction_id, session["user_id"]),
    )
    conn.commit()

    messages = conn.execute(
        """SELECT m.*, u.username AS sender_name
           FROM messages m
           JOIN users u ON u.id = m.sender_id
           WHERE m.transaction_id = ?
           ORDER BY m.created_at, m.id""",
        (transaction_id,),
    ).fetchall()

    messages = conn.execute(
        """SELECT m.*, u.username AS sender_name
           FROM messages m
           JOIN users u ON u.id = m.sender_id
           WHERE m.transaction_id = ?
           ORDER BY m.created_at, m.id""",
        (transaction_id,),
    ).fetchall()
    conn.close()
    return render_template("chat/room.html",
                           transaction=transaction, messages=messages)

