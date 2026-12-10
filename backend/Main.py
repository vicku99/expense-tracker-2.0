"""Expense Tracker - Flask backend.

Run:  python Main.py
Then open http://localhost:8000 in your browser.

Keep index.html, style.css and script.js in the same folder as this file.
Transactions are stored in transactions.csv (created automatically).
"""

import csv
import math
import os
import tempfile
import threading
import uuid
import webbrowser
from datetime import datetime

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "transactions.csv")
FIELDS = ["id", "date", "type", "category", "amount", "description"]

TYPES = {"income", "expense"}
CATEGORIES = {"Food", "Travel", "Shopping", "Bills", "Salary", "Other"}
FRONTEND_FILES = {"index.html", "style.css", "script.js"}

# Frontend lives in ../frontend (project/backend + project/frontend).
# If that folder does not exist, fall back to the same folder as Main.py.
_sibling_frontend = os.path.join(os.path.dirname(BASE_DIR), "frontend")
FRONTEND_DIR = _sibling_frontend if os.path.isdir(_sibling_frontend) else BASE_DIR
PORT = 8000

app = Flask(__name__, static_folder=None)
lock = threading.Lock()


# ---------- Storage helpers ----------

def initialize_file():
    """Create the CSV file with a header if it does not exist."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            csv.DictWriter(file, fieldnames=FIELDS).writeheader()


def read_transactions():
    initialize_file()
    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["amount"] = float(row["amount"])
    return rows


def write_transactions(rows):
    """Rewrite the whole CSV safely (temp file + replace)."""
    fd, temp_path = tempfile.mkstemp(dir=BASE_DIR, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            for row in rows:
                writer.writerow({**row, "amount": f"{row['amount']:.2f}"})
        os.replace(temp_path, CSV_FILE)
    except Exception:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


def validate(data):
    """Return (clean_transaction, error_message)."""
    if not isinstance(data, dict):
        return None, "Invalid request body."

    description = str(data.get("description", "")).strip()
    if not description:
        return None, "Description is required."
    if len(description) > 200:
        return None, "Description must be 200 characters or fewer."

    try:
        amount = round(float(data.get("amount")), 2)
    except (TypeError, ValueError):
        return None, "Amount must be a number."
    if not math.isfinite(amount) or amount <= 0:
        return None, "Amount must be greater than zero."

    tx_type = str(data.get("type", "")).strip().lower()
    if tx_type not in TYPES:
        return None, "Type must be 'income' or 'expense'."

    category = str(data.get("category", "")).strip()
    if category not in CATEGORIES:
        return None, "Category must be one of: " + ", ".join(sorted(CATEGORIES)) + "."

    date = str(data.get("date", "")).strip()
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return None, "Date must be in YYYY-MM-DD format."

    return {
        "id": uuid.uuid4().hex,
        "date": date,
        "type": tx_type,
        "category": category,
        "amount": amount,
        "description": description,
    }, None


def build_summary(rows):
    income = sum(r["amount"] for r in rows if r["type"] == "income")
    expenses = sum(r["amount"] for r in rows if r["type"] == "expense")
    return {
        "total_income": round(income, 2),
        "total_expenses": round(expenses, 2),
        "balance": round(income - expenses, 2),
    }


# ---------- API ----------

@app.get("/api/transactions")
def list_transactions():
    filter_type = request.args.get("type", "all").lower()
    with lock:
        rows = read_transactions()
    if filter_type in TYPES:
        rows = [r for r in rows if r["type"] == filter_type]
    rows.sort(key=lambda r: r["date"], reverse=True)
    return jsonify(rows)


@app.post("/api/transactions")
def add_transaction():
    transaction, error = validate(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    with lock:
        rows = read_transactions()
        rows.append(transaction)
        write_transactions(rows)
    return jsonify(transaction), 201


@app.delete("/api/transactions/<transaction_id>")
def delete_transaction(transaction_id):
    with lock:
        rows = read_transactions()
        remaining = [r for r in rows if r["id"] != transaction_id]
        if len(remaining) == len(rows):
            return jsonify({"error": "Transaction not found."}), 404
        write_transactions(remaining)
    return jsonify({"deleted": transaction_id})


@app.get("/api/summary")
def summary():
    with lock:
        rows = read_transactions()
    return jsonify(build_summary(rows))


# ---------- Frontend ----------

@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/<path:filename>")
def frontend_file(filename):
    if filename not in FRONTEND_FILES:
        return jsonify({"error": "Not found."}), 404
    return send_from_directory(FRONTEND_DIR, filename)


def main():
    initialize_file()
    url = f"http://localhost:{PORT}"
    print(f"Expense Tracker running at {url}")
    print("Press Ctrl+C to stop.")
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        webbrowser.open(url)
    app.run(host="127.0.0.1", port=PORT, debug=False)


if __name__ == "__main__":
    main()
