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

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
