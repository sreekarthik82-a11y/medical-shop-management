
import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection
from datetime import date

def open_billing_window():

    window = tk.Tk()
    window.title("Billing System")
    window.geometry("1000x700")
    window.configure(bg="#f0f4f8")

    # --- Title ---
    tk.Label(
        window,
        text="Billing System",
        font=("Arial", 18, "bold"),
        bg="#c0392b",
        # Red color for billing module
        fg="white",
        pady=10
    ).pack(fill="x")

    # --- Customer Selection Frame ---
    cust_frame = tk.Frame(window, bg="#f0f4f8", pady=10)
    cust_frame.pack(fill="x", padx=20)

    tk.Label(
        cust_frame,
        text="Select Customer:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

    customer_dropdown = ttk.Combobox(
        cust_frame,
        width=30,
        font=("Arial", 11),
        state="readonly"
    )
    customer_dropdown.set("")
    customer_dropdown.grid(row=0, column=1, padx=5, pady=5)

    # Load customers into dropdown
    def load_customers():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, phone FROM customers")
        rows = cursor.fetchall()
        conn.close()

        customer_dropdown["values"] = [f"{row[0]} - {row[1]} ({row[2]})" for row in rows]
        
    load_customers()

    # --- Medicine Selection Frame ---
    med_frame = tk.Frame(window, bg="#f0f4f8", pady=5)
    med_frame.pack(fill="x", padx=20)

    tk.Label(
        med_frame,
        text="Select Medicine:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

    medicine_var = tk.StringVar()
    medicine_dropdown = ttk.Combobox(
        med_frame,
        width=30,
        font=("Arial", 11),
        state="readonly"
    )
    medicine_dropdown.set("")
    medicine_dropdown.grid(row=0, column=1, padx=5, pady=5)

    # Load medicines into dropdown
    def load_medicines():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, unit_price, stock_qty FROM medicines WHERE stock_qty > 0")
        rows = cursor.fetchall()
        conn.close()
        medicine_dropdown["values"] = [f"{row[0]} - {row[1]} (Rs.{row[2]}) Stock:{row[3]}" for row in rows]

    load_medicines()

    tk.Label(
        med_frame,
        text="Quantity:",
        bg="#f0f4f8",
        font=("Arial", 11)
    ).grid(row=0, column=2, padx=5, pady=5, sticky="w")

    qty_entry = tk.Entry(med_frame, width=8, font=("Arial", 11))
    qty_entry.grid(row=0, column=3, padx=5, pady=5)

    # --- Bill Items List ---
    # This list stores medicines added to current bill
    # before saving to database
    bill_items = []
    # bill_items is an empty list — we will add medicines to it

    def add_to_bill():
        # This function adds a medicine to the current bill
        # It does NOT save to database yet
        # Just adds to our temporary bill_items list

        medicine = medicine_dropdown.get()
        qty = qty_entry.get()
        # Read selected medicine and quantity

        if medicine == "" or medicine == "Select Medicine" or not qty:
            messagebox.showwarning("Warning", "Please select medicine and quantity!")
            return
        # More specific check
        # Checks if dropdown is truly empty or not selected

        try:
            qty = int(qty)
            # int() converts text to whole number
            # "5" becomes 5
        except:
            messagebox.showwarning("Warning", "Quantity must be a number!")
            return

        # Extract medicine details from dropdown text
        med_id = int(medicine.split(" - ")[0])
       

        med_name = medicine.split(" - ")[1].split(" (Rs.")[0]
        # Gets medicine name from dropdown text

        price_part = medicine.split("Rs.")[1].split(")")[0]
        unit_price = float(price_part)
        # float() converts text to decimal number
        # "10.5" becomes 10.5

        stock_part = int(medicine.split("Stock:")[1])
        # Gets stock quantity from dropdown text

        if qty > stock_part:
            messagebox.showwarning("Warning", f"Only {stock_part} units available in stock!")
            return
        # Check if requested quantity is available in stock

        total = qty * unit_price
        
        bill_items.append({
            "med_id": med_id,
            "name": med_name,
            "qty": qty,
            "unit_price": unit_price,
            "total": total
        })
        
        bill_tree.insert("", "end", values=(
            med_name, qty, f"Rs.{unit_price}", f"Rs.{total}"
        ))

        # Update grand total
        update_total()

        # Clear quantity entry
        qty_entry.delete(0, tk.END)

    tk.Button(
        med_frame,
        text="Add to Bill",
        font=("Arial", 11, "bold"),
        bg="#c0392b",
        fg="white",
        padx=10,
        command=add_to_bill
    ).grid(row=0, column=4, padx=10, pady=5)

    # --- Bill Items Table ---
    bill_frame = tk.Frame(window, bg="#f0f4f8")
    bill_frame.pack(fill="both", expand=True, padx=20, pady=5)

    bill_columns = ("Medicine Name", "Quantity", "Unit Price", "Total")
    bill_tree = ttk.Treeview(
        bill_frame,
        columns=bill_columns,
        show="headings",
        height=10
    )

    for col in bill_columns:
        bill_tree.heading(col, text=col)
        bill_tree.column(col, width=220)

    bill_tree.pack(fill="both", expand=True)

    # --- Total Frame ---
    total_frame = tk.Frame(window, bg="#f0f4f8", pady=5)
    total_frame.pack(fill="x", padx=20)

    total_label = tk.Label(
        total_frame,
        text="Grand Total: Rs. 0.00",
        font=("Arial", 14, "bold"),
        bg="#f0f4f8",
        fg="#c0392b"
    )
    total_label.pack(side="right", padx=20)
    # side="right" places label on the right side

    def update_total():
        # Calculate and show grand total of all bill items

        grand_total = sum(item["total"] for item in bill_items)
        
        total_label.config(text=f"Grand Total: Rs. {grand_total:.2f}")
       
    def load_bill_data():

    
        for row in bill_tree.get_children():
            bill_tree.delete(row)

        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT m.name,
                   bi.quantity,
                   bi.unit_price,
                  (bi.quantity * bi.unit_price) AS total
            FROM bill_items bi
            JOIN medicines m ON bi.medicine_id = m.id
        """

        cursor.execute(query)

        rows = cursor.fetchall()

        for row in rows:
            bill_tree.insert("", "end", values=(
                row[0],
                row[1],
                f"Rs.{row[2]}",
                f"Rs.{row[3]}"
           ))

        conn.close()
    
    def save_bill():
        
        customer = customer_dropdown.get()
        # Get selected customer from dropdown

        if customer=="":
            messagebox.showwarning("Warning", "Please select a customer!")
            return

        if len(bill_items) == 0:
            messagebox.showwarning("Warning", "Please add at least one medicine!")
            return
        # len() counts items in the list
        # If 0 items no point saving empty bill

        customer_id = int(customer.split(" - ")[0])
        # Extract customer ID from dropdown text

        grand_total = sum(item["total"] for item in bill_items)

        conn = get_connection()
        cursor = conn.cursor()

        # Step 1 — Save bill to bills table
        sql_bill = "INSERT INTO bills (customer_id, total_amount) VALUES (%s, %s)"
        cursor.execute(sql_bill, (customer_id, grand_total))
        conn.commit()

        bill_id = cursor.lastrowid
        # lastrowid gives us the ID of the bill we just saved
        # We need this ID to save bill items

        # Step 2 — Save each medicine to bill_items table
        for item in bill_items:
            sql_item = """INSERT INTO bill_items 
                         (bill_id, medicine_id, quantity, unit_price)
                         VALUES (%s, %s, %s, %s)"""
            cursor.execute(sql_item, (
                bill_id,
                item["med_id"],
                item["qty"],
                item["unit_price"]
            ))

            # Step 3 — Reduce stock quantity
            sql_stock = "UPDATE medicines SET stock_qty = stock_qty - %s WHERE id = %s"
            # stock_qty - %s means subtract sold quantity from current stock
            # For example if stock was 100 and sold 5, new stock = 95
            cursor.execute(sql_stock, (item["qty"], item["med_id"]))

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            f"Bill saved successfully!\nBill ID: {bill_id}\nTotal: Rs.{grand_total:.2f}"
        )
        # \n means new line in the popup message

        # Clear bill after saving
        bill_items.clear()
        # clear() removes all items from the list
        update_total()
        load_bill_data()
        load_medicines()
        customer_dropdown.set("")
        # Reload medicines to show updated stock quantities

    # --- Save Bill Button ---
    tk.Button(
        total_frame,
        text="Save Bill",
        font=("Arial", 13, "bold"),
        bg="#27ae60",
        fg="white",
        padx=20,
        pady=5,
        command=save_bill
    ).pack(side="right", padx=10)

    # --- Clear Bill Button ---
    def clear_bill():
        # This function clears the current bill without saving
        bill_items.clear()
        for row in bill_tree.get_children():
            bill_tree.delete(row)
        update_total()
        messagebox.showinfo("Cleared", "Bill cleared successfully!")

    tk.Button(
        total_frame,
        text="Clear Bill",
        font=("Arial", 13, "bold"),
        bg="#e67e22",
        fg="white",
        padx=20,
        pady=5,
        command=clear_bill
    ).pack(side="right", padx=5)
    load_bill_data()
    window.mainloop()
