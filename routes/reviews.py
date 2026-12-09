from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from database.db import get_db_connection
from helpers import login_required

reviews_bp = Blueprint("reviews", __name__, url_prefix="/reviews")


@reviews_bp.route("/<int:transaction_id>", methods=["GET", "POST"])
@login_required
def transaction_review(transaction_id):
    conn = get_db_connection()
    transaction = conn.execute(
        """SELECT * FROM transactions
           WHERE id = ?
             AND (borrower_id = ? OR owner_id = ?)
             AND status = 'completed'""",
        (transaction_id, session["user_id"], session["user_id"]),
    ).fetchone()

    if transaction is None:
        conn.close()
        flash("Only participants of completed transactions can leave a review.", "warning")
        return redirect(url_for("chat.conversations"))

    if session["user_id"] == transaction["borrower_id"]:
        reviewee_id = transaction["owner_id"]
    else:
        reviewee_id = transaction["borrower_id"]

    existing = conn.execute(
        """SELECT id FROM reviews
           WHERE transaction_id = ? AND reviewer_id = ?""",
        (transaction_id, session["user_id"]),
    ).fetchone()

    if existing:
        conn.close()
        flash("You have already reviewed this transaction.", "info")
        return redirect(url_for("profile.view_profile"))

    if request.method == "POST":
        try:
            rating = int(request.form.get("rating", "0"))
        except ValueError:
            rating = 0
        comment = request.form.get("comment", "").strip()

        if not 1 <= rating <= 5 or len(comment) > 1000:
            conn.close()
            flash("Choose a rating from 1 to 5 and keep the comment under 1000 characters.", "danger")
            return redirect(url_for("reviews.transaction_review",
                                    transaction_id=transaction_id))

        conn.execute(
            """INSERT INTO reviews
               (transaction_id, reviewer_id, reviewee_id, rating, comment)
               VALUES (?, ?, ?, ?, ?)""",
            (transaction_id, session["user_id"], reviewee_id, rating, comment),
        )
        conn.commit()
        conn.close()
        flash("Your review has been submitted.", "success")
        return redirect(url_for("profile.view_profile"))
    conn.close()
    return render_template("reviews/transaction_review.html",
                           transaction=transaction)
