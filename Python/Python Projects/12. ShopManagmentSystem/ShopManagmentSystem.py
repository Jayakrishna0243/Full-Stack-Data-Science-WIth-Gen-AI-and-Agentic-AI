
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

# ---------------- DATABASE ----------------

DATABASE = "Proj_Database.csv"

FIELDS = [
    "Item Name",
    "Price",
    "Quantity",
    "Category",
    "Discount"
]


def initialize_database():
    if not os.path.exists(DATABASE):
        with open(DATABASE, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(FIELDS)


def read_database():
    initialize_database()

    with open(DATABASE, "r", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def save_database(items):
    with open(DATABASE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(items)


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()

root.title("Shop Management System - Mr Jai")
root.geometry("1050x650")
root.configure(bg="#e3f4f1")
root.resizable(False, False)

# ---------------- VARIABLES ----------------

entries = {}

# ---------------- FUNCTIONS ----------------

def clear_fields():

    for entry in entries.values():
        entry.delete(0, tk.END)

    search_entry.delete(0, tk.END)


def get_item_details():

    item = {}

    item["Item Name"] = entries["Item Name"].get().strip()
    item["Price"] = entries["Price"].get().strip()
    item["Quantity"] = entries["Quantity"].get().strip()
    item["Category"] = entries["Category"].get().strip()
    item["Discount"] = entries["Discount"].get().strip()

    if any(value == "" for value in item.values()):
        messagebox.showwarning(
            "Input Error",
            "Please fill in all fields."
        )
        return None

    try:
        price = float(item["Price"])
        quantity = int(item["Quantity"])
        discount = float(item["Discount"])

        if price < 0:
            raise ValueError("Price cannot be negative.")

        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")

        if not 0 <= discount <= 100:
            raise ValueError("Discount must be between 0 and 100.")

        item["Price"] = f"{price:.2f}"
        item["Quantity"] = str(quantity)
        item["Discount"] = str(discount)

    except ValueError as error:
        messagebox.showerror(
            "Invalid Input",
            str(error) or "Enter valid numeric values."
        )
        return None

    return item


# ---------------- ADD ITEM ----------------

def add_item():

    item = get_item_details()

    if item is None:
        return

    items = read_database()

    for existing in items:

        if existing["Item Name"].casefold() == item["Item Name"].casefold():

            messagebox.showwarning(
                "Duplicate Item",
                "This item already exists."
            )
            return

    items.append(item)

    save_database(items)

    clear_fields()
    refresh_database()

    messagebox.showinfo(
        "Success",
        "Item added successfully!"
    )


# ---------------- DELETE ITEM ----------------

def delete_item():

    item_name = entries["Item Name"].get().strip()

    if not item_name:
        messagebox.showwarning(
            "Input Error",
            "Enter the item name to delete."
        )
        return

    items = read_database()

    updated_items = [
        item for item in items
        if item["Item Name"].casefold() != item_name.casefold()
    ]

    if len(items) == len(updated_items):

        messagebox.showinfo(
            "Not Found",
            "Item not found in database."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Delete '{item_name}'?"
    )

    if confirm:

        save_database(updated_items)

        clear_fields()
        refresh_database()

        messagebox.showinfo(
            "Success",
            "Item deleted successfully!"
        )


# ---------------- SEARCH ITEM ----------------

def search_item():

    item_name = search_entry.get().strip()

    if not item_name:

        messagebox.showwarning(
            "Search Error",
            "Enter an item name to search."
        )
        return

    items = read_database()

    for item in items:

        if item["Item Name"].casefold() == item_name.casefold():

            for field in FIELDS:
                entries[field].delete(0, tk.END)
                entries[field].insert(
                    0,
                    item[field]
                )

            messagebox.showinfo(
                "Search Result",
                "Item found successfully!"
            )
            return

    messagebox.showinfo(
        "Search Result",
        "Item not found."
    )


# ---------------- CLEAR SCREEN ----------------

def clear_screen():

    clear_fields()


# ---------------- VIEW DATABASE ----------------

def view_database():

    window = tk.Toplevel(root)

    window.title("Shop Database")
    window.geometry("850x400")
    window.configure(bg="#f0f8ff")

    title = tk.Label(
        window,
        text="SHOP DATABASE",
        font=("Arial", 20, "bold"),
        bg="#f0f8ff",
        fg="#123456"
    )

    title.pack(pady=15)

    columns = (
        "Item Name",
        "Price",
        "Quantity",
        "Category",
        "Discount"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    for column in columns:

        tree.heading(column, text=column)

        tree.column(
            column,
            width=150,
            anchor="center"
        )

    tree.pack(
        fill=tk.BOTH,
        expand=True,
        padx=15,
        pady=10
    )

    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    items = read_database()

    for item in items:

        tree.insert(
            "",
            tk.END,
            values=tuple(item[field] for field in FIELDS)
        )

    if not items:

        messagebox.showinfo(
            "Database",
            "No items available."
        )


# ---------------- EXIT APPLICATION ----------------

def exit_application():

    confirm = messagebox.askyesno(
        "Exit System",
        "Do you want to exit the application?"
    )

    if confirm:
        root.destroy()


# ---------------- GUI DESIGN ----------------

title = tk.Label(
    root,
    text="SHOP MANAGEMENT SYSTEM",
    font=("Arial", 25, "bold"),
    bg="#123456",
    fg="white",
    pady=15
)

title.pack(fill=tk.X)

subtitle = tk.Label(
    root,
    text="Manage Your Shop Inventory Easily",
    font=("Arial", 12),
    bg="#e3f4f1",
    fg="#333333"
)

subtitle.pack(pady=10)


# ---------------- INPUT FRAME ----------------

input_frame = tk.LabelFrame(
    root,
    text="Item Details",
    font=("Arial", 14, "bold"),
    bg="#e3f4f1",
    padx=25,
    pady=20
)

input_frame.pack(pady=10)


# Create input fields

for row, field in enumerate(FIELDS):

    label = tk.Label(
        input_frame,
        text=field + ":",
        font=("Arial", 12, "bold"),
        bg="#e3f4f1",
        width=15,
        anchor="w"
    )

    label.grid(
        row=row,
        column=0,
        padx=10,
        pady=8
    )

    entry = tk.Entry(
        input_frame,
        font=("Arial", 12),
        width=30,
        bd=2
    )

    entry.grid(
        row=row,
        column=1,
        padx=10,
        pady=8
    )

    entries[field] = entry


# ---------------- SEARCH FRAME ----------------

search_frame = tk.Frame(
    root,
    bg="#e3f4f1"
)

search_frame.pack(pady=10)

tk.Label(
    search_frame,
    text="Search Item:",
    font=("Arial", 12, "bold"),
    bg="#e3f4f1"
).grid(row=0, column=0, padx=10)

search_entry = tk.Entry(
    search_frame,
    font=("Arial", 12),
    width=25,
    bd=2
)

search_entry.grid(
    row=0,
    column=1,
    padx=10
)


# ---------------- BUTTON FRAME ----------------

button_frame = tk.Frame(
    root,
    bg="#e3f4f1"
)

button_frame.pack(pady=15)


def create_button(text, color, command, row, column):

    button = tk.Button(
        button_frame,
        text=text,
        bg=color,
        fg="white",
        font=("Arial", 11, "bold"),
        width=18,
        height=2,
        command=command,
        cursor="hand2"
    )

    button.grid(
        row=row,
        column=column,
        padx=8,
        pady=8
    )


create_button(
    "ADD ITEM",
    "#198754",
    add_item,
    0, 0
)

create_button(
    "DELETE ITEM",
    "#dc3545",
    delete_item,
    0, 1
)

create_button(
    "SEARCH ITEM",
    "#0d6efd",
    search_item,
    0, 2
)

create_button(
    "VIEW DATABASE",
    "#6f42c1",
    view_database,
    1, 0
)

create_button(
    "CLEAR SCREEN",
    "#fd7e14",
    clear_screen,
    1, 1
)

create_button(
    "EXIT",
    "#343a40",
    exit_application,
    1, 2
)


# ---------------- FOOTER ----------------

footer = tk.Label(
    root,
    text="Developed using Python | Tkinter | CSV",
    font=("Arial", 10),
    bg="#123456",
    fg="white",
    pady=8
)

footer.pack(side=tk.BOTTOM, fill=tk.X)


# ---------------- RUN APPLICATION ----------------

initialize_database()

root.mainloop()
