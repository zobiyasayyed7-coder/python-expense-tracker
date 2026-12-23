"""Command-Line Expense Tracker - EdVyro Python Development Task 1.

Run with IDLE: press F5 to open the interactive menu.
Run from Command Prompt:
    python tracker.py add --date 2026-12-07 --category Food --amount 120 --note "Lunch"
    python tracker.py list
    python tracker.py summary --month 2026-12
"""
import argparse
import csv
import datetime
import sys
from collections import defaultdict
from pathlib import Path

FIELDS = ["date", "category", "amount", "note"]
CATEGORIES = ["Food", "Travel", "Books", "Mobile", "Rent", "Fun", "Other"]
DEFAULT_FILE = "expenses.csv"


def parse_amount(text):
    """Return a positive float; reject empty, non-numeric, zero and negative values."""
    if text is None or not str(text).strip():
        raise ValueError("amount cannot be empty")
    try:
        amount = float(str(text).strip())
    except (TypeError, ValueError):
        raise ValueError("amount must be a valid number") from None
    if amount <= 0:
        raise ValueError("amount must be greater than zero")
    return amount


def parse_date(text):
    """Accept YYYY-MM-DD only and return a datetime.date."""
    try:
        value = datetime.datetime.strptime(text, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("date must use YYYY-MM-DD format (for example, 2026-12-23)") from None
    if value.isoformat() != text:
        raise ValueError("date must use YYYY-MM-DD format (for example, 2026-12-23)")
    return value


def load_expenses(path):
    """Load CSV expenses. A missing file means there are no expenses yet."""
    path = Path(path)
    if not path.exists():
        return []
    expenses = []
    with path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for line_number, row in enumerate(reader, start=2):
            try:
                date_value = parse_date(row.get("date", ""))
                category = (row.get("category") or "").strip()
                if not category:
                    raise ValueError("category cannot be empty")
                amount = parse_amount(row.get("amount", ""))
                expenses.append({
                    "date": date_value.isoformat(),
                    "category": category,
                    "amount": amount,
                    "note": row.get("note") or "",
                })
            except ValueError as error:
                raise ValueError(f"invalid data on CSV line {line_number}: {error}") from error
    return expenses


def save_expense(path, expense):
    """Append one expense to CSV, writing the header for a new file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    date_value = parse_date(expense.get("date", "")).isoformat()
    category = str(expense.get("category", "")).strip()
    if not category:
        raise ValueError("category cannot be empty")
    amount = parse_amount(expense.get("amount"))
    note = str(expense.get("note", ""))
    needs_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        if needs_header:
            writer.writeheader()
        writer.writerow({
            "date": date_value,
            "category": category,
            "amount": f"{amount:.2f}",
            "note": note,
        })


def month_summary(expenses, month):
    """Summarize expenses for a YYYY-MM month."""
    try:
        parsed = datetime.datetime.strptime(month, "%Y-%m")
        if parsed.strftime("%Y-%m") != month:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("month must use YYYY-MM format (for example, 2026-12)") from None

    matching = []
    for expense in expenses:
        if parse_date(expense["date"]).strftime("%Y-%m") == month:
            matching.append({**expense, "amount": parse_amount(expense["amount"])})

    by_category = defaultdict(float)
    for expense in matching:
        by_category[expense["category"]] += expense["amount"]

    return {
        "total": sum(item["amount"] for item in matching),
        "by_category": dict(by_category),
        "largest": max(matching, key=lambda item: item["amount"]) if matching else None,
        "count": len(matching),
    }


def print_summary(month, result):
    print(f"\nMonthly summary: {month}")
    print(f"Expenses recorded: {result['count']}")
    print(f"Total spent: Rs {result['total']:.2f}")
    print("By category:")
    if result["by_category"]:
        for category, amount in sorted(
            result["by_category"].items(), key=lambda item: item[1], reverse=True
        ):
            print(f"  {category}: Rs {amount:.2f}")
    else:
        print("  No expenses for this month.")
    print("Largest expense:")
    largest = result["largest"]
    if largest:
        note = f" | {largest['note']}" if largest.get("note") else ""
        print(f"  Rs {largest['amount']:.2f} | {largest['category']} | {largest['date']}{note}")
    else:
        print("  None")


def interactive_menu():
    """Menu for users running the file directly in IDLE."""
    while True:
        print("\n====== Expense Tracker ======")
        print("1. Add expense")
        print("2. View monthly summary")
        print("3. List all expenses")
        print("4. Exit")
        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            date_text = input("Date (YYYY-MM-DD): ").strip()
            category = input("Category (Food/Travel/Books/Mobile/Rent/Fun/Other): ").strip()
            amount_text = input("Amount: ").strip()
            note = input("Note: ").strip()
            try:
                save_expense(DEFAULT_FILE, {
                    "date": date_text,
                    "category": category,
                    "amount": amount_text,
                    "note": note,
                })
                print("Expense saved successfully!")
            except ValueError as error:
                print(f"Error: {error}")
        elif choice == "2":
            month = input("Enter month (YYYY-MM): ").strip()
            try:
                print_summary(month, month_summary(load_expenses(DEFAULT_FILE), month))
            except ValueError as error:
                print(f"Error: {error}")
        elif choice == "3":
            try:
                expenses = load_expenses(DEFAULT_FILE)
                if not expenses:
                    print("No expenses recorded yet.")
                for expense in expenses:
                    print(
                        f"{expense['date']}  {expense['category']:<8} "
                        f"Rs {expense['amount']:>9.2f}  {expense['note']}"
                    )
            except ValueError as error:
                print(f"Error: {error}")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3 or 4.")


def command_line_main(argv=None):
    parser = argparse.ArgumentParser(description="Track daily expenses.")
    parser.add_argument("--file", default=DEFAULT_FILE, help="CSV file to use (default: expenses.csv)")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="add an expense")
    add.add_argument("--date", default=datetime.date.today().isoformat(), help="YYYY-MM-DD (default: today)")
    add.add_argument("--category", required=True, choices=CATEGORIES)
    add.add_argument("--amount", required=True)
    add.add_argument("--note", default="")
    sub.add_parser("list", help="list all expenses")
    summary = sub.add_parser("summary", help="summary for one month")
    summary.add_argument("--month", required=True, help="YYYY-MM")
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            expense = {
                "date": parse_date(args.date).isoformat(),
                "category": args.category,
                "amount": parse_amount(args.amount),
                "note": args.note,
            }
            save_expense(args.file, expense)
            print(f"Saved: {expense['date']}  {expense['category']}  Rs {expense['amount']:.2f}")
        elif args.command == "list":
            expenses = load_expenses(args.file)
            if not expenses:
                print("No expenses recorded yet.")
            for expense in expenses:
                print(
                    f"{expense['date']}  {expense['category']:<8} "
                    f"Rs {expense['amount']:>9.2f}  {expense['note']}"
                )
        else:
            print_summary(args.month, month_summary(load_expenses(args.file), args.month))
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


def main(argv=None):
    if argv is None and len(sys.argv) == 1:
        interactive_menu()
        return 0
    return command_line_main(argv)


if __name__ == "__main__":
    sys.exit(main())
