# Personal Expense Tracker

A beginner-friendly expense tracker with both a terminal menu and a Flask web
interface. Both versions use the same local SQLite database.

## Requirements

- Python 3.9 or newer
- Flask (for the web interface)

## Run the web app in VS Code

1. Open the `Personal-Expense-Tracker` folder in VS Code.
2. Open the integrated terminal (**Terminal > New Terminal**).
3. Install Flask:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the website:

   ```powershell
   python app.py
   ```

5. Open the local address printed in the terminal (usually `http://127.0.0.1:5000`).

## Run the terminal app

Use the integrated terminal and run either entry point:

```powershell
   python main.py
   # or
   python expense.py
```

Choose an option from the menu and follow the prompts.

The app creates `expenses.db` in the project folder the first time it runs.
That file holds your transactions and is intentionally excluded from Git.
Both the web and terminal apps share this database.

## Web app features

- Add income and expense transactions.
- View all transactions and totals.
- Search by exact category (letter case does not matter).
- Delete a transaction.

## Menu options

1. Add income
2. Add expense
3. View all transactions
4. View total income
5. View total expenses
6. View available balance (income minus expenses)
7. Search transactions by an exact category name (letter case does not matter)
8. Delete a transaction using its ID
9. Exit

Amounts must be positive and can have up to two decimal places. They are stored
as integer cents to avoid floating-point rounding errors. The app does not
assume a currency symbol, so amounts are displayed as decimal numbers.

## Project files and functions

### `app.py`

Contains the Flask web application.

- `prepare_database()` makes sure the database table exists before a web request.
- `handle_database_error(error)` displays SQLite errors on the page.
- `format_money(amount_cents)` displays integer cents as a decimal amount.
- `render_dashboard(...)` loads transactions and totals for the page.
- `index()` displays all transactions or filters by category.
- `add_transaction()` validates and saves the web form.
- `delete_transaction(transaction_id)` deletes a selected transaction.

### `templates/index.html`

The HTML page for the dashboard, transaction form, totals, category search, and
transaction list.

### `static/style.css`

Styles the web page and adjusts its layout for smaller screens.

### `main.py`

Contains the terminal user interface and input handling.

- `format_money(amount_cents)` converts stored cents into a two-decimal display
  amount.
- `read_amount()` validates the amount entered by the user.
- `read_transaction_details(transaction_type)` collects and saves a transaction.
- `display_transactions(transactions)` prints transaction rows or an empty-state
  message.
- `display_menu()` prints the available choices.
- `main()` initializes the database and runs the menu, reporting input and
  database errors.

### `expense.py`

An alternate script to start the same terminal application by running
`python expense.py`.

### `database.py`

Contains all SQLite access, separate from the menu and display code.

- `_database_connection()` opens a connection and makes sure it is closed after
  the database operation.
- `initialize_database()` creates the transactions table if needed.
- `add_transaction(...)` saves an income or expense.
- `get_all_transactions()` returns all saved transactions.
- `get_transactions_by_category(category)` finds transactions by exact category,
  ignoring letter case.
- `get_total_by_type(transaction_type)` calculates income or expenses.
- `get_balance()` calculates income minus expenses.
- `delete_transaction(transaction_id)` removes a transaction by ID.

### `.gitignore`

Keeps Python cache files, virtual environments, and the local database out of
version control.

### `requirements.txt`

Lists Flask, the only third-party package needed for the web interface. The
terminal version uses only the Python standard library.