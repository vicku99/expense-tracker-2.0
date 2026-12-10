# Expense Tracker

A simple personal finance tracker. Frontend is HTML, CSS and JavaScript; backend is a small Flask app that stores transactions in a CSV file.

## Project structure

```
.
├── Main.py            # Flask backend + serves the frontend
├── index.html         # Frontend page
├── style.css          # Styles
├── script.js          # Frontend logic (calls the API below)
├── requirements.txt   # Python dependencies
└── transactions.csv   # Created automatically on first run
```

## Setup

1. Install Python 3.9 or newer.
2. (Optional) create a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Run

```bash
python Main.py
```

The app opens at http://localhost:8000.

## API

| Method | Endpoint                     | Description                              |
|--------|------------------------------|------------------------------------------|
| GET    | `/api/transactions`          | List transactions. Optional `?type=income` or `?type=expense` |
| POST   | `/api/transactions`          | Add a transaction                        |
| DELETE | `/api/transactions/<id>`     | Delete a transaction                     |
| GET    | `/api/summary`               | Total income, total expenses, balance    |

### Add a transaction

`POST /api/transactions` with JSON:

```json
{
  "description": "Monthly salary",
  "amount": 50000,
  "type": "income",
  "category": "Salary",
  "date": "2026-12-10"
}
```

Rules:

- `description`: required, up to 200 characters
- `amount`: number greater than 0
- `type`: `income` or `expense`
- `category`: `Food`, `Travel`, `Shopping`, `Bills`, `Salary` or `Other`
- `date`: `YYYY-MM-DD`

Invalid input returns `400` with `{"error": "..."}`. Deleting an unknown id returns `404`.

### Summary response

```json
{ "total_income": 50000.0, "total_expenses": 1200.5, "balance": 48799.5 }
```

## Notes

- Data lives in `transactions.csv`. Back it up or delete it to reset.
- The server only listens on `127.0.0.1` (your own computer).
- Change `PORT` at the top of `Main.py` if 8000 is already in use.
