import random

from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   session, url_for)

from database.db import get_db_connection
from helpers import login_required

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


def ensure_community_tables(conn):
    """Memastikan tabel reading_logs, friendships, dan direct_messages tersedia."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS reading_logs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            title      TEXT NOT NULL,
            author     TEXT NOT NULL,
            category   TEXT,
            rating     INTEGER CHECK (rating BETWEEN 1 AND 5),
            note       TEXT,
            read_date  TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS friendships (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            requester_id INTEGER NOT NULL,
            addressee_id INTEGER NOT NULL,
            status       TEXT NOT NULL DEFAULT 'pending'
                         CHECK (status IN ('pending', 'accepted')),
            created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (requester_id) REFERENCES users (id),
            FOREIGN KEY (addressee_id) REFERENCES users (id),
            UNIQUE (requester_id, addressee_id)
        );

        CREATE TABLE IF NOT EXISTS direct_messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id   INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            body        TEXT NOT NULL,
            is_read     INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id)   REFERENCES users (id),
            FOREIGN KEY (receiver_id) REFERENCES users (id)
        );
        """
    )
    conn.commit()


def get_current_user(conn):
    """Mengambil data pengguna yang sedang login dari database."""
    return conn.execute(
        "SELECT * FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()


def make_code():
    """Membuat kode verifikasi 6 digit (simulasi, tanpa server email)."""
    return str(random.randint(100000, 999999))


def build_profile_data(conn, target_user):
    """Menyusun data lengkap profil, reading log, badge bertingkat, dan pertemanan."""
    ensure_community_tables(conn)
    uid = target_user["id"]

    shelf_books = conn.execute(
        """SELECT books.*, users.username AS owner_name
           FROM books
           JOIN users ON books.owner_id = users.id
           WHERE books.owner_id = ?
           ORDER BY books.created_at DESC""",
        (uid,),
    ).fetchall()
    book_count = len(shelf_books)

    shared_count = conn.execute(
        """SELECT COUNT(*) AS total FROM transactions
           WHERE owner_id = ? AND status IN ('ongoing', 'returned', 'completed')""",
        (uid,),
    ).fetchone()["total"]

    rating = conn.execute(
        "SELECT COUNT(*) AS total, AVG(rating) AS average "
        "FROM reviews WHERE reviewee_id = ?",
        (uid,),
    ).fetchone()

    received = conn.execute(
        "SELECT reviews.rating, reviews.comment, reviews.created_at, "
        "users.username AS reviewer_name "
        "FROM reviews JOIN users ON reviews.reviewer_id = users.id "
        "WHERE reviews.reviewee_id = ? "
        "ORDER BY reviews.created_at DESC LIMIT 10",
        (uid,),
    ).fetchall()

    # Gabungan Reading Log manual + buku yang selesai dipinjam di Bookspace
    manual_logs = conn.execute(
        "SELECT * FROM reading_logs WHERE user_id = ? ORDER BY created_at DESC",
        (uid,),
    ).fetchall()

    borrowed_rows = conn.execute(
        """SELECT t.id AS transaction_id, t.created_at,
                  b.id AS book_id, b.title, b.author, b.category
           FROM transactions t
           JOIN books b ON t.book_id = b.id
           WHERE t.borrower_id = ? AND t.status IN ('returned', 'completed')
           ORDER BY t.created_at DESC""",
        (uid,),
    ).fetchall()

    reading_list = []
    for log in manual_logs:
        reading_list.append(
            {
                "source": "manual",
                "log_id": log["id"],
                "book_id": None,
                "title": log["title"],
                "author": log["author"],
                "category": log["category"] or "General",
                "rating": log["rating"],
                "note": log["note"],
                "date": log["read_date"] or (log["created_at"][:10] if log["created_at"] else ""),
            }
        )

    for b in borrowed_rows:
        reading_list.append(
            {
                "source": "bookspace",
                "log_id": None,
                "book_id": b["book_id"],
                "title": b["title"],
                "author": b["author"],
                "category": b["category"] or "Bookspace Borrow",
                "rating": None,
                "note": "Borrowed & finished via Bookspace",
                "date": b["created_at"][:10] if b["created_at"] else "",
            }
        )

    total_read = len(reading_list)

    # Tiered Reading Badges: 1 (Page Turner), 3 (Bookworm), 5 (Library Legend)
    if total_read >= 5:
        tier_badge = {
            "label": "Library Legend",
            "tier": "TIER III • 5+ BOOKS",
            "color": "pink",
        }
        next_milestone = None
    elif total_read >= 3:
        tier_badge = {
            "label": "Bookworm",
            "tier": "TIER II • 3+ BOOKS",
            "color": "blue",
        }
        next_milestone = {
            "target": 5,
            "next_label": "Library Legend",
            "remaining": 5 - total_read,
        }
    elif total_read >= 1:
        tier_badge = {
            "label": "Page Turner",
            "tier": "TIER I • 1+ BOOK",
            "color": "yellow",
        }
        next_milestone = {
            "target": 3,
            "next_label": "Bookworm",
            "remaining": 3 - total_read,
        }
    else:
        tier_badge = {
            "label": "New Reader",
            "tier": "0 BOOKS LOGGED",
            "color": "white",
        }
        next_milestone = {
            "target": 1,
            "next_label": "Page Turner",
            "remaining": 1,
        }

    free_books_count = sum(1 for b in shelf_books if b["price_per_week"] == 0)
    extra_badges = []
    if free_books_count > 0:
        extra_badges.append({"label": "Generous Librarian", "color": "green"})
    if book_count >= 2:
        extra_badges.append({"label": "Shelf Curator", "color": "yellow"})

    current_user_id = session.get("user_id")
    is_own_profile = current_user_id == uid
    friendship = None
    incoming_friend_requests = []
    discover_readers = []

    if current_user_id and not is_own_profile:
        friendship = conn.execute(
            """SELECT * FROM friendships
               WHERE (requester_id = ? AND addressee_id = ?)
                  OR (requester_id = ? AND addressee_id = ?)""",
            (current_user_id, uid, uid, current_user_id),
        ).fetchone()

    if is_own_profile:
        incoming_friend_requests = conn.execute(
            """SELECT f.id AS friendship_id, u.id AS user_id, u.username, u.full_name, u.city
               FROM friendships f
               JOIN users u ON f.requester_id = u.id
               WHERE f.addressee_id = ? AND f.status = 'pending'
               ORDER BY f.created_at DESC""",
            (uid,),
        ).fetchall()

        discover_readers = conn.execute(
            """SELECT id, username, full_name, city FROM users
               WHERE id != ?
                 AND id NOT IN (
                     SELECT addressee_id FROM friendships WHERE requester_id = ?
                     UNION
                     SELECT requester_id FROM friendships WHERE addressee_id = ?
                 )
               ORDER BY created_at DESC LIMIT 6""",
            (uid, uid, uid),
        ).fetchall()

    friends = conn.execute(
        """SELECT u.id, u.username, u.full_name, u.city
           FROM friendships f
           JOIN users u ON u.id = CASE
               WHEN f.requester_id = ? THEN f.addressee_id
               ELSE f.requester_id
           END
           WHERE (f.requester_id = ? OR f.addressee_id = ?)
             AND f.status = 'accepted'
           ORDER BY u.username ASC""",
        (uid, uid, uid),
    ).fetchall()

    return {
        "user": target_user,
        "book_count": book_count,
        "shelf_books": shelf_books,
        "shared_count": shared_count,
        "rating": rating,
        "received": received,
        "reading_list": reading_list,
        "total_read": total_read,
        "tier_badge": tier_badge,
        "next_milestone": next_milestone,
        "extra_badges": extra_badges,
        "is_own_profile": is_own_profile,
        "friendship": friendship,
        "incoming_friend_requests": incoming_friend_requests,
        "friends": friends,
        "discover_readers": discover_readers,
    }


@profile_bp.route("/")
@login_required
def view_profile():
    conn = get_db_connection()
    user = get_current_user(conn)

    if user is None:
        conn.close()
        session.clear()
        flash("Account not found. Please sign in again.", "warning")
        return redirect(url_for("auth.login"))

    context = build_profile_data(conn, user)
    conn.close()
    return render_template("profile/view.html", **context)


@profile_bp.route("/<username>")
def public_profile(username):
    if session.get("username") == username:
        return redirect(url_for("profile.view_profile"))

    conn = get_db_connection()
    target_user = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if target_user is None:
        conn.close()
        abort(404)

    context = build_profile_data(conn, target_user)
    conn.close()
    return render_template("profile/view.html", **context)


@profile_bp.route("/log", methods=["POST"])
@login_required
def add_reading_log():
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    category = request.form.get("category", "").strip() or "Fiction"
    note = request.form.get("note", "").strip()
    rating_raw = request.form.get("rating", "").strip()
    rating = int(rating_raw) if rating_raw in {"1", "2", "3", "4", "5"} else None

    if not title or not author:
        flash("Book title and author are required.", "danger")
        return redirect(url_for("profile.view_profile"))

    conn = get_db_connection()
    ensure_community_tables(conn)
    conn.execute(
        """INSERT INTO reading_logs (user_id, title, author, category, rating, note)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (session["user_id"], title, author, category, rating, note or None),
    )
    conn.commit()
    conn.close()

    flash(f'"{title}" added to your Reading Log!', "success")
    return redirect(url_for("profile.view_profile"))


@profile_bp.route("/log/<int:log_id>/delete", methods=["POST"])
@login_required
def delete_reading_log(log_id):
    conn = get_db_connection()
    ensure_community_tables(conn)
    conn.execute(
        "DELETE FROM reading_logs WHERE id = ? AND user_id = ?",
        (log_id, session["user_id"]),
    )
    conn.commit()
    conn.close()

    flash("Book removed from your Reading Log.", "info")
    return redirect(url_for("profile.view_profile"))


@profile_bp.route("/<username>/friend", methods=["POST"])
@login_required
def send_friend_request(username):
    conn = get_db_connection()
    ensure_community_tables(conn)

    target = conn.execute(
        "SELECT id, username FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if target is None or target["id"] == session["user_id"]:
        conn.close()
        abort(404)

    existing = conn.execute(
        """SELECT * FROM friendships
           WHERE (requester_id = ? AND addressee_id = ?)
              OR (requester_id = ? AND addressee_id = ?)""",
        (session["user_id"], target["id"], target["id"], session["user_id"]),
    ).fetchone()

    if existing is None:
        conn.execute(
            "INSERT INTO friendships (requester_id, addressee_id, status) VALUES (?, ?, 'pending')",
            (session["user_id"], target["id"]),
        )
        conn.commit()
        flash(f"Friend request sent to @{target['username']}!", "success")
    elif existing["status"] == "pending" and existing["addressee_id"] == session["user_id"]:
        conn.execute(
            "UPDATE friendships SET status = 'accepted' WHERE id = ?",
            (existing["id"],),
        )
        conn.commit()
        flash(f"You and @{target['username']} are now reader friends!", "success")

    conn.close()
    return redirect(url_for("profile.public_profile", username=username))


@profile_bp.route("/friend/<int:friendship_id>/respond", methods=["POST"])
@login_required
def respond_friend_request(friendship_id):
    action = request.form.get("action")
    next_username = request.form.get("next_username", "").strip()

    conn = get_db_connection()
    ensure_community_tables(conn)

    fr = conn.execute(
        "SELECT * FROM friendships WHERE id = ?",
        (friendship_id,),
    ).fetchone()

    if fr and session["user_id"] in (fr["requester_id"], fr["addressee_id"]):
        if action == "accept" and fr["addressee_id"] == session["user_id"]:
            conn.execute(
                "UPDATE friendships SET status = 'accepted' WHERE id = ?",
                (friendship_id,),
            )
            conn.commit()
            flash("Friend request accepted! You can now chat without borrowing.", "success")
        elif action == "decline":
            conn.execute("DELETE FROM friendships WHERE id = ?", (friendship_id,))
            conn.commit()
            flash("Friend connection removed.", "info")

    conn.close()
    if next_username and next_username != session.get("username"):
        return redirect(url_for("profile.public_profile", username=next_username))
    return redirect(url_for("profile.view_profile"))


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    conn = get_db_connection()
    user = get_current_user(conn)

    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        city = request.form["city"].strip()
        bio = request.form["bio"].strip()

        errors = []
        if full_name == "":
            errors.append("Full name is required.")
        if len(full_name) > 60:
            errors.append("Full name must not exceed 60 characters.")
        if len(city) > 40:
            errors.append("City must not exceed 40 characters.")
        if len(bio) > 300:
            errors.append("Bio must not exceed 300 characters.")

        if errors:
            conn.close()
            for error in errors:
                flash(error, "danger")
            form = {"full_name": full_name, "city": city, "bio": bio}
            return render_template("profile/edit.html", form=form)

        conn.execute(
            "UPDATE users SET full_name = ?, city = ?, bio = ? WHERE id = ?",
            (full_name, city or None, bio or None, session["user_id"]),
        )
        conn.commit()
        conn.close()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile.view_profile"))

    conn.close()
    return render_template("profile/edit.html", form=dict(user))


@profile_bp.route("/verify", methods=["GET", "POST"])
@login_required
def verify_email():
    conn = get_db_connection()
    user = get_current_user(conn)

    if user["is_verified"]:
        conn.close()
        flash("Your email is already verified.", "info")
        return redirect(url_for("profile.view_profile"))

    if user["verification_code"] is None:
        conn.execute(
            "UPDATE users SET verification_code = ? WHERE id = ?",
            (make_code(), user["id"]),
        )
        conn.commit()
        user = get_current_user(conn)

    if request.method == "POST":
        code = request.form["code"].strip()
        if code == user["verification_code"]:
            conn.execute(
                "UPDATE users SET is_verified = 1, verification_code = NULL "
                "WHERE id = ?",
                (user["id"],),
            )
            conn.commit()
            conn.close()
            flash("Email verified. Thank you!", "success")
            return redirect(url_for("profile.view_profile"))

        conn.close()
        flash("Invalid verification code.", "danger")
        return redirect(url_for("profile.verify_email"))

    print("Verification code for", user["email"], "is", user["verification_code"])
    conn.close()
    return render_template("profile/verify.html", user=user)


@profile_bp.route("/verify/resend", methods=["POST"])
@login_required
def resend_code():
    conn = get_db_connection()
    conn.execute(
        "UPDATE users SET verification_code = ? WHERE id = ? AND is_verified = 0",
        (make_code(), session["user_id"]),
    )
    conn.commit()
    conn.close()
    flash("A new verification code has been generated.", "info")
    return redirect(url_for("profile.verify_email"))