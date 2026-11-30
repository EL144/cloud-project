
from flask import Flask, jsonify, request
import sqlite3
import os
app = Flask(__name__)

def init_db():
    os.makedirs("/data", exist_ok=True)

    conn = sqlite3.connect("/data/notifications.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'Sent'
        )
    """)

    conn.commit()
    conn.close()

@app.route("/")
def home():
    return jsonify({
        "service": "Notifications",
        "status": "Running"
    })

@app.route("/notify", methods=["POST"])
def send_notification():
    data = request.get_json()

    if not data or "order_id" not in data or "message" not in data:
        return jsonify({
            "error": "order_id and message are required"
        }), 400

    order_id = data["order_id"]
    message = data["message"]

    conn = sqlite3.connect("/data/notifications.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO notifications (order_id, message)
        VALUES (?, ?)
    """, (order_id, message))

    notification_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Notification created successfully",
        "notification_id": notification_id,
        "order_id": order_id,
        "status": "Sent"
    }), 201

@app.route("/notifications", methods=["GET"])
def get_notifications():
    conn = sqlite3.connect("/data/notifications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM notifications")
    notifications = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return jsonify(notifications)

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8003)
