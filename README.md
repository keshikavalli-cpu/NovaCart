# NovaCart - Full-Stack Product Catalog

Internship capstone demo built with **Python Flask, SQLAlchemy, SQLite, HTML, CSS and asynchronous JavaScript**.

## Features
- Responsive product cards and mobile-friendly layout
- REST API: `GET /api/products` and `GET /api/health`
- Live search with fetch, async/await, cancellation and error handling
- Server-side category filtering and price/rating sorting
- Saved-item list in browser localStorage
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
This is a product catalog demo, not a payment-processing store. Saved items are browser-local. Do not claim real orders or payments.
