# NovaCart - Full-Stack E-Commerce Demo

Internship capstone demo built with **Python Flask, SQLAlchemy, SQLite, HTML, CSS and asynchronous JavaScript**.

## Features
- Responsive product cards and mobile-friendly layout
- REST API: `GET /api/products` and `GET /api/health`
- Live search with fetch, async/await, cancellation and error handling
- Server-side category filtering and price/rating sorting
- Wishlist and shopping cart with quantities saved in browser localStorage
- Checkout with name, email, address and payment-method selection
- Database-backed demo orders and on-screen invoice/receipt
- Paytm simulation and Cash on Delivery demo (no real payments)
- Server-calculated totals and free-shipping threshold
- Database-backed catalog with 12 sample products
- Environment-based database configuration
- Gunicorn production entrypoint and Render deployment blueprint

## Run locally
```bash
git clone https://github.com/keshikavalli-cpu/NovaCart.git
cd NovaCart
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Deploy
On Render, create a new Web Service from this repository. Build command: `pip install -r requirements.txt`; start command: `gunicorn app:app`. Or use the provided `render.yaml` blueprint. After deployment, verify the live site and `/api/health`.

Note: free hosting may have an ephemeral filesystem. SQLite is seeded on startup for this demo, but persistent user data would require a managed database.

## Architecture
Browser -> asynchronous fetch -> Flask REST API -> SQLAlchemy -> SQLite -> JSON -> dynamic UI.

## Scope
This is an e-commerce **demonstration**, not a real store. The Paytm option is a clearly labeled simulation; it does not integrate a payment gateway or collect funds. Cash on Delivery is also simulated. Orders are stored in the demo database; no real deliveries occur. Do not submit real personal addresses or payment credentials. For production use, add authenticated access, privacy controls, a persistent database, and a legitimate payment provider integration.
