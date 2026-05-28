import tkinter as tk
from  tkinter import ttk, messagebox
from connection import get_connection

def open_medicine_window():
    window = tk.Tk()
    window.title("Medicine Management")
    window.geometry("900x600")
    window.configure(bg="#FFF5F5")

    #----Title label---
    title_label = tk.Label(
        window,
        text="MEDICINE MANAGEMENT ☤ ",
        font=("Arial",18,"bold"),
        fg="#60ebf5",
        pady=10
    )
    title_label.pack(fill="x")

    #input frame
    # --- Input Frame ---
    input_frame = tk.Frame(window, bg="#f2fb48", pady=10)
    # Frame is like a container/box to group related widgets together
    # We put all input fields inside this frame
    
    input_frame.pack(fill="x", padx=20)
    # padx=20 means 20 pixels space on left and right

    # Medicine Name
    tk.Label(input_frame, text="Medicine Name:", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
    # Label shows text on screen
    # grid() places it in row 0, column 0 (like a table position)
    # sticky="w" means align to the left (west)
    
    name_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    # Entry is a text input box where user types
    # width=20 means 20 characters wide
    name_entry.grid(row=0, column=1, padx=5, pady=5)

    # Manufacturer
    tk.Label(input_frame, text="Manufacturer:", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=0, column=2, padx=5, pady=5, sticky="w")
    mfr_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    mfr_entry.grid(row=0, column=3, padx=5, pady=5)

    # Category
    tk.Label(input_frame, text="Category:", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
    category_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    category_entry.grid(row=1, column=1, padx=5, pady=5)

    # Price
    tk.Label(input_frame, text="Unit Price:", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=1, column=2, padx=5, pady=5, sticky="w")
    price_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    price_entry.grid(row=1, column=3, padx=5, pady=5)

    # Stock Quantity
    tk.Label(input_frame, text="Stock Qty:", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=2, column=0, padx=5, pady=5, sticky="w")
    qty_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    qty_entry.grid(row=2, column=1, padx=5, pady=5)

    # Expiry Date
    tk.Label(input_frame, text="Expiry Date (YYYY-MM-DD):", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=2, column=2, padx=5, pady=5, sticky="w")
    expiry_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    expiry_entry.grid(row=2, column=3, padx=5, pady=5)

    # Batch Number
    tk.Label(input_frame, text="Batch No:", 
             bg="#60ebf5", font=("Arial", 11)).grid(row=3, column=0, padx=5, pady=5, sticky="w")
    batch_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
    batch_entry.grid(row=3, column=1, padx=5, pady=5)

    def add_medicine():
        # This function runs when user clicks "Add Medicine" button
        # It reads what the user typed and saves it to MySQL

        conn = get_connection()
        # Connect to database

        cursor = conn.cursor()
        # cursor is like a pen that writes/reads data in MySQL

        sql = """INSERT INTO medicines 
                 (name, manufacturer, category, unit_price, 
                  stock_qty, expiry_date, batch_no)
                 VALUES (%s, %s, %s, %s, %s, %s, %s)"""
        # INSERT INTO means add a new row to the medicines table
        # VALUES (%s, %s...) — %s are placeholders for actual values
        # This is safe — prevents hackers from injecting bad SQL

        values = (
            name_entry.get(),      # get() reads what user typed
            mfr_entry.get(),
            category_entry.get(),
            price_entry.get(),
            qty_entry.get(),
            expiry_entry.get(),
            batch_entry.get()
        )
        # We collect all the values from input fields into a tuple

        cursor.execute(sql, values)
        # Execute means run the SQL command with our values

        conn.commit()
        # commit() saves the data permanently to the database
        # Without commit, data is not saved

        messagebox.showinfo("Success", "Medicine Added Successfully!")
        # Shows a popup message saying it worked

        conn.close()
        # Close the database connection — good practice

        load_medicines()
        # Refresh the table below to show the new medicine

    # Add Medicine Button
    add_btn = tk.Button(
        input_frame,
        text="Add Medicine",
        font=("Arial", 11, "bold"),
        bg="#60ebf5",
        fg="white",
        padx=10,
        command=add_medicine
        # command= tells which function to run when button is clicked
    )
    add_btn.grid(row=3, column=2, columnspan=2, pady=10)

    # --- Medicine Table ---
    table_frame = tk.Frame(window, bg="#070707")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)
    # fill="both" means stretch in both directions
    # expand=True means use all available space

    columns = ("ID", "Name", "Manufacturer", "Category", 
                "Price", "Stock", "Expiry", "Batch")
    # These are the column headers for our table

    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
    # Treeview is a table widget in tkinter
    # columns= sets the columns
    # show="headings" means only show column headers, not the tree icons
    # height=12 means show 12 rows at a time

    # Set each column heading and width
    for col in columns:
        tree.heading(col, text=col)
        # Sets the header text for each column
        tree.column(col, width=110)
        # Sets the width of each column

    tree.pack(fill="both", expand=True)
    # Place the table on screen

    def load_medicines():
        # This function reads all medicines from MySQL
        # and displays them in the table

        for row in tree.get_children():
            tree.delete(row)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, manufacturer, category, unit_price, stock_qty, expiry_date, batch_no FROM medicines")
        # SELECT means read data from the table
        # We select specific columns we want to show

        rows = cursor.fetchall()
        # fetchall() gets all the results as a list

        for row in rows:
            tree.insert("", "end", values=row)
            # insert() adds each row to the table
            # "" means no parent (it's a top level row)
            # "end" means add at the bottom

        conn.close()

    load_medicines()
    # Call this function when window opens to show existing medicines

    window.mainloop()
    # mainloop() keeps the window open and waiting for user actions
    # Without this, the window would open and immediately close


