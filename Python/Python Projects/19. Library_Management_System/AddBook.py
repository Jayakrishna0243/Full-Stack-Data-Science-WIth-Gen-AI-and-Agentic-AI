import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

def addBook():
    win = tk.Toplevel()
    win.title("Add Book")
    win.geometry("430x390")
    win.configure(bg="#F4F7FC")
    win.resizable(False, False)
    win.transient()

    tk.Label(win, text="Add New Book", font=("Segoe UI", 19, "bold"),
             bg="#F4F7FC", fg="#172554").pack(pady=(24, 8))
    tk.Label(win, text="Enter the book information below",
             font=("Segoe UI", 10), bg="#F4F7FC", fg="#64748B").pack(pady=(0, 18))

    form = tk.Frame(win, bg="#FFFFFF", padx=24, pady=22)
    form.pack(fill="both", expand=True, padx=24, pady=(0, 22))

    fields = {}
    for label in ("Book title", "Author", "Quantity"):
        tk.Label(form, text=label, font=("Segoe UI", 10, "bold"),
                 bg="white", fg="#334155").pack(anchor="w", pady=(7, 4))
        entry = ttk.Entry(form, font=("Segoe UI", 11))
        entry.pack(fill="x", ipady=6)
        fields[label] = entry

    def save():
        title = fields["Book title"].get().strip()
        author = fields["Author"].get().strip()
        qty_text = fields["Quantity"].get().strip()
        if not title or not author or not qty_text:
            messagebox.showwarning("Missing details", "Please complete all fields.", parent=win)
            return
        try:
            quantity = int(qty_text)
            if quantity < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid quantity", "Quantity must be a whole number (0 or greater).", parent=win)
            return

        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO books (title, author, quantity) VALUES (%s, %s, %s)",
                    (title, author, quantity)
                )
            conn.commit()
            messagebox.showinfo("Success", "Book added successfully.", parent=win)
            win.destroy()
        except Exception as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Database error", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    tk.Button(form, text="Save Book", command=save, bg="#2563EB", fg="white",
              activebackground="#1D4ED8", activeforeground="white",
              font=("Segoe UI", 10, "bold"), bd=0, cursor="hand2",
              pady=10).pack(fill="x", pady=(22, 0))
