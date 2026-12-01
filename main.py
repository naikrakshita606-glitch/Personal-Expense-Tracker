"""Terminal menu for the personal expense tracker."""

from decimal import Decimal, InvalidOperation
import sqlite3

import database


def format_money(amount_cents):
    """Format an integer number of cents as a decimal amount."""
    sign = "-" if amount_cents < 0 else ""
    amount_cents = abs(amount_cents)
    return f"{sign}{amount_cents // 100}.{amount_cents % 100:02d}"


def read_amount():
    """Ask for a positive amount with no more than two decimal places."""
    entered_amount = input("Amount: ").strip()
    try:
        amount = Decimal(entered_amount)
    except InvalidOperation as error:
        raise ValueError("Enter a valid number, for example 12.50.") from error

    if not amount.is_finite() or amount <= 0:
        raise ValueError("The amount must be greater than zero.")

    if amount > Decimal("92233720368547758.07"):
        raise ValueError("The amount is too large to store.")

    amount_in_cents = amount * 100
    if amount_in_cents != amount_in_cents.to_integral_value():
        raise ValueError("Enter no more than two decimal places.")

    return int(amount_in_cents)


def read_transaction_details(transaction_type):
    """Collect and save the details for an income or expense."""
    amount_cents = read_amount()
    category = input("Category: ").strip()
    if not category:
        raise ValueError("Category cannot be empty.")

    description = input("Description (optional): ").strip()
    transaction_id = database.add_transaction(
        transaction_type,
        amount_cents,
        category,
        description,
    )
    print(f"Transaction #{transaction_id} added.")


def display_transactions(transactions):
    """Print transaction rows in a readable table."""
    if not transactions:
        print("No transactions found.")
        return

    print()
    print(f"{'ID':<5} {'Date':<12} {'Type':<8} {'Amount':>12}  {'Category':<18} Description")
    print("-" * 82)
    for transaction_id, kind, amount_cents, category, description, transaction_date in transactions:
        print(
            f"{transaction_id:<5} {transaction_date:<12} {kind:<8} "
            f"{format_money(amount_cents):>12}  {category:<18} {description}"
        )


def display_menu():
    """Print the available menu options."""
    print("\nPersonal Expense Tracker")
    print("1. Add income")
    print("2. Add expense")
    print("3. View all transactions")
    print("4. View total income")
    print("5. View total expenses")
    print("6. View available balance")
    print("7. Search transactions by category")
    print("8. Delete a transaction")
    print("9. Exit")


def main():
    """Initialize the database and run the menu until the user exits."""
    try:
        database.initialize_database()
    except sqlite3.Error as error:
        print(f"Could not open the expense tracker database: {error}")
        return

    while True:
        display_menu()
        try:
            choice = input("Choose an option (1-9): ").strip()

            if choice == "1":
                read_transaction_details("income")
            elif choice == "2":
                read_transaction_details("expense")
            elif choice == "3":
                display_transactions(database.get_all_transactions())
            elif choice == "4":
                print(f"Total income: {format_money(database.get_total_by_type('income'))}")
            elif choice == "5":
                print(f"Total expenses: {format_money(database.get_total_by_type('expense'))}")
            elif choice == "6":
                print(f"Available balance: {format_money(database.get_balance())}")
            elif choice == "7":
                category = input("Category to search for: ").strip()
                if not category:
                    raise ValueError("Category cannot be empty.")
                display_transactions(database.get_transactions_by_category(category))
            elif choice == "8":
                transaction_id = int(input("Transaction ID to delete: ").strip())
                if database.delete_transaction(transaction_id):
                    print(f"Transaction #{transaction_id} deleted.")
                else:
                    print(f"No transaction found with ID {transaction_id}.")
            elif choice == "9":
                print("Goodbye!")
                break
            else:
                print("Please choose a number from 1 to 9.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
