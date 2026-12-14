"""
FinTrack - Personal Budget & Expense Tracker
CMPSC 131 Final Project
"""

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Transaction:
    """Represents a single financial transaction."""

    def __init__(self, date: str, description: str, category: str, amount: float):
        self.date = date
        self.description = description
        self.category = category
        self.amount = amount

    def to_line(self) -> str:
        """Return this transaction formatted into a data-file line."""
        return f"{self.date},{self.description},{self.category},{self.amount:.2f}"

    def __str__(self) -> str:
        return f"{self.date:12} {self.description:25} {self.category:15} ${self.amount:9.2f}"


class BudgetTracker:
    """Holds all transactions and budget limits, and performs analysis."""

    def __init__(self):
        self.transactions = []
        self.budget_limits = {}

    # ---------- Loading data ----------

    def load_from_file(self, filename: str) -> None:
        """Parse a comma-separated transaction file."""

        with open(filename, "r") as file:
            for line in file:
                if line.strip():
                    date, description, category, amount = line.strip().split(",")
                    self.add_transaction(date, description, category, float(amount))

    def add_transaction(self, date: str, description: str, category: str, amount: float) -> None:
        """Create and store a new Transaction."""

        transaction = Transaction(date, description, category, amount)
        self.transactions.append(transaction)

    # ---------- Category summary (dictionaries) ----------

    def category_totals(self) -> dict:
        """Return the total amount for each category."""

        totals = {}

        for transaction in self.transactions:
            category = transaction.category

            if category not in totals:
                totals[category] = 0

            totals[category] += transaction.amount

        return totals

    def set_budget_limit(self, category: str, limit: float) -> None:
        """Set or update the monthly budget limit."""

        self.budget_limits[category] = limit

    def print_category_summary(self) -> None:
        """Print category totals and flag overspending."""

        totals = self.category_totals()
        categories, matrix = self.build_monthly_matrix()

        print("\n===== Category Summary =====")

        for category in totals:
            print(f"{category:15} ${totals[category]:10.2f}")

            if category in self.budget_limits:
                row = categories.index(category)
                limit = self.budget_limits[category]

                for month in range(12):
                    if -matrix[row][month] > limit:
                        print(f"  {MONTHS[month]} *** OVER BUDGET ***")

    # ---------- Monthly matrix (2D lists) ----------

    def build_monthly_matrix(self) -> tuple:
        """Build a 2D list of categories and monthly totals."""

        categories = sorted(self.category_totals().keys())
        matrix = []

        for category in categories:
            matrix.append([0] * 12)

        for transaction in self.transactions:
            row = categories.index(transaction.category)
            month = int(transaction.date.split("/")[0]) - 1

            matrix[row][month] += transaction.amount

        return categories, matrix

    def print_monthly_matrix(self) -> None:
        """Print the monthly matrix as an aligned table."""

        categories, matrix = self.build_monthly_matrix()

        print("\n===== Monthly Spending Matrix =====")

        print(f"{'Category':15}", end="")

        for month in MONTHS:
            print(f"{month:>10}", end="")

        print()

        for i in range(len(categories)):
            print(f"{categories[i]:15}", end="")

            for j in range(12):
                print(f"{matrix[i][j]:10.2f}", end="")

            print()

    # ---------- Two-pointer refund matching ----------

    def find_refund_matches(self) -> list:
        """Find purchases and refunds whose amounts cancel out."""

        transactions = sorted(self.transactions, key=lambda t: t.amount)

        matches = []
        left = 0
        right = len(transactions) - 1

        while left < right:
            purchase = transactions[left]
            refund = transactions[right]

            if purchase.amount >= 0 or refund.amount <= 0:
                break

            total = purchase.amount + refund.amount

            if abs(total) < 0.005:
                matches.append((purchase, refund))
                left += 1
                right -= 1

            elif total < 0:
                left += 1

            else:
                right -= 1

        return matches

    # ---------- Recursive binary search by date ----------

    def find_transactions_by_date(self, target_date: str) -> list:
        """Use recursive binary search to find matching dates."""

        def date_key(date):
            month, day, year = date.split("/")
            return int(year), int(month), int(day)

        transactions = sorted(
            self.transactions, key=lambda t: date_key(t.date)
        )

        target = date_key(target_date)

        def search(low, high):

            if low > high:
                return []

            mid = (low + high) // 2
            current = date_key(transactions[mid].date)

            if current == target:
                return (
                    search(low, mid - 1)
                    + [transactions[mid]]
                    + search(mid + 1, high)
                )

            elif current < target:
                return search(mid + 1, high)

            else:
                return search(low, mid - 1)

        return search(0, len(transactions) - 1)

    # ---------- Export / save / load ----------

    def export_report(self, filename: str) -> None:
        """Write the category summary and monthly matrix to a file."""

        totals = self.category_totals()
        categories, matrix = self.build_monthly_matrix()

        with open(filename, "w") as file:

            file.write("===== FinTrack Financial Report =====\n")
            file.write("\nCategory Summary\n")

            for category in totals:
                file.write(f"{category:15} ${totals[category]:10.2f}\n")

                if category in self.budget_limits:
                    row = categories.index(category)
                    limit = self.budget_limits[category]

                    for month in range(12):
                        if -matrix[row][month] > limit:
                            file.write(f"  {MONTHS[month]} *** OVER BUDGET ***\n")

            file.write("\nMonthly Spending Matrix\n")
            file.write(f"{'Category':15}")

            for month in MONTHS:
                file.write(f"{month:>10}")

            file.write("\n")

            for i in range(len(categories)):
                file.write(f"{categories[i]:15}")

                for j in range(12):
                    file.write(f"{matrix[i][j]:10.2f}")

                file.write("\n")

    def save_session(self, filename: str) -> None:
        """Write all transactions and budget limits to a save file."""

        with open(filename, "w") as file:

            for transaction in self.transactions:
                file.write("T," + transaction.to_line() + "\n")

            for category in self.budget_limits:
                limit = self.budget_limits[category]
                file.write(f"B,{category},{limit}\n")

    def load_session(self, filename: str) -> None:
        """Load transactions and budget limits from a save file."""

        with open(filename, "r") as file:

            self.transactions = []
            self.budget_limits = {}

            for line in file:

                if not line.strip():
                    continue

                parts = line.strip().split(",")

                if parts[0] == "T":
                    self.add_transaction(
                        parts[1],
                        parts[2],
                        parts[3],
                        float(parts[4])
                    )

                elif parts[0] == "B":
                    self.budget_limits[parts[1]] = float(parts[2])


def get_valid_amount(prompt: str) -> float:
    """Repeatedly prompt until the user enters a valid float."""

    while True:
        try:
            amount = float(input(prompt))

            if float("-inf") < amount < float("inf"):
                return amount

            print("Please enter a finite number.")

        except ValueError:
            print("Invalid amount. Please enter a number.")


def main() -> None:

    tracker = BudgetTracker()

    while True:

        print("\n===== FinTrack Menu =====")
        print("1. Load transactions from file")
        print("2. View all transactions")
        print("3. Add a new transaction")
        print("4. Category summary")
        print("5. Monthly spending matrix")
        print("6. Set a budget limit")
        print("7. Find refund/purchase matches")
        print("8. Search for a transaction by date")
        print("9. Export report to file")
        print("10. Save session")
        print("11. Load session")
        print("12. Quit")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            filename = input("Enter filename: ").strip()

            try:
                tracker.load_from_file(filename)
                print("Transactions loaded successfully.")
                print("Total transactions:", len(tracker.transactions))

            except FileNotFoundError:
                print("File not found.")

        elif choice == "2":

            if not tracker.transactions:
                print("No transactions available.")

            for transaction in tracker.transactions:
                print(transaction)

        elif choice == "3":

            date = input("Enter date (MM/DD/YYYY): ").strip()
            description = input("Enter description: ").strip()
            category = input("Enter category: ").strip()
            amount = get_valid_amount("Enter amount: ")

            tracker.add_transaction(date, description, category, amount)

            print("Transaction added successfully.")

        elif choice == "4":

            tracker.print_category_summary()

        elif choice == "5":

            tracker.print_monthly_matrix()

        elif choice == "6":

            category = input("Enter category: ").strip()
            limit = get_valid_amount("Enter monthly budget limit: ")

            if limit < 0:
                print("Budget limit cannot be negative.")

            else:
                tracker.set_budget_limit(category, limit)
                print("Budget limit updated.")

        elif choice == "7":

            matches = tracker.find_refund_matches()

            if not matches:
                print("No refund matches found.")

            for purchase, refund in matches:
                print("\nPurchase:", purchase)
                print("Refund:", refund)

        elif choice == "8":

            date = input("Enter date (MM/DD/YYYY): ").strip()

            try:
                matches = tracker.find_transactions_by_date(date)

                if not matches:
                    print("No transactions found.")

                for transaction in matches:
                    print(transaction)

            except ValueError:
                print("Invalid date format.")

        elif choice == "9":

            filename = input("Enter report filename: ").strip()
            tracker.export_report(filename)

            print("Report exported successfully.")

        elif choice == "10":

            filename = input("Enter save filename: ").strip()
            tracker.save_session(filename)

            print("Session saved successfully.")

        elif choice == "11":

            filename = input("Enter save filename: ").strip()

            try:
                tracker.load_session(filename)
                print("Session loaded successfully.")

            except FileNotFoundError:
                print("File not found.")

        elif choice == "12":

            print("Goodbye!")
            break

        else:

            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
