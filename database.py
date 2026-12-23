import os
import sqlite3

# Path to the folder where this file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Store the SQLite database inside the "instance" folder
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
DATABASE_PATH = os.path.join(INSTANCE_DIR, "expenses.db")


def get_db_connection():
    """Create and return a connection to the SQLite database."""
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    # Row factory lets us access columns by name like row["title"]
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the database tables automatically if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Table 1: Store both income and expense transactions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            payment_method TEXT,
            date TEXT NOT NULL,
            description TEXT
        )
    """)

    # Table 2: Store monthly spending budgets (one budget per month)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# -------------------- TRANSACTION CRUD FUNCTIONS --------------------

def add_transaction(title, amount, txn_type, category, payment_method, date, description):
    """Insert a new income or expense record into the database."""
    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO transactions (title, amount, type, category, payment_method, date, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, amount, txn_type, category, payment_method, date, description),
    )
    conn.commit()
    conn.close()


def get_transaction_by_id(transaction_id):
    """Fetch a single transaction by its ID."""
    conn = get_db_connection()
    transaction = conn.execute(
        "SELECT * FROM transactions WHERE id = ?",
        (transaction_id,),
    ).fetchone()
    conn.close()
    return transaction


def update_transaction(transaction_id, title, amount, category, payment_method, date, description):
    """Update an existing transaction record."""
    conn = get_db_connection()
    conn.execute(
        """
        UPDATE transactions
        SET title = ?, amount = ?, category = ?, payment_method = ?, date = ?, description = ?
        WHERE id = ?
        """,
        (title, amount, category, payment_method, date, description, transaction_id),
    )
    conn.commit()
    conn.close()


def delete_transaction(transaction_id):
    """Delete a transaction record by its ID."""
    conn = get_db_connection()
    conn.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    conn.close()


def get_transactions(search="", txn_type="", category="", month="", date=""):
    """Fetch transactions with optional search and filter values, newest first."""
    conn = get_db_connection()
    query = "SELECT * FROM transactions WHERE 1 = 1"
    params = []

    # Search by title (case-insensitive with SQLite LIKE)
    if search:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")

    # Filter by type (income or expense)
    if txn_type in ("income", "expense"):
        query += " AND type = ?"
        params.append(txn_type)

    # Filter by category
    if category:
        query += " AND category = ?"
        params.append(category)

    # Filter by month (YYYY-MM)
    if month:
        query += " AND strftime('%Y-%m', date) = ?"
        params.append(month)

    # Filter by exact date (YYYY-MM-DD)
    if date:
        query += " AND date = ?"
        params.append(date)

    # Show newest transactions first
    query += " ORDER BY date DESC, id DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_recent_transactions(limit=5):
    """Fetch the most recent transactions for the dashboard."""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM transactions ORDER BY date DESC, id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return rows


# -------------------- BUDGET CRUD FUNCTIONS --------------------

def get_budget_for_month(month):
    """Fetch the budget amount for a specific month (YYYY-MM)."""
    conn = get_db_connection()
    row = conn.execute(
        "SELECT amount FROM budgets WHERE month = ?",
        (month,),
    ).fetchone()
    conn.close()

    if row:
        return float(row["amount"])
    return None


def save_budget(month, amount):
    """Insert a new monthly budget or update it if that month already exists."""
    conn = get_db_connection()
    existing = conn.execute(
        "SELECT id FROM budgets WHERE month = ?",
        (month,),
    ).fetchone()

    if existing:
        conn.execute(
            "UPDATE budgets SET amount = ? WHERE month = ?",
            (amount, month),
        )
    else:
        conn.execute(
            "INSERT INTO budgets (month, amount) VALUES (?, ?)",
            (month, amount),
        )

    conn.commit()
    conn.close()


def get_all_budgets():
    """Fetch all saved monthly budgets, newest month first."""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM budgets ORDER BY month DESC"
    ).fetchall()
    conn.close()
    return rows


# -------------------- SIMPLE FINANCIAL CALCULATIONS --------------------

def get_total_income():
    """Return the sum of all income records."""
    conn = get_db_connection()
    row = conn.execute(
        "SELECT SUM(amount) AS total FROM transactions WHERE type = 'income'"
    ).fetchone()
    conn.close()

    if row["total"] is None:
        return 0.0
    return float(row["total"])


def get_total_expenses():
    """Return the sum of all expense records."""
    conn = get_db_connection()
    row = conn.execute(
        "SELECT SUM(amount) AS total FROM transactions WHERE type = 'expense'"
    ).fetchone()
    conn.close()

    if row["total"] is None:
        return 0.0
    return float(row["total"])


def get_available_balance():
    """Available Balance = Total Income - Total Expenses."""
    return get_total_income() - get_total_expenses()


def get_transaction_count():
    """Return the total number of saved transactions."""
    conn = get_db_connection()
    row = conn.execute("SELECT COUNT(*) AS count FROM transactions").fetchone()
    conn.close()
    return int(row["count"])


def get_monthly_expenses(month):
    """Return the sum of expenses for the given month (YYYY-MM)."""
    conn = get_db_connection()
    row = conn.execute(
        """
        SELECT SUM(amount) AS total
        FROM transactions
        WHERE type = 'expense' AND strftime('%Y-%m', date) = ?
        """,
        (month,),
    ).fetchone()
    conn.close()

    if row["total"] is None:
        return 0.0
    return float(row["total"])


def get_monthly_income(month):
    """Return the sum of income for the given month (YYYY-MM)."""
    conn = get_db_connection()
    row = conn.execute(
        """
        SELECT SUM(amount) AS total
        FROM transactions
        WHERE type = 'income' AND strftime('%Y-%m', date) = ?
        """,
        (month,),
    ).fetchone()
    conn.close()

    if row["total"] is None:
        return 0.0
    return float(row["total"])


def get_category_wise_expenses(month=None):
    """Return expense totals grouped by category (overall or for one month)."""
    conn = get_db_connection()
    if month:
        rows = conn.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE type = 'expense' AND strftime('%Y-%m', date) = ?
            GROUP BY category
            ORDER BY total DESC
            """,
            (month,),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE type = 'expense'
            GROUP BY category
            ORDER BY total DESC
            """
        ).fetchall()
    conn.close()
    return rows


def get_monthly_totals():
    """Return total income and total expenses grouped by month (YYYY-MM)."""
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT
            strftime('%Y-%m', date) AS month,
            SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) AS total_income,
            SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) AS total_expense
        FROM transactions
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month ASC
        """
    ).fetchall()
    conn.close()
    return rows


def get_available_months():
    """Return all distinct months found in transactions or budgets, newest first."""
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT DISTINCT strftime('%Y-%m', date) AS month FROM transactions
        UNION
        SELECT DISTINCT month FROM budgets
        ORDER BY month DESC
        """
    ).fetchall()
    conn.close()
    return [row["month"] for row in rows if row["month"]]
