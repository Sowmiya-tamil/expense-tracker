import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import database

app = Flask(__name__)
# Secret key is used by Flask to show flash messages safely
app.secret_key = os.environ.get("SECRET_KEY", "personal-expense-tracker-india-secret-key")

# Categories and payment methods used across forms and filters
INCOME_CATEGORIES = [
    "Salary",
    "Pocket Money",
    "Freelancing",
    "Business",
    "Other Income",
]

EXPENSE_CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Bills",
    "Entertainment",
    "Healthcare",
    "Personal Care",
    "Others",
]

PAYMENT_METHODS = [
    "Cash",
    "UPI",
    "Debit Card",
    "Credit Card",
    "Bank Transfer",
]

ALL_CATEGORIES = INCOME_CATEGORIES + EXPENSE_CATEGORIES

# Automatically create the SQLite database and tables when the app starts
database.init_db()


# -------------------- HELPER FUNCTIONS --------------------

def get_current_month():
    """Return current month in YYYY-MM format."""
    return datetime.now().strftime("%Y-%m")


def get_today_date():
    """Return today's date in YYYY-MM-DD format."""
    return datetime.now().strftime("%Y-%m-%d")


def format_month_label(month_str):
    """Convert '2026-12' into 'Dec 2026' for cleaner display."""
    try:
        date_obj = datetime.strptime(month_str, "%Y-%m")
        return date_obj.strftime("%b %Y")
    except (ValueError, TypeError):
        return month_str


def format_month_full(month_str):
    """Convert '2026-12' into 'December 2026'."""
    try:
        date_obj = datetime.strptime(month_str, "%Y-%m")
        return date_obj.strftime("%B %Y")
    except (ValueError, TypeError):
        return month_str


def format_inr(amount):
    """Format a number in Indian Rupee style, e.g. 25500 -> ₹25,500.00."""
    if amount is None:
        amount = 0.0

    amount = float(amount)
    is_negative = amount < 0
    amount = abs(amount)

    # Split integer and decimal parts
    whole_part, decimal_part = f"{amount:.2f}".split(".")

    # Indian grouping: last 3 digits, then groups of 2 digits
    if len(whole_part) > 3:
        last_three = whole_part[-3:]
        remaining = whole_part[:-3]
        groups = []
        while len(remaining) > 2:
            groups.append(remaining[-2:])
            remaining = remaining[:-2]
        if remaining:
            groups.append(remaining)
        groups.reverse()
        formatted_whole = ",".join(groups) + "," + last_three
    else:
        formatted_whole = whole_part

    sign = "-" if is_negative else ""
    return f"{sign}₹{formatted_whole}.{decimal_part}"


def validate_date(date_str):
    """Check if a date string matches YYYY-MM-DD."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def validate_month(month_str):
    """Check if a month string matches YYYY-MM."""
    try:
        datetime.strptime(month_str, "%Y-%m")
        return True
    except (ValueError, TypeError):
        return False


def calculate_budget_status(month):
    """Calculate budget progress details for a given month."""
    budget_amount = database.get_budget_for_month(month)
    spent_amount = database.get_monthly_expenses(month)

    if budget_amount is None or budget_amount <= 0:
        return {
            "month": month,
            "month_label": format_month_full(month),
            "budget": 0.0,
            "spent": spent_amount,
            "remaining": 0.0,
            "percentage": 0.0,
            "bar_width": 0.0,
            "has_budget": False,
            "status": "none",
        }

    remaining = budget_amount - spent_amount
    percentage = (spent_amount / budget_amount) * 100
    bar_width = min(percentage, 100.0)

    if spent_amount > budget_amount:
        status = "exceeded"
    elif percentage >= 80:
        status = "warning"
    else:
        status = "safe"

    return {
        "month": month,
        "month_label": format_month_full(month),
        "budget": budget_amount,
        "spent": spent_amount,
        "remaining": remaining,
        "percentage": round(percentage, 1),
        "bar_width": round(bar_width, 1),
        "has_budget": True,
        "status": status,
    }


def get_sorted_months(selected_month):
    """Return all available months including the current and selected month."""
    months = set(database.get_available_months())
    months.add(get_current_month())
    if selected_month and validate_month(selected_month):
        months.add(selected_month)
    return sorted(months, reverse=True)


# Register template filters so HTML pages can format INR and month names easily
app.jinja_env.filters["inr"] = format_inr
app.jinja_env.filters["month_label"] = format_month_label
app.jinja_env.filters["month_full"] = format_month_full


# -------------------- PAGE ROUTES --------------------

@app.route("/")
def dashboard():
    """Main dashboard page showing summary cards, budget, charts, and recent activity."""
    selected_month = request.args.get("month", get_current_month())
    if not validate_month(selected_month):
        selected_month = get_current_month()

    total_income = database.get_total_income()
    total_expenses = database.get_total_expenses()
    available_balance = database.get_available_balance()
    total_transactions = database.get_transaction_count()
    recent_transactions = database.get_recent_transactions(limit=6)
    budget_info = calculate_budget_status(selected_month)

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        total_income=total_income,
        total_expenses=total_expenses,
        available_balance=available_balance,
        total_transactions=total_transactions,
        recent_transactions=recent_transactions,
        budget_info=budget_info,
        selected_month=selected_month,
    )


@app.route("/add-income", methods=["GET", "POST"])
def add_income():
    """Page and form handler to add a new income record."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        amount_raw = request.form.get("amount", "").strip()
        category = request.form.get("category", "").strip()
        date = request.form.get("date", "").strip()
        description = request.form.get("description", "").strip()

        # Simple input validation
        if not title:
            flash("Please enter an income title.", "danger")
            return render_template(
                "add_income.html",
                active_page="add_income",
                categories=INCOME_CATEGORIES,
                today=get_today_date(),
                form_data=request.form,
            )

        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid positive amount.", "danger")
            return render_template(
                "add_income.html",
                active_page="add_income",
                categories=INCOME_CATEGORIES,
                today=get_today_date(),
                form_data=request.form,
            )

        if category not in INCOME_CATEGORIES:
            flash("Please select a valid income category.", "danger")
            return render_template(
                "add_income.html",
                active_page="add_income",
                categories=INCOME_CATEGORIES,
                today=get_today_date(),
                form_data=request.form,
            )

        if not validate_date(date):
            flash("Please choose a valid date.", "danger")
            return render_template(
                "add_income.html",
                active_page="add_income",
                categories=INCOME_CATEGORIES,
                today=get_today_date(),
                form_data=request.form,
            )

        database.add_transaction(
            title=title,
            amount=amount,
            txn_type="income",
            category=category,
            payment_method=None,
            date=date,
            description=description,
        )
        flash("Income added successfully!", "success")
        return redirect(url_for("transactions"))

    return render_template(
        "add_income.html",
        active_page="add_income",
        categories=INCOME_CATEGORIES,
        today=get_today_date(),
        form_data={},
    )


@app.route("/add-expense", methods=["GET", "POST"])
def add_expense():
    """Page and form handler to add a new expense record."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        amount_raw = request.form.get("amount", "").strip()
        category = request.form.get("category", "").strip()
        date = request.form.get("date", "").strip()
        payment_method = request.form.get("payment_method", "").strip()
        description = request.form.get("description", "").strip()

        if not title:
            flash("Please enter an expense title.", "danger")
            return render_template(
                "add_expense.html",
                active_page="add_expense",
                categories=EXPENSE_CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                today=get_today_date(),
                form_data=request.form,
            )

        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid positive amount.", "danger")
            return render_template(
                "add_expense.html",
                active_page="add_expense",
                categories=EXPENSE_CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                today=get_today_date(),
                form_data=request.form,
            )

        if category not in EXPENSE_CATEGORIES:
            flash("Please select a valid expense category.", "danger")
            return render_template(
                "add_expense.html",
                active_page="add_expense",
                categories=EXPENSE_CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                today=get_today_date(),
                form_data=request.form,
            )

        if payment_method not in PAYMENT_METHODS:
            flash("Please select a valid payment method.", "danger")
            return render_template(
                "add_expense.html",
                active_page="add_expense",
                categories=EXPENSE_CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                today=get_today_date(),
                form_data=request.form,
            )

        if not validate_date(date):
            flash("Please choose a valid date.", "danger")
            return render_template(
                "add_expense.html",
                active_page="add_expense",
                categories=EXPENSE_CATEGORIES,
                payment_methods=PAYMENT_METHODS,
                today=get_today_date(),
                form_data=request.form,
            )

        database.add_transaction(
            title=title,
            amount=amount,
            txn_type="expense",
            category=category,
            payment_method=payment_method,
            date=date,
            description=description,
        )

        # Warn immediately if this expense pushed the month near or over budget
        txn_month = date[:7]
        budget_info = calculate_budget_status(txn_month)
        if budget_info["status"] == "exceeded":
            flash("Expense added! Warning: You have exceeded your monthly budget.", "warning")
        elif budget_info["status"] == "warning":
            flash(
                f"Expense added! Heads up: You have used {budget_info['percentage']}% of your monthly budget.",
                "warning",
            )
        else:
            flash("Expense added successfully!", "success")

        return redirect(url_for("transactions"))

    return render_template(
        "add_expense.html",
        active_page="add_expense",
        categories=EXPENSE_CATEGORIES,
        payment_methods=PAYMENT_METHODS,
        today=get_today_date(),
        form_data={},
    )


@app.route("/transactions")
def transactions():
    """Transaction history page with search and filters."""
    search = request.args.get("search", "").strip()
    txn_type = request.args.get("type", "").strip()
    category = request.args.get("category", "").strip()
    month = request.args.get("month", "").strip()
    date = request.args.get("date", "").strip()

    rows = database.get_transactions(
        search=search,
        txn_type=txn_type,
        category=category,
        month=month,
        date=date,
    )

    # Calculate filtered totals for helpful summary feedback
    filtered_income = sum(row["amount"] for row in rows if row["type"] == "income")
    filtered_expense = sum(row["amount"] for row in rows if row["type"] == "expense")

    return render_template(
        "transactions.html",
        active_page="transactions",
        transactions=rows,
        all_categories=ALL_CATEGORIES,
        income_categories=INCOME_CATEGORIES,
        expense_categories=EXPENSE_CATEGORIES,
        search=search,
        txn_type=txn_type,
        category=category,
        month=month,
        date=date,
        filtered_income=filtered_income,
        filtered_expense=filtered_expense,
    )


@app.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
def edit_transaction(transaction_id):
    """Edit an existing income or expense transaction."""
    transaction = database.get_transaction_by_id(transaction_id)
    if transaction is None:
        flash("Transaction not found.", "danger")
        return redirect(url_for("transactions"))

    is_income = transaction["type"] == "income"
    categories = INCOME_CATEGORIES if is_income else EXPENSE_CATEGORIES

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        amount_raw = request.form.get("amount", "").strip()
        category = request.form.get("category", "").strip()
        date = request.form.get("date", "").strip()
        description = request.form.get("description", "").strip()
        payment_method = None if is_income else request.form.get("payment_method", "").strip()

        if not title:
            flash("Please enter a title.", "danger")
            return render_template(
                "edit_transaction.html",
                active_page="transactions",
                transaction=transaction,
                categories=categories,
                payment_methods=PAYMENT_METHODS,
            )

        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid positive amount.", "danger")
            return render_template(
                "edit_transaction.html",
                active_page="transactions",
                transaction=transaction,
                categories=categories,
                payment_methods=PAYMENT_METHODS,
            )

        if category not in categories:
            flash("Please select a valid category.", "danger")
            return render_template(
                "edit_transaction.html",
                active_page="transactions",
                transaction=transaction,
                categories=categories,
                payment_methods=PAYMENT_METHODS,
            )

        if not is_income and payment_method not in PAYMENT_METHODS:
            flash("Please select a valid payment method.", "danger")
            return render_template(
                "edit_transaction.html",
                active_page="transactions",
                transaction=transaction,
                categories=categories,
                payment_methods=PAYMENT_METHODS,
            )

        if not validate_date(date):
            flash("Please choose a valid date.", "danger")
            return render_template(
                "edit_transaction.html",
                active_page="transactions",
                transaction=transaction,
                categories=categories,
                payment_methods=PAYMENT_METHODS,
            )

        database.update_transaction(
            transaction_id=transaction_id,
            title=title,
            amount=amount,
            category=category,
            payment_method=payment_method,
            date=date,
            description=description,
        )
        flash("Transaction updated successfully!", "success")
        return redirect(url_for("transactions"))

    return render_template(
        "edit_transaction.html",
        active_page="transactions",
        transaction=transaction,
        categories=categories,
        payment_methods=PAYMENT_METHODS,
    )


@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):
    """Delete a transaction record."""
    transaction = database.get_transaction_by_id(transaction_id)
    if transaction is None:
        flash("Transaction not found.", "danger")
    else:
        database.delete_transaction(transaction_id)
        flash("Transaction deleted successfully!", "success")

    # Redirect back to the page that submitted the delete request
    next_page = request.form.get("next", "")
    if next_page == "dashboard":
        return redirect(url_for("dashboard"))
    return redirect(url_for("transactions"))


@app.route("/budget", methods=["GET", "POST"])
def budget():
    """Monthly budget settings and progress page."""
    selected_month = request.args.get("month", get_current_month())
    if not validate_month(selected_month):
        selected_month = get_current_month()

    if request.method == "POST":
        month = request.form.get("month", "").strip()
        amount_raw = request.form.get("amount", "").strip()

        if not validate_month(month):
            flash("Please select a valid month.", "danger")
            return redirect(url_for("budget", month=selected_month))

        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid positive budget amount.", "danger")
            return redirect(url_for("budget", month=month))

        database.save_budget(month, amount)
        flash(f"Budget for {format_month_full(month)} saved successfully!", "success")
        return redirect(url_for("budget", month=month))

    budget_info = calculate_budget_status(selected_month)

    # Build a summary list of all saved budgets with actual spending
    saved_budgets = []
    for row in database.get_all_budgets():
        saved_budgets.append(calculate_budget_status(row["month"]))

    return render_template(
        "budget.html",
        active_page="budget",
        selected_month=selected_month,
        budget_info=budget_info,
        saved_budgets=saved_budgets,
    )


@app.route("/reports")
def reports():
    """Monthly financial reports page with breakdown table and charts."""
    selected_month = request.args.get("month", get_current_month())
    if not validate_month(selected_month):
        selected_month = get_current_month()

    available_months = get_sorted_months(selected_month)
    monthly_income = database.get_monthly_income(selected_month)
    monthly_expenses = database.get_monthly_expenses(selected_month)
    monthly_savings = monthly_income - monthly_expenses
    budget_info = calculate_budget_status(selected_month)
    category_rows = database.get_category_wise_expenses(month=selected_month)
    monthly_transactions = database.get_transactions(month=selected_month)

    # Add percentage share for each expense category
    category_breakdown = []
    for row in category_rows:
        percent = (row["total"] / monthly_expenses * 100) if monthly_expenses > 0 else 0
        category_breakdown.append({
            "category": row["category"],
            "total": row["total"],
            "percentage": round(percent, 1),
        })

    return render_template(
        "reports.html",
        active_page="reports",
        selected_month=selected_month,
        available_months=available_months,
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_savings=monthly_savings,
        budget_info=budget_info,
        category_breakdown=category_breakdown,
        monthly_transactions=monthly_transactions,
    )


# -------------------- CHART DATA ROUTE --------------------

@app.route("/api/chart-data")
def chart_data():
    """Return real SQLite data as JSON for Chart.js charts."""
    # Optional month parameter filters the Pie chart on the Reports page
    month = request.args.get("month", "").strip()
    if month and not validate_month(month):
        month = ""

    # 1. Category-wise expense distribution (Pie chart)
    category_rows = database.get_category_wise_expenses(month=month if month else None)
    pie_labels = [row["category"] for row in category_rows]
    pie_values = [round(float(row["total"]), 2) for row in category_rows]

    # 2. Monthly income vs expense (Bar chart) and monthly expense trend (Line chart)
    monthly_rows = database.get_monthly_totals()
    month_labels = [format_month_label(row["month"]) for row in monthly_rows]
    monthly_income = [round(float(row["total_income"]), 2) for row in monthly_rows]
    monthly_expenses = [round(float(row["total_expense"]), 2) for row in monthly_rows]

    return jsonify({
        "pie": {
            "labels": pie_labels,
            "values": pie_values,
        },
        "bar": {
            "labels": month_labels,
            "income": monthly_income,
            "expenses": monthly_expenses,
        },
        "line": {
            "labels": month_labels,
            "expenses": monthly_expenses,
        },
    })


if __name__ == "__main__":
    # Debug mode is controlled by FLASK_DEBUG environment variable (default False for Docker safety)
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)
