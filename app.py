import os

from flask import Flask, render_template, session

from database.db import get_db_connection, init_db, ensure_message_read_column
from routes.auth import auth_bp
from routes.borrow import borrow_bp
from routes.incoming import incoming_bp
from routes.owner import owner_bp
from routes.profile import profile_bp
from routes.renter import renter_bp
from routes.my_requests import my_requests_bp
from routes.chat import chat_bp
from routes.reviews import reviews_bp
from routes.bookmarks import bookmarks_bp

app = Flask(__name__)

# Kunci untuk menandatangani session. Nilai default,
# tapi bisa diganti lewat environment variable SECRET_KEY.
app.secret_key = os.environ.get("SECRET_KEY", "bookspace-dev-secret-key")

# Buat blueprint tiap modul
app.register_blueprint(auth_bp)
app.register_blueprint(borrow_bp)
app.register_blueprint(incoming_bp)
app.register_blueprint(owner_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(renter_bp)
app.register_blueprint(my_requests_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(reviews_bp)
app.register_blueprint(bookmarks_bp)


@app.route("/")
def home():
    conn = get_db_connection()

    # Empat buku tersedia yang paling baru ditambahkan
    latest_books = conn.execute(
        "SELECT books.*, users.username AS owner_name "
        "FROM books JOIN users ON books.owner_id = users.id "
        "WHERE books.status = 'available' "
        "ORDER BY books.created_at DESC LIMIT 4"
    ).fetchall()

    # Ringkasan angka khusus untuk pengguna yang sudah login
    stats = None
    if "user_id" in session:
        user_id = session["user_id"]
        stats = {
            "active_loans": conn.execute(
                "SELECT COUNT(*) FROM transactions "
                "WHERE borrower_id = ? AND status IN ('approved', 'ongoing')",
                (user_id,),
            ).fetchone()[0],
            "pending_requests": conn.execute(
                "SELECT COUNT(*) FROM transactions "
                "WHERE owner_id = ? AND status = 'pending'",
                (user_id,),
            ).fetchone()[0],
            "my_books": conn.execute(
                "SELECT COUNT(*) FROM books WHERE owner_id = ?", (user_id,)
            ).fetchone()[0],
            "completed": conn.execute(
                "SELECT COUNT(*) FROM transactions "
                "WHERE (borrower_id = ? OR owner_id = ?) AND status = 'completed'",
                (user_id, user_id),
            ).fetchone()[0],
        }

    conn.close()
    return render_template("index.html", latest_books=latest_books, stats=stats)


if __name__ == "__main__":
    init_db()  # membuat database lokal jika belum ada
    app.run(debug=True)

# Panggil sekali saat aplikasi dijalankan agar kolom is_read tersedia
ensure_message_read_column()


@app.context_processor
def inject_nav_notifications():
    user_id = session.get("user_id")
    if not user_id:
        return {"incoming_request_count": 0, "unread_message_count": 0}

    conn = get_db_connection()
    try:
        incoming = conn.execute(
            """SELECT COUNT(*) AS total
               FROM transactions
               WHERE owner_id = ? AND status = 'pending'""",
            (user_id,),
        ).fetchone()

        unread = conn.execute(
            """SELECT COUNT(*) AS total
               FROM messages m
               JOIN transactions t ON t.id = m.transaction_id
               WHERE (t.borrower_id = ? OR t.owner_id = ?)
                 AND m.sender_id != ?
                 AND m.is_read = 0""",
            (user_id, user_id, user_id),
        ).fetchone()

        return {
            "incoming_request_count": incoming["total"] if incoming else 0,
            "unread_message_count": unread["total"] if unread else 0,
        }
    finally:
        conn.close()
