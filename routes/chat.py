from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from database.db import get_db_connection
from helpers import login_required
from routes.profile import ensure_community_tables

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
    ensure_community_tables(conn)
    uid = session["user_id"]

    rental_chats = conn.execute(
        """SELECT t.id AS transaction_id, t.status, b.title AS book_title,
                  CASE WHEN t.borrower_id = ? THEN owner.username
                       ELSE borrower.username END AS other_user,
                  (SELECT m.body FROM messages m
                   WHERE m.transaction_id = t.id
                   ORDER BY m.id DESC LIMIT 1) AS last_message,
                  (SELECT m.created_at FROM messages m
                   WHERE m.transaction_id = t.id
                   ORDER BY m.id DESC LIMIT 1) AS last_message_at,
                  (SELECT COUNT(*) FROM messages m
                   WHERE m.transaction_id = t.id
                     AND m.sender_id != ? AND m.is_read = 0) AS unread_count
           FROM transactions t
           JOIN books b ON b.id = t.book_id
           JOIN users borrower ON borrower.id = t.borrower_id
           JOIN users owner ON owner.id = t.owner_id
           WHERE (t.borrower_id = ? OR t.owner_id = ?)
             AND t.status IN ('pending', 'approved', 'ongoing', 'returned', 'completed')
           ORDER BY COALESCE(last_message_at, t.created_at) DESC""",
        (uid, uid, uid, uid),
    ).fetchall()

    friend_chats = conn.execute(
        """SELECT u.id AS friend_id,
                  u.username AS friend_username,
                  u.full_name AS friend_full_name,
                  u.city AS friend_city,
                  (SELECT dm.body FROM direct_messages dm
                   WHERE (dm.sender_id = ? AND dm.receiver_id = u.id)
                      OR (dm.sender_id = u.id AND dm.receiver_id = ?)
                   ORDER BY dm.id DESC LIMIT 1) AS last_message,
                  (SELECT dm.created_at FROM direct_messages dm
                   WHERE (dm.sender_id = ? AND dm.receiver_id = u.id)
                      OR (dm.sender_id = u.id AND dm.receiver_id = ?)
                   ORDER BY dm.id DESC LIMIT 1) AS last_message_at,
                  (SELECT COUNT(*) FROM direct_messages dm
                   WHERE dm.sender_id = u.id AND dm.receiver_id = ? AND dm.is_read = 0) AS unread_count
           FROM friendships f
           JOIN users u ON u.id = CASE
               WHEN f.requester_id = ? THEN f.addressee_id
               ELSE f.requester_id
           END
           WHERE (f.requester_id = ? OR f.addressee_id = ?)
             AND f.status = 'accepted'
           ORDER BY COALESCE(last_message_at, f.created_at) DESC""",
        (uid, uid, uid, uid, uid, uid, uid, uid),
    ).fetchall()

    conn.close()
    return render_template(
        "chat/conversations.html",
        conversations=rental_chats,
        friend_chats=friend_chats,
    )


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
    conn.close()
    return render_template("chat/room.html", transaction=transaction, messages=messages)


@chat_bp.route("/friend/<username>", methods=["GET", "POST"])
@login_required
def dm_room(username):
    conn = get_db_connection()
    ensure_community_tables(conn)

    other_user = conn.execute(
        "SELECT id, username, full_name, city FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if other_user is None or other_user["id"] == session["user_id"]:
        conn.close()
        abort(404)

    friendship = conn.execute(
        """SELECT * FROM friendships
           WHERE ((requester_id = ? AND addressee_id = ?)
               OR (requester_id = ? AND addressee_id = ?))
             AND status = 'accepted'""",
        (session["user_id"], other_user["id"], other_user["id"], session["user_id"]),
    ).fetchone()

    if friendship is None:
        conn.close()
        flash("Add each other as friends first to chat without borrowing.", "warning")
        return redirect(url_for("profile.public_profile", username=username))

    if request.method == "POST":
        body = request.form.get("body", "").strip()
        if not body or len(body) > 1000:
            conn.close()
            flash("Message must contain 1–1000 characters.", "danger")
            return redirect(url_for("chat.dm_room", username=username))

        conn.execute(
            "INSERT INTO direct_messages (sender_id, receiver_id, body) VALUES (?, ?, ?)",
            (session["user_id"], other_user["id"], body),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("chat.dm_room", username=username))

    conn.execute(
        "UPDATE direct_messages SET is_read = 1 WHERE sender_id = ? AND receiver_id = ?",
        (other_user["id"], session["user_id"]),
    )
    conn.commit()

    messages = conn.execute(
        """SELECT dm.*, u.username AS sender_name
           FROM direct_messages dm
           JOIN users u ON dm.sender_id = u.id
           WHERE (dm.sender_id = ? AND dm.receiver_id = ?)
              OR (dm.sender_id = ? AND dm.receiver_id = ?)
           ORDER BY dm.created_at ASC, dm.id ASC""",
        (session["user_id"], other_user["id"], other_user["id"], session["user_id"]),
    ).fetchall()
    conn.close()

    return render_template("chat/dm_room.html", other_user=other_user, messages=messages)