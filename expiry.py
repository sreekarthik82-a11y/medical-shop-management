
import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection
from datetime import date
# date library helps us work with today's date
# We use it to calculate how many days until expiry

def open_expiry_window():

    window = tk.Tk()
    window.title("Expiry Alert")
    window.geometry("900x600")
    window.configure(bg="#f0f4f8")

    # --- Title ---
    tk.Label(
        window,
        text="Expiry Alert System",
        font=("Arial", 18, "bold"),
        bg="#e67e22",
        # Orange color for expiry/warning module
        fg="white",
        pady=10
    ).pack(fill="x")

    # --- Button Frame ---
    btn_frame = tk.Frame(window, bg="#f0f4f8", pady=10)
    btn_frame.pack(fill="x", padx=20)

    def show_expiry_30():
        # Shows medicines expiring within 30 days
        load_expiry(30)

    def show_expiry_60():
        # Shows medicines expiring within 60 days
        load_expiry(60)

    def show_expired():
        # Shows medicines that have ALREADY expired
        load_expiry(0)

    tk.Button(
        btn_frame,
        text="Expiring in 30 Days",
        font=("Arial", 11, "bold"),
        bg="#e74c3c",
        fg="white",
        padx=10,
        command=show_expiry_30
    ).grid(row=0, column=0, padx=5, pady=5)
    # Red button — most urgent alert

    tk.Button(
        btn_frame,
        text="Expiring in 60 Days",
        font=("Arial", 11, "bold"),
        bg="#e67e22",
        fg="white",
        padx=10,
        command=show_expiry_60
    ).grid(row=0, column=1, padx=5, pady=5)
    # Orange button — moderate alert

    tk.Button(
        btn_frame,
        text="Already Expired",
        font=("Arial", 11, "bold"),
        bg="#7f8c8d",
        fg="white",
        padx=10,
        command=show_expired
    ).grid(row=0, column=2, padx=5, pady=5)
    # Grey button — already expired medicines

    tk.Button(
        btn_frame,
        text="Show All Medicines",
        font=("Arial", 11, "bold"),
        bg="#27ae60",
        fg="white",
        padx=10,
        command=lambda: load_expiry(9999)
        # lambda is a shortcut to write a small function in one line
        # 9999 days means show all medicines
    ).grid(row=0, column=3, padx=5, pady=5)

    # --- Expiry Table ---
    table_frame = tk.Frame(window, bg="#f0f4f8")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Medicine Name", "Batch No", 
               "Stock Qty", "Expiry Date", "Days Left")
    # "Days Left" column shows how many days until expiry

    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=140)

    tree.pack(fill="both", expand=True)

    def load_expiry(days):
        # This function loads medicines based on expiry days
        # "days" parameter controls which medicines to show
        # days=30 means show medicines expiring within 30 days
        # days=0 means show already expired medicines

        for row in tree.get_children():
            tree.delete(row)
        # Clear existing rows first

        conn = get_connection()
        cursor = conn.cursor()

        today = date.today()
        # date.today() gets today's date automatically
        # For example: 2024-01-15

        if days == 0:
            # Show already expired medicines
            sql = """SELECT id, name, batch_no, stock_qty, expiry_date 
                     FROM medicines 
                     WHERE expiry_date < %s
                     ORDER BY expiry_date ASC"""
            # WHERE expiry_date < today means already expired
            # ORDER BY expiry_date ASC means oldest expiry shown first
            cursor.execute(sql, (today,))
        else:
            # Show medicines expiring within given days
            sql = """SELECT id, name, batch_no, stock_qty, expiry_date 
                     FROM medicines 
                     WHERE expiry_date BETWEEN %s AND DATE_ADD(%s, INTERVAL %s DAY)
                     ORDER BY expiry_date ASC"""
            # BETWEEN means expiry date is between today and today+days
            # DATE_ADD adds days to today's date
            # For example DATE_ADD(today, INTERVAL 30 DAY) = 30 days from today
            cursor.execute(sql, (today, today, days))

        rows = cursor.fetchall()

        if len(rows) == 0:
            messagebox.showinfo("All Good!", "No medicines found in this category!")
        else:
            for row in rows:
                expiry_date = row[4]
                # row[4] is the expiry date (5th column, index starts at 0)

                days_left = (expiry_date - today).days
                # Calculate how many days between today and expiry date
                # For example expiry=2024-02-15, today=2024-01-15
                # days_left = 31 days

                tree.insert("", "end", values=(
                    row[0],   # ID
                    row[1],   # Name
                    row[2],   # Batch No
                    row[3],   # Stock Qty
                    row[4],   # Expiry Date
                    days_left # Days Left — calculated above
                ))

            messagebox.showwarning(
                "Expiry Alert!",
                f"{len(rows)} medicines found!"
            )

        conn.close()

    load_expiry(60)
    # When window opens automatically show medicines
    # expiring within 60 days

    window.mainloop()

