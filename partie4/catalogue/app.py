
from flask import Flask, jsonify
import sqlite3
import os
app = Flask(__name__)

os.makedirs("/data", exist_ok=True)
def init_db():
    conn = sqlite3.connect("/data/catalogue.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")

    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO products (id, name, price) VALUES (?, ?, ?)",
            [
                (1, "Natural Soap", 12),
                (2, "Argan Oil", 25),
                (3, "Natural Cream", 30)
            ]
        )

    conn.commit()
    conn.close()

@app.route("/")
def home():
    return jsonify({
        "service": "Catalogue",
        "status": "Running"
    })

@app.route("/products", methods=["GET"])
def get_products():
    conn = sqlite3.connect("/data/catalogue.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    products = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return jsonify(products)

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
