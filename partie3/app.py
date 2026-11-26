
from flask import Flask, jsonify

app = Flask(__name__)

# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to our E-commerce API!",
        "project": "Cloud Computing Mini-Project",
        "status": "Running successfully"
    })

# Products route
@app.route("/products")
def products():
    products_list = [
        {
            "id": 1,
            "name": "Natural Soap",
            "price": 12
        },
        {
            "id": 2,
            "name": "Argan Oil",
            "price": 25
        },
        {
            "id": 3,
            "name": "Natural Cream",
            "price": 30
        }
    ]

    return jsonify(products_list)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
