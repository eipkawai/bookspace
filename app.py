import os

from flask import Flask, render_template

from database.db import init_db
from routes.auth import auth_bp
from routes.owner import owner_bp
from routes.profile import profile_bp
from routes.renter import renter_bp


app = Flask(__name__)

# Kunci untuk menandatangani session. Untuk tugas ini cukup nilai default,
# tapi bisa diganti lewat environment variable SECRET_KEY.
app.secret_key = os.environ.get("SECRET_KEY", "bookspace-dev-secret-key")

# Daftarkan blueprint tiap modul. Anggota lain menambahkan barisnya di sini.
app.register_blueprint(auth_bp)
app.register_blueprint(owner_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(renter_bp)



@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    init_db()  # membuat database lokal jika belum ada
    app.run(debug=True)
