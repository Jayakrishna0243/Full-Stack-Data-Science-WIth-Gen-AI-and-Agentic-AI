import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

from database import initialize_database
from AddBook import addBook
from DeleteBook import delete
from ViewBooks import View
from IssueBook import issueBook, returnBook

# Initialize database and tables before opening the dashboard.
try:
    initialize_database()
    db_ready = True
except Exception as exc:
    db_ready = False
    startup_error = str(exc)

root = tk.Tk()
root.title("Library Management System")
root.geometry("1100x700")
root.minsize(900, 600)
root.configure(bg="#F4F7FC")

BG = "#F4F7FC"
WHITE = "#FFFFFF"
NAVY = "#172554"
BLUE = "#2563EB"
LIGHT_BLUE = "#EFF6FF"
TEXT = "#1E293B"
MUTED = "#64748B"
BORDER = "#E2E8F0"

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass
style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

def run_action(function):
    function()

def close_app():
    root.destroy()

root.protocol("WM_DELETE_WINDOW", close_app)

# Sidebar
sidebar = tk.Frame(root, bg=NAVY, width=245)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(sidebar, text="📚", font=("Segoe UI Emoji", 30),
         bg=NAVY, fg=WHITE).pack(anchor="w", padx=24, pady=(28, 0))
tk.Label(sidebar, text="LIBRARY", font=("Segoe UI", 20, "bold"),
         bg=NAVY, fg=WHITE).pack(anchor="w", padx=24)
tk.Label(sidebar, text="MANAGEMENT SYSTEM", font=("Segoe UI", 8, "bold"),
         bg=NAVY, fg="#93C5FD").pack(anchor="w", padx=25, pady=(2, 30))
tk.Label(sidebar, text="MAIN MENU", font=("Segoe UI", 9, "bold"),
         bg=NAVY, fg="#94A3B8").pack(anchor="w", padx=24, pady=(0, 10))

def sidebar_button(label, command):
    btn = tk.Button(sidebar, text=label, command=command,
                    font=("Segoe UI", 11), bg=NAVY, fg="#E2E8F0",
                    activebackground="#1E3A8A", activeforeground=WHITE,
                    bd=0, relief="flat", anchor="w", padx=24, pady=14,
                    cursor="hand2")
    btn.pack(fill="x", padx=10, pady=2)
    btn.bind("<Enter>", lambda e: btn.configure(bg="#1E3A8A"))
    btn.bind("<Leave>", lambda e: btn.configure(bg=NAVY))

sidebar_button("＋   Add Book Details", lambda: run_action(addBook))
sidebar_button("✕   Delete Book", lambda: run_action(delete))
sidebar_button("☷   View Book List", lambda: run_action(View))
sidebar_button("↗   Issue Book", lambda: run_action(issueBook))
sidebar_button("↙   Return Book", lambda: run_action(returnBook))

tk.Label(sidebar, text="Library Management\nPython + MySQL",
         font=("Segoe UI", 9), bg=NAVY, fg="#CBD5E1",
         justify="left").pack(side="bottom", anchor="w", padx=24, pady=25)

# Main content
main = tk.Frame(root, bg=BG)
main.pack(side="left", fill="both", expand=True)

header = tk.Frame(main, bg=WHITE, height=82)
header.pack(fill="x")
header.pack_propagate(False)

head_left = tk.Frame(header, bg=WHITE)
head_left.pack(side="left", padx=30, pady=15)
tk.Label(head_left, text="Dashboard", font=("Segoe UI", 19, "bold"),
         bg=WHITE, fg=TEXT).pack(anchor="w")
tk.Label(head_left, text="Manage your library efficiently",
         font=("Segoe UI", 9), bg=WHITE, fg=MUTED).pack(anchor="w")

status_text = "●  Database connected" if db_ready else "●  Database connection failed"
status_color = "#16A34A" if db_ready else "#DC2626"
tk.Label(header, text=status_text, font=("Segoe UI", 9, "bold"),
         bg=WHITE, fg=status_color).pack(side="right", padx=28)

content = tk.Frame(main, bg=BG)
content.pack(fill="both", expand=True, padx=30, pady=25)

welcome = tk.Frame(content, bg=LIGHT_BLUE,
                   highlightbackground="#DBEAFE", highlightthickness=1)
welcome.pack(fill="x", pady=(0, 22))
tk.Label(welcome, text="Welcome to Your Library!",
         font=("Segoe UI", 21, "bold"), bg=LIGHT_BLUE, fg=NAVY
         ).pack(anchor="w", padx=24, pady=(20, 5))
tk.Label(welcome, text="Add books, manage student issues and track returns in one place.",
         font=("Segoe UI", 10), bg=LIGHT_BLUE, fg=MUTED
         ).pack(anchor="w", padx=24, pady=(0, 20))

tk.Label(content, text="Library Operations", font=("Segoe UI", 16, "bold"),
         bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 12))

cards = tk.Frame(content, bg=BG)
cards.pack(fill="both", expand=True)
cards.columnconfigure(0, weight=1)
cards.columnconfigure(1, weight=1)
for r in range(3):
    cards.rowconfigure(r, weight=1)

def make_card(row, col, icon, title, description, command, accent=BLUE):
    card = tk.Frame(cards, bg=WHITE, highlightbackground=BORDER,
                    highlightthickness=1)
    card.grid(row=row, column=col, sticky="nsew", padx=7, pady=7)
    tk.Label(card, text=icon, font=("Segoe UI Emoji", 23),
             bg=WHITE, fg=accent).pack(anchor="w", padx=17, pady=(13, 3))
    tk.Label(card, text=title, font=("Segoe UI", 12, "bold"),
             bg=WHITE, fg=TEXT).pack(anchor="w", padx=17)
    tk.Label(card, text=description, font=("Segoe UI", 9),
             bg=WHITE, fg=MUTED, wraplength=290, justify="left"
             ).pack(anchor="w", padx=17, pady=(4, 8))
    tk.Button(card, text="Open  →", command=command, bg=LIGHT_BLUE,
              fg=BLUE, activebackground=BLUE, activeforeground=WHITE,
              font=("Segoe UI", 9, "bold"), bd=0, padx=14, pady=7,
              cursor="hand2").pack(anchor="w", padx=17, pady=(0, 13))
    card.bind("<Enter>", lambda e: card.configure(highlightbackground=BLUE))
    card.bind("<Leave>", lambda e: card.configure(highlightbackground=BORDER))

make_card(0, 0, "📚", "Add Book Details", "Add new books and save their information.",
          addBook)
make_card(0, 1, "🗑", "Delete Book", "Remove books from the library database.",
          delete, "#DC2626")
make_card(1, 0, "📖", "View Book List", "Browse all books and available quantities.",
          View, "#0891B2")
make_card(1, 1, "📤", "Issue Book", "Issue an available book to a student.",
          issueBook, "#7C3AED")
make_card(2, 0, "📥", "Return Book", "Record a return and update available stock.",
          returnBook, "#16A34A")

tk.Label(content,
         text="© 2026 Library Management System | Python + MySQL",
         font=("Segoe UI", 8), bg=BG, fg=MUTED).pack(pady=(10, 0))

if not db_ready:
    root.after(500, lambda: messagebox.showerror(
        "Database setup failed",
        "Could not initialize the MySQL database.\n\n"
        + startup_error
        + "\n\nCheck that MySQL Server is running and the password in database.py is correct."
    ))

root.mainloop()
