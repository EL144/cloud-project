
from flask import Flask, jsonify, request
import sqlite3
import requests
import os

app = Flask(__name__)

CATALOGUE_URL = "http://catalogue:8001"
NOTIFICATIONS_URL = "http://notifications:8003"

os.makedirs("/data", exist_ok=True)

def init_db():
    conn = sqlite3.connect("/data/commandes.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'Created'
        )
    """)

    conn.commit()
    conn.close()

@app.route("/")
def home():
    return jsonify({
        "service": "Commandes",
        "status": "Running"
    })

@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json()

    if not data or "product_id" not in data or "quantity" not in data:
        return jsonify({"error": "product_id and quantity are required"}), 400

    try:
        product_id = int(data["product_id"])
        quantity = int(data["quantity"])

        if product_id <= 0 or quantity <= 0:
            return jsonify({"error": "Values must be positive"}), 400

        response = requests.get(
            f"{CATALOGUE_URL}/products",
            timeout=5
        )
        response.raise_for_status()
        products = response.json()

    except (ValueError, requests.RequestException):
        return jsonify({"error": "Cannot contact Catalogue service"}), 503

    product = next(
        (p for p in products if p["id"] == product_id),
        None
    )

    if product is None:
        return jsonify({"error": "Product not found"}), 404

    total_price = product["price"] * quantity

    conn = sqlite3.connect("/data/commandes.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO orders (product_id, quantity, total_price)
        VALUES (?, ?, ?)
    """, (product_id, quantity, total_price))

    order_id = cursor.lastrowid

    conn.commit()
    conn.close()
    try:
        requests.post(
        f"{NOTIFICATIONS_URL}/notify",
        json={
            "order_id": order_id,
            "message": f"New order created for {product['name']}"
        },
        timeout=5
    )
    except requests.RequestException:
        pass
    return jsonify({
        "message": "Order created successfully",
        "order_id": order_id,
        "product": product["name"],
        "quantity": quantity,
        "total_price": total_price,
        "status": "Created"
    }), 201

@app.route("/orders", methods=["GET"])
def get_orders():
    conn = sqlite3.connect("commandes.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM orders")
    orders = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return jsonify(orders)

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8002)
