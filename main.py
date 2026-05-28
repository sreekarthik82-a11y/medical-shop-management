# main.py
# This is the MAIN file of the entire project
# It shows the main menu with buttons to open each module
# This is the file you will run every day to start the application

import tkinter as tk
from tkinter import messagebox

# Import all modules we built
from medicine import open_medicine_window
from stock import open_stock_window
from expiry import open_expiry_window
from customer import open_customer_window
from billing import open_billing_window
# Each import brings the window function from each file
# So we can call them when buttons are clicked

# ---- Before opening each module window ----
# We need to remove the last line from each module file
# Because each file currently opens on its own
# In main menu we will control when each window opens
# (I will explain this below)

def main_menu():

    window = tk.Tk()
    window.title("Medical Shop Management System")
    window.geometry("600x500")
    window.configure(bg="#f0f4f8")
    window.resizable(False, False)
    # resizable(False, False) means window cannot be resized
    # First False = width fixed, Second False = height fixed

    # --- Title ---
    tk.Label(
        window,
        text="Medical Shop",
        font=("Arial", 24, "bold"),
        bg="#2d86d4",
        fg="white",
        pady=5
    ).pack(fill="x")

    tk.Label(
        window,
        text="Management System",
        font=("Arial", 16),
        bg="#2d86d4",
        fg="white",
        pady=5
    ).pack(fill="x")

    # --- Date Label ---
    from datetime import date
    today = date.today().strftime("%d %B %Y")
    # strftime formats date into readable text
    # For example 2024-01-15 becomes "15 January 2024"

    tk.Label(
        window,
        text=f"Today: {today}",
        font=("Arial", 11),
        bg="#f0f4f8",
        fg="#555555",
        pady=8
    ).pack()

    # --- Buttons Frame ---
    btn_frame = tk.Frame(window, bg="#f0f4f8")
    btn_frame.pack(pady=20)

    # Button style settings
    # We store common button settings in a dictionary
    # So we don't repeat same settings for every button
    btn_style = {
        "font": ("Arial", 13, "bold"),
        "fg": "white",
        "width": 25,
        "height": 2,
        "bd": 0,
        # bd=0 means no border around button
        "cursor": "hand2"
        # cursor="hand2" means mouse pointer changes to hand when hovering
    }

    # Medicine Management Button
    tk.Button(
        btn_frame,
        text="💊  Medicine Management",
        bg="#2d86d4",
        command=open_medicine_window,
        **btn_style
        # **btn_style means apply all settings from btn_style dictionary
        # This is called "unpacking" a dictionary
    ).pack(pady=8)

    # Stock Management Button
    tk.Button(
        btn_frame,
        text="📦  Stock Management",
        bg="#27ae60",
        command=open_stock_window,
        **btn_style
    ).pack(pady=8)

    # Expiry Alert Button
    tk.Button(
        btn_frame,
        text="⚠️  Expiry Alert",
        bg="#e67e22",
        command=open_expiry_window,
        **btn_style
    ).pack(pady=8)

    # Customer Management Button
    tk.Button(
        btn_frame,
        text="👥  Customer Management",
        bg="#8e44ad",
        command=open_customer_window,
        **btn_style
    ).pack(pady=8)

    # Billing System Button
    tk.Button(
        btn_frame,
        text="🧾  Billing System",
        bg="#c0392b",
        command=open_billing_window,
        **btn_style
    ).pack(pady=8)

    # Exit Button
    tk.Button(
        btn_frame,
        text="❌  Exit",
        bg="#7f8c8d",
        command=window.destroy,
        # destroy() closes the window completely
        **btn_style
    ).pack(pady=8)

    window.mainloop()

main_menu()