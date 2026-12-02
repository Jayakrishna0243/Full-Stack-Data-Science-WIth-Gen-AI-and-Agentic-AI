import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import get_connection

def issueBook():
    win = tk.Toplevel()
    win.title("Issue Book")
    win.geometry("470x440")
    win.configure(bg="#F4F7FC")
    win.resizable(False, False)

    tk.Label(win, text="Issue a Book", font=("Segoe UI", 19, "bold"),
             bg="#F4F7FC", fg="#172554").pack(pady=(22, 5))
    tk.Label(win, text="Enter student details and choose an available book",
             font=("Segoe UI", 9), bg="#F4F7FC", fg="#64748B").pack(pady=(0, 14))

    form = tk.Frame(win, bg="white", padx=24, pady=18)
    form.pack(fill="both", expand=True, padx=24, pady=(0, 22))

    tk.Label(form, text="Student name", bg="white", fg="#334155",
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    student_name = ttk.Entry(form, font=("Segoe UI", 11))
    student_name.pack(fill="x", ipady=5, pady=(4, 12))

    tk.Label(form, text="Student ID", bg="white", fg="#334155",
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    student_id = ttk.Entry(form, font=("Segoe UI", 11))
    student_id.pack(fill="x", ipady=5, pady=(4, 12))

    tk.Label(form, text="Available book", bg="white", fg="#334155",
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    book_map = {}
    book_combo = ttk.Combobox(form, state="readonly", font=("Segoe UI", 10))
    book_combo.pack(fill="x", ipady=5, pady=(4, 8))

    def load_books():
        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("SELECT book_id, title, author, quantity FROM books WHERE quantity > 0 ORDER BY title")
                rows = cur.fetchall()
            book_map.clear()
            options = []
            for row in rows:
                label = f'{row["book_id"]} - {row["title"]} by {row["author"]} (Available: {row["quantity"]})'
                options.append(label)
                book_map[label] = row["book_id"]
            book_combo["values"] = options
            if options:
                book_combo.current(0)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    def issue():
        name = student_name.get().strip()
        sid = student_id.get().strip()
        selected = book_combo.get()
        if not name or not sid or not selected:
            messagebox.showwarning("Missing details", "Enter student name, student ID and select a book.", parent=win)
            return

        book_id = book_map.get(selected)
        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                # Lock the book row so two users cannot issue the last copy simultaneously.
                cur.execute("SELECT quantity FROM books WHERE book_id=%s FOR UPDATE", (book_id,))
                book = cur.fetchone()
                if not book or book["quantity"] < 1:
                    raise ValueError("No copies of this book are currently available.")
                cur.execute("UPDATE books SET quantity=quantity-1 WHERE book_id=%s", (book_id,))
                cur.execute(
                    """INSERT INTO issued_books
                       (book_id, student_name, student_id, issue_date, status)
                       VALUES (%s, %s, %s, %s, 'Issued')""",
                    (book_id, name, sid, date.today())
                )
            conn.commit()
            messagebox.showinfo("Success", "Book issued successfully.", parent=win)
            win.destroy()
        except Exception as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Issue failed", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    tk.Button(form, text="Issue Book", command=issue, bg="#2563EB", fg="white",
              activebackground="#1D4ED8", activeforeground="white",
              font=("Segoe UI", 10, "bold"), bd=0, cursor="hand2",
              pady=10).pack(fill="x", pady=(15, 0))
    load_books()


def returnBook():
    win = tk.Toplevel()
    win.title("Return Book")
    win.geometry("850x480")
    win.configure(bg="#F4F7FC")

    tk.Label(win, text="Return a Book", font=("Segoe UI", 19, "bold"),
             bg="#F4F7FC", fg="#172554").pack(pady=(20, 5))
    tk.Label(win, text="Select an active issue record and process the return",
             font=("Segoe UI", 10), bg="#F4F7FC", fg="#64748B").pack(pady=(0, 14))

    frame = tk.Frame(win, bg="white", padx=14, pady=14)
    frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    columns = ("issue_id", "book_id", "title", "student", "student_id", "issue_date")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=11)
    headings = [
        ("issue_id", "Issue ID", 70),
        ("book_id", "Book ID", 65),
        ("title", "Book Title", 190),
        ("student", "Student", 150),
        ("student_id", "Student ID", 100),
        ("issue_date", "Issue Date", 100)
    ]
    for col, heading, width in headings:
        tree.heading(col, text=heading)
        tree.column(col, width=width, anchor="center" if col in ("issue_id", "book_id", "issue_date") else "w")
    tree.pack(fill="both", expand=True)

    def refresh():
        tree.delete(*tree.get_children())
        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT i.issue_id, b.book_id, b.title, i.student_name,
                           i.student_id, i.issue_date
                    FROM issued_books i
                    JOIN books b ON b.book_id=i.book_id
                    WHERE i.status='Issued'
                    ORDER BY i.issue_date, i.issue_id
                """)
                rows = cur.fetchall()
            for row in rows:
                tree.insert("", "end", values=(
                    row["issue_id"], row["book_id"], row["title"],
                    row["student_name"], row["student_id"], row["issue_date"]
                ))
        except Exception as exc:
            messagebox.showerror("Database error", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    def process_return():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select a record", "Please select an issued book.", parent=win)
            return
        values = tree.item(selected[0], "values")
        issue_id = values[0]
        if not messagebox.askyesno("Confirm return", f"Confirm return for issue ID {issue_id}?", parent=win):
            return

        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT book_id FROM issued_books WHERE issue_id=%s AND status='Issued' FOR UPDATE",
                    (issue_id,)
                )
                record = cur.fetchone()
                if not record:
                    raise ValueError("This issue record has already been returned or no longer exists.")
                cur.execute(
                    "UPDATE issued_books SET status='Returned', return_date=%s WHERE issue_id=%s",
                    (date.today(), issue_id)
                )
                cur.execute(
                    "UPDATE books SET quantity=quantity+1 WHERE book_id=%s",
                    (record["book_id"],)
                )
            conn.commit()
            messagebox.showinfo("Success", "Book returned successfully.", parent=win)
            refresh()
        except Exception as exc:
            if conn:
                conn.rollback()
            messagebox.showerror("Return failed", str(exc), parent=win)
        finally:
            if conn:
                conn.close()

    buttons = tk.Frame(frame, bg="white")
    buttons.pack(fill="x", pady=(12, 0))
    tk.Button(buttons, text="Refresh", command=refresh, bg="#E2E8F0", fg="#1E293B",
              bd=0, padx=18, pady=9, cursor="hand2").pack(side="left")
    tk.Button(buttons, text="Return Selected Book", command=process_return,
              bg="#16A34A", fg="white", bd=0, padx=18, pady=9,
              cursor="hand2").pack(side="right")
    refresh()
