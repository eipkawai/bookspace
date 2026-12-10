import os
import sqlite3

# Lokasi file database dan file skema, dihitung relatif terhadap file ini
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "bookspace.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


def get_db_connection():
    """Membuka koneksi ke database SQLite."""
    conn = sqlite3.connect(DATABASE_PATH)
    # Supaya hasil query bisa diakses lewat nama kolom, contoh: row["title"]
    conn.row_factory = sqlite3.Row
    # SQLite tidak mengaktifkan foreign key secara default
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Membuat semua tabel berdasarkan isi schema.sql."""
    conn = get_db_connection()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        conn.executescript(file.read())
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' "
        "AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    conn.close()
    print("Tabel yang berhasil dibuat:")
    for row in rows:
        print("-", row["name"])

def ensure_message_read_column():
    """Menambahkan kolom is_read pada tabel messages jika belum ada."""
    conn = get_db_connection()
    try:
        conn.execute(
            "ALTER TABLE messages ADD COLUMN is_read INTEGER NOT NULL DEFAULT 0"
        )
        conn.commit()
    except sqlite3.OperationalError:
        # Kolom is_read sudah ada, abaikan
        pass
    finally:
        conn.close()