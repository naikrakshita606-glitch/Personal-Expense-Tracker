"""Flask web interface for the personal expense tracker."""

from decimal import Decimal, InvalidOperation
import sqlite3

from flask import Flask, redirect, render_template, request, url_for

import database


app = Flask(__name__)


@app.before_request
def prepare_database():
    """Make sure the transactions table exists before handling a request."""
    database.initialize_database()


@app.errorhandler(sqlite3.Error)
def handle_database_error(error):
    """Show database errors on the page instead of hiding them."""
    return render_template(
        "index.html",
        transactions=[],
        total_income=0,
        total_expenses=0,
        balance=0,
        category="",
        message="",
        error=f"Database error: {error}",
    ), 500


@app.template_filter("money")
def format_money(amount_cents):
    """Format integer cents as a decimal amount without a currency symbol."""
    sign = "-" if amount_cents < 0 else ""
    amount_cents = abs(amount_cents)
    return f"{sign}{amount_cents // 100}.{amount_cents % 100:02d}"


def render_dashboard(category="", message="", error="", status_code=200):
    """Load transactions and totals, then render the dashboard."""
    if category:
        transactions = database.get_transactions_by_category(category)
    else:
        transactions = database.get_all_transactions()

    total_income = database.get_total_by_type("income")
    total_expenses = database.get_total_by_type("expense")

    return render_template(
        "index.html",
        transactions=transactions,
        total_income=total_income,
        total_expenses=total_expenses,
        balance=total_income - total_expenses,
        category=category,
        message=message,
        error=error,
    ), status_code


@app.route("/")
def index():
    """Show all transactions or filter them by category."""
    category = request.args.get("category", "").strip()
    message = request.args.get("message", "")
    return render_dashboard(category=category, message=message)


@app.route("/transactions/add", methods=["POST"])
def add_transaction():
    """Validate and save an income or expense from the web form."""
    transaction_type = request.form.get("type", "").strip()
    if transaction_type not in ("income", "expense"):
        return render_dashboard(error="Choose income or expense.", status_code=400)

    try:
        amount = Decimal(request.form.get("amount", "").strip())
    except InvalidOperation:
        return render_dashboard(error="Enter a valid amount.", status_code=400)

    if not amount.is_finite() or amount <= 0:
        return render_dashboard(error="The amount must be greater than zero.", status_code=400)
    if amount > Decimal("92233720368547758.07"):
        return render_dashboard(error="The amount is too large to store.", status_code=400)

    amount_cents = amount * 100
    if amount_cents != amount_cents.to_integral_value():
        return render_dashboard(
            error="Enter no more than two decimal places.",
            status_code=400,
        )

    category = request.form.get("category", "").strip()
    if not category:
        return render_dashboard(error="Category cannot be empty.", status_code=400)

    description = request.form.get("description", "").strip()
    database.add_transaction(
        transaction_type,
        int(amount_cents),
        category,
        description,
    )
    return redirect(url_for("index", message="Transaction added."))


@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    """Delete the selected transaction and return to the dashboard."""
    if database.delete_transaction(transaction_id):
        message = "Transaction deleted."
    else:
        message = "That transaction was not found."
    return redirect(url_for("index", message=message))


if __name__ == "__main__":
    app.run(debug=False)
