import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

def View():
    win = tk.Toplevel()
    win.title("View Books")
    win.geometry("780x500")
    win.configure(bg="#F4F7FC")

    tk.Label(win, text="Library Book List", font=("Segoe UI", 19, "bold"),
             bg="#F4F7FC", fg="#172554").pack(pady=(20, 5))
    tk.Label(win, text="All books currently registered in the library",
             font=("Segoe UI", 10), bg="#F4F7FC", fg="#64748B").pack(pady=(0, 14))

    frame = tk.Frame(win, bg="white", padx=15, pady=15)
    frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    columns = ("book_id", "title", "author", "quantity")
    tree = ttk.Treeview(frame, columns=columns, show="headings")
    headings = [
        ("book_id", "Book ID", 85),
        ("title", "Book Title", 300),
        ("author", "Author", 250),
        ("quantity", "Available", 100)
    ]
    for col, heading, width in headings:
        tree.heading(col, text=heading)
        tree.column(col, width=width, anchor="center" if col in ("book_id", "quantity") else "w")

    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def refresh():
        tree.delete(*tree.get_children())
        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("SELECT book_id, title, author, quantity FROM books ORDER BY title")
                rows = cur.fetchall()
            for row in rows:
                tree.insert("", "end", values=(row["book_id"], row["title"], row["author"], row["quantity"]))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    tk.Button(win, text="Refresh Book List", command=refresh, bg="#2563EB", fg="white",
              font=("Segoe UI", 10, "bold"), bd=0, padx=20, pady=9,
              cursor="hand2").pack(pady=(0, 18))
    refresh()
