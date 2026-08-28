import argparse
import logging
import sqlite3
from datetime import datetime


DB_FILE = "expenses.db"
LOG_FILE = "app.log"


# --------------------------------------------------
# Logging Setup
# --------------------------------------------------

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# Database Connection
# --------------------------------------------------

def connect_db():
    return sqlite3.connect(DB_FILE)


# --------------------------------------------------
# Create Database Table
# --------------------------------------------------

def initialize_db():
    try:
        conn = connect_db()

        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    except Exception as e:
        logging.error(f"Database initialization error: {e}")
        print("Error: Could not initialize database.")


# --------------------------------------------------
# Add Expense
# --------------------------------------------------

def add_expense(date, category, description, amount):

    try:
        # Validate amount
        try:
            amount = float(amount)
        except ValueError:
            print("Error: Amount must be numeric.")
            return

        if amount <= 0:
            print("Error: Amount must be greater than 0.")
            return

        # Validate date
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            print("Error: Date must be in YYYY-MM-DD format.")
            return

        # Normalize category
        category = category.title()

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO expenses
            (date, category, description, amount)
            VALUES (?, ?, ?, ?)
        """, (date, category, description, amount))

        conn.commit()
        conn.close()

        logging.info(
            f"Added expense: {date}, {category}, "
            f"{description}, {amount}"
        )

        print("Expense added successfully.")

    except Exception as e:
        logging.error(f"Add expense error: {e}")
        print("Error: Could not add expense.")


# --------------------------------------------------
# List Expenses
# --------------------------------------------------

def list_expenses():

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, date, category, description, amount
            FROM expenses
            ORDER BY date
        """)

        expenses = cursor.fetchall()

        conn.close()

        if not expenses:
            print("No expenses found.")
            return

        print("\n----- Expense List -----")

        for expense in expenses:
            print(
                f"ID: {expense[0]} | "
                f"Date: {expense[1]} | "
                f"Category: {expense[2]} | "
                f"Description: {expense[3]} | "
                f"Amount: ₹{expense[4]:.2f}"
            )

        logging.info("Listed all expenses.")

    except Exception as e:
        logging.error(f"List expense error: {e}")
        print("Error: Could not retrieve expenses.")


# --------------------------------------------------
# Generate Report
# --------------------------------------------------

def report_expenses(month=None, category=None):

    try:
        conn = connect_db()
        cursor = conn.cursor()

        if month:
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                print("Error: Month must be in YYYY-MM format.")
                conn.close()
                return

        # Report by month
        if month:

            cursor.execute("""
                SELECT category, SUM(amount)
                FROM expenses
                WHERE date LIKE ?
                GROUP BY category
                ORDER BY category
            """, (month + "%",))

            results = cursor.fetchall()

            print(f"\n----- Report for {month} -----")

            if not results:
                print("No expenses found for this month.")
            else:
                total = 0

                for category_name, amount in results:
                    print(
                        f"{category_name}: ₹{amount:.2f}"
                    )
                    total += amount

                print("------------------------------")
                print(f"Total: ₹{total:.2f}")

        # Report by category
        elif category:

            category = category.title()

            cursor.execute("""
                SELECT SUM(amount)
                FROM expenses
                WHERE category = ?
            """, (category,))

            result = cursor.fetchone()

            total = result[0] if result[0] else 0

            print(f"\n----- Report for {category} -----")
            print(f"Total: ₹{total:.2f}")

        # Overall report
        else:

            cursor.execute("""
                SELECT category, SUM(amount)
                FROM expenses
                GROUP BY category
                ORDER BY category
            """)

            results = cursor.fetchall()

            print("\n----- Expense Report -----")

            if not results:
                print("No expenses found.")
            else:
                total = 0

                for category_name, amount in results:
                    print(
                        f"{category_name}: ₹{amount:.2f}"
                    )
                    total += amount

                print("--------------------------")
                print(f"Grand Total: ₹{total:.2f}")

        conn.close()

        logging.info(
            f"Generated report. Month={month}, Category={category}"
        )

    except Exception as e:
        logging.error(f"Report error: {e}")
        print("Error: Could not generate report.")


# --------------------------------------------------
# Delete Expense
# --------------------------------------------------

def delete_expense(expense_id):

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,)
        )

        expense = cursor.fetchone()

        if not expense:
            print("Error: Expense ID not found.")
            conn.close()
            return

        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        conn.commit()
        conn.close()

        logging.info(f"Deleted expense with ID: {expense_id}")

        print("Expense deleted successfully.")

    except Exception as e:
        logging.error(f"Delete expense error: {e}")
        print("Error: Could not delete expense.")


# --------------------------------------------------
# Argument Parser
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="CLI Expense Tracker using SQLite"
    )

    subparsers = parser.add_subparsers(
        dest="command"
    )

    # ADD command
    add_parser = subparsers.add_parser(
        "add",
        help="Add a new expense"
    )

    add_parser.add_argument(
        "--date",
        required=True,
        help="Expense date in YYYY-MM-DD format"
    )

    add_parser.add_argument(
        "--category",
        required=True,
        help="Expense category"
    )

    add_parser.add_argument(
        "--description",
        required=True,
        help="Expense description"
    )

    add_parser.add_argument(
        "--amount",
        required=True,
        help="Expense amount"
    )

    # LIST command
    subparsers.add_parser(
        "list",
        help="List all expenses"
    )

    # REPORT command
    report_parser = subparsers.add_parser(
        "report",
        help="Generate expense report"
    )

    report_parser.add_argument(
        "--month",
        help="Report for a month (YYYY-MM)"
    )

    report_parser.add_argument(
        "--category",
        help="Report for a category"
    )

    # DELETE command
    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete an expense"
    )

    delete_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Expense ID"
    )

    args = parser.parse_args()

    initialize_db()

    if args.command == "add":

        add_expense(
            args.date,
            args.category,
            args.description,
            args.amount
        )

    elif args.command == "list":

        list_expenses()

    elif args.command == "report":

        report_expenses(
            args.month,
            args.category
        )

    elif args.command == "delete":

        delete_expense(args.id)

    else:

        parser.print_help()


# --------------------------------------------------
# Program Start
# --------------------------------------------------

if __name__ == "__main__":
    main()