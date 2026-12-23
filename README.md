# Personal Expense Tracker – India (INR ₹)

A beginner-friendly **Personal Expense Tracker** web application built with **Python 3, Flask, SQLite, HTML, CSS, Bootstrap 5, Chart.js, and Docker**.

Designed as a clean college mini project using simple Python functions and easy-to-read SQL queries. All amounts are displayed in **Indian Rupees (₹)**.

---

## Features

- **Dashboard**: Total Income, Total Expenses, Available Balance, Total Transactions, Monthly Budget Progress, 3 Chart.js visualizations, and Recent Transactions.
- **Income Management**: Add, edit, and delete income (Salary, Pocket Money, Freelancing, Business, Other Income).
- **Expense Management**: Add, edit, and delete expenses (Food, Travel, Shopping, Education, Bills, Entertainment, Healthcare, Personal Care, Others) with payment methods (Cash, UPI, Debit Card, Credit Card, Bank Transfer).
- **Transaction History**: Search by title, filter by type, category, month, or exact date (newest first).
- **Monthly Budget**: Set monthly spending limits with progress bar, remaining budget, 80% warning alert, and exceeded-budget alert.
- **Monthly Reports**: Month-wise income, expenses, net savings, category breakdown table, and charts.
- **Interactive Charts (Chart.js)**:
  - Pie Chart: Category-wise expense distribution
  - Bar Chart: Monthly income vs expenses
  - Line Chart: Monthly expense trend
- **Persistent SQLite Database**: Stored in `instance/expenses.db` and created automatically when the app starts.
- **Docker Support**: Lightweight Dockerfile with persistent named volume mounted at `/app/instance`.

---

## Project Folder Structure

```text
ExpenseTracker/
├── app.py
├── database.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── README.md
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── add_income.html
│   ├── add_expense.html
│   ├── transactions.html
│   ├── budget.html
│   ├── reports.html
│   └── edit_transaction.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── charts.js
└── instance/
    └── expenses.db   (created automatically)
```

---

## Run Locally on Windows (CMD)

```cmd
cd ExpenseTracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open in your browser: **http://localhost:5000**

*(Optional)* To enable Flask debug mode while developing:
```cmd
set FLASK_DEBUG=true
python app.py
```

---

## Run with Docker (with Persistent Data)

### 1. Build the Docker image
```cmd
docker build -t expense-tracker-india .
```

### 2. Create a named Docker volume
```cmd
docker volume create expense_tracker_data
```

### 3. Run the container
```cmd
docker run -d --name expense-tracker -p 5000:5000 -v expense_tracker_data:/app/instance expense-tracker-india
```

Open in your browser: **http://localhost:5000**

### 4. Verify persistence after restarting the container
```cmd
docker stop expense-tracker
docker rm expense-tracker
docker run -d --name expense-tracker -p 5000:5000 -v expense_tracker_data:/app/instance expense-tracker-india
```
All transactions and budgets remain saved because they live inside the `expense_tracker_data` named volume mounted at `/app/instance`.

---

## Upload to GitHub

1. Create a new empty repository on GitHub (for example, `personal-expense-tracker-india`).
2. Run these commands in Windows CMD inside your project folder:

```cmd
git init
git add .
git status
git commit -m "Initial commit: Personal Expense Tracker India"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/personal-expense-tracker-india.git
git push -u origin main
```

*(Note: `.gitignore` automatically excludes `venv/`, `__pycache__/`, `*.pyc`, `.env`, and SQLite database files like `instance/expenses.db`.)*

---

## Simple Project Architecture

- `database.py`: Handles SQLite connection, table creation, CRUD operations, and financial calculation queries using parameterized SQL (`?`).
- `app.py`: Contains Flask routes, input validation, INR formatting filter, budget alerts, and the `/api/chart-data` JSON endpoint.
- `templates/`: Bootstrap 5 HTML templates extending `base.html`.
- `static/css/style.css`: Light theme styling with green and purple accents.
- `static/js/charts.js`: Fetches live JSON from `/api/chart-data` and renders the Pie, Bar, and Line charts using Chart.js.
