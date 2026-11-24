from functools import wraps

from flask import flash, redirect, session, url_for


def login_required(view):
    """Decorator: halaman hanya bisa dibuka kalau pengguna sudah login."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view