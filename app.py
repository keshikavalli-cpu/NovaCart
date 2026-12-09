import os
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///catalog.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    price = db.Column(db.Float, nullable=False)
    rating = db.Column(db.Float, nullable=False)
    emoji = db.Column(db.String(12), nullable=False)
    description = db.Column(db.String(250), nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "category": self.category,
                "price": self.price, "rating": self.rating, "emoji": self.emoji,
                "description": self.description}

SEED = [
    ("Wireless Headphones", "Electronics", 2499, 4.8, "🎧", "Comfortable sound for everyday listening."),
    ("Smart Watch", "Electronics", 3299, 4.6, "⌚", "Track your day with a sleek smart companion."),
    ("Mechanical Keyboard", "Electronics", 1899, 4.7, "⌨️", "Tactile typing for work and gaming."),
    ("Canvas Backpack", "Accessories", 1199, 4.5, "🎒", "A durable bag for campus and travel."),
    ("Classic Sunglasses", "Accessories", 799, 4.4, "🕶️", "Lightweight frames with timeless style."),
    ("Insulated Bottle", "Lifestyle", 649, 4.9, "🥤", "Keep drinks cool during busy days."),
    ("Desk Lamp", "Lifestyle", 999, 4.6, "💡", "Warm, adjustable light for your workspace."),
    ("Running Sneakers", "Fashion", 2199, 4.7, "👟", "Everyday comfort in a sporty design."),
    ("Cotton Hoodie", "Fashion", 1499, 4.5, "🧥", "A cozy layer for any season."),
    ("Notebook Set", "Lifestyle", 349, 4.8, "📓", "Three notebooks for ideas and planning."),
    ("Bluetooth Speaker", "Electronics", 1799, 4.6, "🔊", "Portable sound with rich bass."),
    ("Tote Bag", "Accessories", 499, 4.7, "👜", "Simple reusable carryall for daily essentials.")
]

with app.app_context():
    db.create_all()
    if db.session.query(Product).count() == 0:
        db.session.add_all([Product(name=n, category=c, price=p, rating=r, emoji=e, description=d)
                            for n,c,p,r,e,d in SEED])
        db.session.commit()

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/products")
def products():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "All")
    sort = request.args.get("sort", "featured")
    stmt = db.select(Product)
    if query:
        stmt = stmt.where(Product.name.ilike(f"%{query}%"))
    if category != "All":
        stmt = stmt.where(Product.category == category)
    if sort == "price_low":
        stmt = stmt.order_by(Product.price.asc())
    elif sort == "price_high":
        stmt = stmt.order_by(Product.price.desc())
    elif sort == "rating":
        stmt = stmt.order_by(Product.rating.desc())
    else:
        stmt = stmt.order_by(Product.id.asc())
    return jsonify([p.to_dict() for p in db.session.scalars(stmt).all()])

@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(160), nullable=False)
    address = db.Column(db.String(350), nullable=False)
    payment_method = db.Column(db.String(30), nullable=False)
    total = db.Column(db.Float, nullable=False)
    items_json = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(40), default="Demo order placed")

@app.post("/api/orders")
def create_order():
    import json
    data = request.get_json(silent=True) or {}
    customer = str(data.get("customer", "")).strip()
    email = str(data.get("email", "")).strip()
    address = str(data.get("address", "")).strip()
    method = data.get("payment_method")
    items = data.get("items", [])
    if not customer or len(customer) > 100 or not email or "@" not in email or len(email)>160 or not address or len(address)>350:
        return jsonify({"error": "Enter valid contact and delivery details."}), 400
    if method not in ("paytm_demo", "cod"):
        return jsonify({"error": "Select a payment method."}), 400
    if not isinstance(items, list) or not items or len(items)>30:
        return jsonify({"error": "Cart is empty or too large."}), 400
    clean = []
    total = 0
    for item in items:
        if not isinstance(item, dict):
            return jsonify({"error": "Invalid cart."}), 400
        try:
            pid = int(item.get("id"))
            qty = int(item.get("quantity"))
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid quantity."}), 400
        if qty < 1 or qty > 20:
            return jsonify({"error": "Quantity must be 1 to 20."}), 400
        product = db.session.get(Product, pid)
        if not product:
            return jsonify({"error": "Product not found."}), 400
        clean.append({"name": product.name, "quantity": qty, "unit_price": product.price})
        total += product.price * qty
    shipping = 0 if total >= 1999 else 99
    total = round(total + shipping, 2)
    order = Order(customer=customer, email=email, address=address, payment_method=method,
                  total=total, items_json=json.dumps(clean),
                  status="Demo order placed - payment not collected" if method=="paytm_demo" else "Demo order placed - cash on delivery")
    db.session.add(order)
    db.session.commit()
    return jsonify({"order_id": order.id, "items": clean, "subtotal": round(total-shipping,2),
                    "shipping": shipping, "total": total, "payment_method": method,
                    "status": order.status}), 201

@app.get("/api/orders/<int:order_id>")
def get_order(order_id):
    import json
    order = db.session.get(Order, order_id)
    if not order:
        return jsonify({"error":"Order not found"}), 404
    return jsonify({"order_id":order.id,"items":json.loads(order.items_json),
                    "total":order.total,"payment_method":order.payment_method,"status":order.status})

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
