import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

def delete():
    win = tk.Toplevel()
    win.title("Delete Book")
    win.geometry("650x460")
    win.configure(bg="#F4F7FC")

    tk.Label(win, text="Delete a Book", font=("Segoe UI", 19, "bold"),
             bg="#F4F7FC", fg="#172554").pack(pady=(20, 5))
    tk.Label(win, text="Select a book with no active issue records",
             font=("Segoe UI", 10), bg="#F4F7FC", fg="#64748B").pack(pady=(0, 14))

    frame = tk.Frame(win, bg="white", padx=14, pady=14)
    frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    columns = ("book_id", "title", "author", "quantity")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
    for col, heading, width in [
        ("book_id", "Book ID", 75), ("title", "Title", 230),
        ("author", "Author", 190), ("quantity", "Available", 90)
    ]:
        tree.heading(col, text=heading)
        tree.column(col, width=width, anchor="center" if col in ("book_id", "quantity") else "w")
    tree.pack(fill="both", expand=True)

    def refresh():
        tree.delete(*tree.get_children())
        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("SELECT book_id, title, author, quantity FROM books ORDER BY title")
                for row in cur.fetchall():
                    tree.insert("", "end", values=(row["book_id"], row["title"], row["author"], row["quantity"]))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    def remove():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select a book", "Please select a book first.", parent=win)
            return
        book_id = tree.item(selected[0], "values")[0]
        if not messagebox.askyesno("Confirm deletion", f"Delete book ID {book_id}?", parent=win):
            return
        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS total FROM issued_books WHERE book_id=%s AND status='Issued'",
                    (book_id,)
                )
                if cur.fetchone()["total"]:
                    messagebox.showwarning("Cannot delete", "This book has an active issue. Return it first.", parent=win)
                    return
                cur.execute("DELETE FROM books WHERE book_id=%s", (book_id,))
            conn.commit()
            messagebox.showinfo("Success", "Book deleted.", parent=win)
            refresh()
        except Exception as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Database error", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    buttons = tk.Frame(frame, bg="white")
    buttons.pack(fill="x", pady=(12, 0))
    tk.Button(buttons, text="Refresh", command=refresh, bg="#E2E8F0", fg="#1E293B",
              bd=0, padx=18, pady=9, cursor="hand2").pack(side="left")
    tk.Button(buttons, text="Delete Selected", command=remove, bg="#DC2626", fg="white",
              bd=0, padx=18, pady=9, cursor="hand2").pack(side="right")
    refresh()
