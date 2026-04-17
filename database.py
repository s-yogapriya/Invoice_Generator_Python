import sqlite3

# --- Database connection ---
def connect_db():
    return sqlite3.connect("invoice_db.db")