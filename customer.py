# customer.py
# This file handles Customer Management
# Add new customers and view their purchase history

import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

def open_customer_window():

    window = tk.Tk()
    window.title("Customer Management")
    window.geometry("900x600")
    window.configure(bg="#f0f4f8")

    # --- Title ---
    tk.Label(
        window,
        text="Customer Management",
        font=("Arial", 18, "bold"),
        bg="#8e44ad",
        # Purple color for customer module
        fg="white",
        pady=10
    ).pack(fill="x")

    # --- Input Frame ---
    input_frame = tk.Frame(window, bg="#f0f4f8", pady=10)
    input_frame.pack(fill="x", padx=20)

    # Customer Name
    tk.Label(
        input_frame,
        text="Customer Name:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

    name_entry = tk.Entry(input_frame, width=25, font=("Arial", 11))
    name_entry.grid(row=0, column=1, padx=5, pady=5)
    # Input box for customer name

    # Phone Number
    tk.Label(
        input_frame,
        text="Phone Number:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=2, padx=5, pady=5, sticky="w")

    phone_entry = tk.Entry(input_frame, width=25, font=("Arial", 11))
    phone_entry.grid(row=0, column=3, padx=5, pady=5)
    # Input box for phone number

    # Address
    tk.Label(
        input_frame,
        text="Address:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=1, column=0, padx=5, pady=5, sticky="w")

    address_entry = tk.Entry(input_frame, width=55, font=("Arial", 11))
    address_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="w")
    # columnspan=3 means this input box stretches across 3 columns
    # So address box is wider than other inputs

    # --- Add Customer Function ---
    def add_customer():
        # This function saves a new customer to the database

        name = name_entry.get()
        phone = phone_entry.get()
        address = address_entry.get()
        # Read values from input fields

        if not name or not phone:
            messagebox.showwarning("Warning", "Name and Phone are required!")
            return
        # If name or phone is empty show warning and stop

        conn = get_connection()
        cursor = conn.cursor()

        sql = "INSERT INTO customers (name, phone, address) VALUES (%s, %s, %s)"
        # INSERT INTO saves new customer to customers table

        cursor.execute(sql, (name, phone, address))
        conn.commit()
        # commit() saves permanently to database

        messagebox.showinfo("Success", "Customer Added Successfully!")

        # Clear input fields after saving
        name_entry.delete(0, tk.END)
        phone_entry.delete(0, tk.END)
        address_entry.delete(0, tk.END)
        # delete(0, tk.END) means delete from position 0 to end
        # This clears the input box so user can add next customer

        conn.close()
        load_customers()
        # Refresh table to show new customer

    # --- Add Customer Button ---
    tk.Button(
        input_frame,
        text="Add Customer",
        font=("Arial", 11, "bold"),
        bg="#8e44ad",
        fg="white",
        padx=10,
        command=add_customer
    ).grid(row=1, column=4, padx=10, pady=5)

    # --- Search Frame ---
    search_frame = tk.Frame(window, bg="#f0f4f8", pady=5)
    search_frame.pack(fill="x", padx=20)

    tk.Label(
        search_frame,
        text="Search Customer:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

    search_entry = tk.Entry(search_frame, width=25, font=("Arial", 11))
    search_entry.grid(row=0, column=1, padx=5, pady=5)

    def search_customer():
        # Search customers by name or phone number

        keyword = search_entry.get()

        for row in tree.get_children():
            tree.delete(row)

        conn = get_connection()
        cursor = conn.cursor()

        sql = """SELECT id, name, phone, address 
                 FROM customers 
                 WHERE name LIKE %s OR phone LIKE %s"""
        # OR means search by name OR phone number
        # So user can search either way

        cursor.execute(sql, (f"%{keyword}%", f"%{keyword}%"))
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", "end", values=row)
        conn.close()

    tk.Button(
        search_frame,
        text="Search",
        font=("Arial", 11, "bold"),
        bg="#8e44ad",
        fg="white",
        padx=10,
        command=search_customer
    ).grid(row=0, column=2, padx=5, pady=5)

    # --- View Purchase History ---
    def view_history():
        # This function shows all bills/purchases of a selected customer
        # User must click on a customer row first then click this button

        selected = tree.focus()
        # focus() gets the currently selected row in the table

        if not selected:
            messagebox.showwarning("Warning", "Please select a customer first!")
            return
        # If no row selected show warning

        customer = tree.item(selected)["values"]
        # item() gets the data of selected row
        # ["values"] gets the actual values like (1, "John", "9876543210")

        customer_id = customer[0]
        customer_name = customer[1]
        # customer[0] is ID, customer[1] is name

        # Open history window
        history_window = tk.Toplevel(window)
        # Toplevel creates a new window on top of existing window
        # Unlike tk.Tk() which creates completely new window

        history_window.title(f"Purchase History - {customer_name}")
        # f"" is called f-string — it lets us put variables inside text
        # So title will show like "Purchase History - John"

        history_window.geometry("700x400")
        history_window.configure(bg="#f0f4f8")

        tk.Label(
            history_window,
            text=f"Purchase History of {customer_name}",
            font=("Arial", 14, "bold"),
            bg="#8e44ad",
            fg="white",
            pady=8
        ).pack(fill="x")

        # History Table
        hist_columns = ("Bill ID", "Date", "Total Amount")
        hist_tree = ttk.Treeview(
            history_window,
            columns=hist_columns,
            show="headings",
            height=12
        )

        for col in hist_columns:
            hist_tree.heading(col, text=col)
            hist_tree.column(col, width=200)

        hist_tree.pack(fill="both", expand=True, padx=20, pady=10)

        # Load this customer's bills from database
        conn = get_connection()
        cursor = conn.cursor()

        sql = """SELECT id, bill_date, total_amount 
                 FROM bills 
                 WHERE customer_id = %s
                 ORDER BY bill_date DESC"""
        

        cursor.execute(sql, (customer_id,))
        rows = cursor.fetchall()

        if len(rows) == 0:
            tk.Label(
                history_window,
                text="No purchase history found for this customer",
                font=("Arial", 11),
                bg="#f0f4f8",
                fg="#e74c3c"
            ).pack(pady=10)
        else:
            for row in rows:
                hist_tree.insert("", "end", values=row)

        conn.close()

    tk.Button(
        search_frame,
        text="View Purchase History",
        font=("Arial", 11, "bold"),
        bg="#2d86d4",
        fg="white",
        padx=10,
        command=view_history
    ).grid(row=0, column=3, padx=10, pady=5)

    # --- Customer Table ---
    table_frame = tk.Frame(window, bg="#f0f4f8")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("ID", "Customer Name", "Phone", "Address")

    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=200)

    tree.pack(fill="both", expand=True)

    def load_customers():
        # Load all customers from database and show in table

        for row in tree.get_children():
            tree.delete(row)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, phone, address FROM customers")
        rows = cursor.fetchall()
        for row in rows:
            tree.insert("", "end", values=row)
        conn.close()

    load_customers()
    # Load customers when window opens

    window.mainloop()

