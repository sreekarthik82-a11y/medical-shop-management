# stock.py
# This file handles Stock Management
# It shows current stock levels and alerts for low stock medicines

import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

def open_stock_window():

    window = tk.Tk()
    window.title("Stock Management")
    window.geometry("900x600")
    window.configure(bg="#f0f4f8")

    # --- Title ---
    tk.Label(
        window,
        text="Stock Management",
        font=("Arial", 18, "bold"),
        bg="#27ae60",
        # Green color for stock module
        fg="white",
        pady=10
    ).pack(fill="x")

    # --- Search Frame ---
    search_frame = tk.Frame(window, bg="#f0f4f8", pady=10)
    search_frame.pack(fill="x", padx=20)

    tk.Label(
        search_frame,
        text="Search Medicine:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=0, padx=5, pady=5, sticky="w")
    # Label for search box

    search_entry = tk.Entry(search_frame, width=25, font=("Arial", 11))
    search_entry.grid(row=0, column=1, padx=5, pady=5)
    # Input box where user types medicine name to search

    def search_medicine():
        # This function searches medicines by name
        # It reads what user typed and finds matching medicines

        keyword = search_entry.get()
        # get() reads what user typed in search box

        for row in tree.get_children():
            tree.delete(row)
        # Clear existing table rows before showing new results

        conn = get_connection()
        cursor = conn.cursor()

        sql = "SELECT id, name, stock_qty, reorder_level, expiry_date FROM medicines WHERE name LIKE %s"
        # LIKE means search for partial match
        # For example searching "para" will find "Paracetamol"

        cursor.execute(sql, (f"%{keyword}%",))
        # %keyword% means match anything before or after the keyword

        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", "end", values=row)
        conn.close()

    tk.Button(
        search_frame,
        text="Search",
        font=("Arial", 11, "bold"),
        bg="#27ae60",
        fg="white",
        padx=10,
        command=search_medicine
    ).grid(row=0, column=2, padx=5, pady=5)
    # Search button — runs search_medicine function when clicked

    # --- Update Stock Frame ---
    update_frame = tk.Frame(window, bg="#f0f4f8", pady=5)
    update_frame.pack(fill="x", padx=20)

    tk.Label(
        update_frame,
        text="Medicine ID:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=0, padx=5, pady=5, sticky="w")
    # Label for Medicine ID input

    id_entry = tk.Entry(update_frame, width=10, font=("Arial", 11))
    id_entry.grid(row=0, column=1, padx=5, pady=5)
    # User types the ID of medicine they want to update stock for

    tk.Label(
        update_frame,
        text="New Stock Qty:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=2, padx=5, pady=5, sticky="w")

    new_qty_entry = tk.Entry(update_frame, width=10, font=("Arial", 11))
    new_qty_entry.grid(row=0, column=3, padx=5, pady=5)
    # User types the new quantity to update

    def update_stock():
        # This function updates the stock quantity of a medicine
        # User enters Medicine ID and new quantity

        med_id = id_entry.get()
        new_qty = new_qty_entry.get()
        # Read values from input fields

        if not med_id or not new_qty:
            messagebox.showwarning("Warning", "Please enter Medicine ID and New Quantity!")
            return
        # If either field is empty show a warning
        # "return" stops the function from continuing

        conn = get_connection()
        cursor = conn.cursor()

        sql = "UPDATE medicines SET stock_qty = %s WHERE id = %s"
        # UPDATE means change existing data in the table
        # SET stock_qty = new value WHERE id matches

        cursor.execute(sql, (new_qty, med_id))
        conn.commit()
        # commit() saves the changes permanently

        messagebox.showinfo("Success", "Stock Updated Successfully!")
        conn.close()
        load_stock()
        # Refresh table to show updated stock

    tk.Button(
        update_frame,
        text="Update Stock",
        font=("Arial", 11, "bold"),
        bg="#27ae60",
        fg="white",
        padx=10,
        command=update_stock
    ).grid(row=0, column=4, padx=10, pady=5)

    # --- Low Stock Alert Button ---
    def show_low_stock():
        # This function shows only medicines whose stock
        # is below their reorder level
        # For example if reorder level is 10 and stock is 5 — it shows alert

        for row in tree.get_children():
            tree.delete(row)
        # Clear table first

        conn = get_connection()
        cursor = conn.cursor()

        sql = "SELECT id, name, stock_qty, reorder_level, expiry_date FROM medicines WHERE stock_qty <= reorder_level"
        # WHERE stock_qty <= reorder_level means
        # only show medicines where stock is low

        cursor.execute(sql)
        rows = cursor.fetchall()

        if len(rows) == 0:
            messagebox.showinfo("Good News!", "All medicines have sufficient stock!")
            # If no low stock medicines found show good news message
        else:
            for row in rows:
                tree.insert("", "end", values=row)
            messagebox.showwarning("Low Stock Alert!", f"{len(rows)} medicines are running low!")
            # len(rows) counts how many low stock medicines found
            # Show warning with the count

        conn.close()

    tk.Button(
        search_frame,
        text="Show Low Stock Alert",
        font=("Arial", 11, "bold"),
        bg="#e74c3c",
        # Red color for alert button
        fg="white",
        padx=10,
        command=show_low_stock
    ).grid(row=0, column=3, padx=10, pady=5)

    # --- Stock Table ---
    table_frame = tk.Frame(window, bg="#f0f4f8")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Medicine Name", "Stock Qty", "Reorder Level", "Expiry Date")
    # These are the column headers for stock table

    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=160)

    tree.pack(fill="both", expand=True)

    def load_stock():
        # This function loads all medicines with their stock details
        # from MySQL and shows them in the table

        for row in tree.get_children():
            tree.delete(row)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, stock_qty, reorder_level, expiry_date FROM medicines")
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", "end", values=row)
        conn.close()

    load_stock()
    # Load stock data when window opens

    window.mainloop()

