import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime

# ========================================
# STEP 1: SETUP DATABASE
# ========================================
def setup_database():
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            category TEXT,
            amount REAL,
            description TEXT
        )
    ''')
    conn.commit()
    conn.close()

setup_database()  # Run once

# ========================================
# STEP 2: MAIN APP CLASS
# ========================================
class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("400x200")
        self.root.configure(bg="#f0f0f0")

        # Title Label
        tk.Label(root, text="EXPENSE TRACKER", font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=10)

        # Buttons
        tk.Button(root, text="Add Expense", command=self.add_expense, width=20, bg="#4CAF50", fg="white").pack(pady=5)
        tk.Button(root, text="View Expenses", command=self.view_expenses, width=20, bg="#2196F3", fg="white").pack(pady=5)
        tk.Button(root, text="See Total", command=self.see_total, width=20, bg="#FF9800", fg="white").pack(pady=5)
        tk.Button(root, text="Exit", command=root.quit, width=20, bg="#f44336", fg="white").pack(pady=5)

    # ========================================
    # STEP 3: ADD EXPENSE
    # ========================================
    def add_expense(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add New Expense")
        add_window.geometry("350x300")
        add_window.configure(bg="#ffffff")

        # Form Fields
        tk.Label(add_window, text="Date (YYYY-MM-DD):", bg="#ffffff").pack(pady=5)
        date_entry = tk.Entry(add_window, width=30)
        date_entry.pack()
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        tk.Label(add_window, text="Category:", bg="#ffffff").pack(pady=5)
        category_entry = tk.Entry(add_window, width=30)
        category_entry.pack()

        tk.Label(add_window, text="Amount:", bg="#ffffff").pack(pady=5)
        amount_entry = tk.Entry(add_window, width=30)
        amount_entry.pack()

        tk.Label(add_window, text="Description:", bg="#ffffff").pack(pady=5)
        description_entry = tk.Entry(add_window, width=30)
        description_entry.pack()

        def save_expense():
            date = date_entry.get().strip()
            category = category_entry.get().strip()
            amount_str = amount_entry.get().strip()
            description = description_entry.get().strip()

            if not date or not category or not amount_str:
                messagebox.showerror("Error", "Please fill Date, Category, and Amount!")
                return

            try:
                amount = float(amount_str)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Amount must be a positive number!")
                return

            conn = sqlite3.connect('expenses.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
                           (date, category, amount, description))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", f"₹{amount} added to {category}!")
            add_window.destroy()

        tk.Button(add_window, text="Save Expense", command=save_expense, bg="#4CAF50", fg="white").pack(pady=15)

    # ========================================
    # STEP 4: VIEW EXPENSES
    # ========================================
    def view_expenses(self):
        view_window = tk.Toplevel(self.root)
        view_window.title("All Expenses")
        view_window.geometry("700x500")

        tree = ttk.Treeview(view_window, columns=("ID", "Date", "Category", "Amount", "Description"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Date", text="Date")
        tree.heading("Category", text="Category")
        tree.heading("Amount", text="Amount")
        tree.heading("Description", text="Description")

        tree.column("ID", width=50)
        tree.column("Date", width=100)
        tree.column("Category", width=120)
        tree.column("Amount", width=100)
        tree.column("Description", width=200)

        tree.pack(fill="both", expand=True, padx=10, pady=10)

        conn = sqlite3.connect('expenses.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", "end", values=row)
        conn.close()

        # Delete Button
        def delete_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select", "Please select an expense to delete!")
                return
            item = tree.item(selected[0])
            expense_id = item['values'][0]

            if messagebox.askyesno("Delete", "Delete this expense?"):
                conn = sqlite3.connect('expenses.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
                conn.commit()
                conn.close()
                tree.delete(selected)
                messagebox.showinfo("Deleted", "Expense removed!")

        tk.Button(view_window, text="Delete Selected", command=delete_selected, bg="#f44336", fg="white").pack(pady=5)

    # ========================================
    # STEP 5: SEE TOTAL
    # ========================================
    def see_total(self):
        conn = sqlite3.connect('expenses.db')
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(amount) FROM expenses")
        total = cursor.fetchone()[0]
        conn.close()
        total = total or 0
        messagebox.showinfo("Total Expenses", f"Total Spent: ₹{total:,.2f}")

# ========================================
# STEP 6: RUN THE APP
# ========================================
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()