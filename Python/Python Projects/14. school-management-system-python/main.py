
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import sqlite3
import datetime
import re

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_NAME = "SchoolManagement.db"

connector = sqlite3.connect(DB_NAME)
cursor = connector.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS SCHOOL_MANAGEMENT (
    STUDENT_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    NAME TEXT NOT NULL,
    EMAIL TEXT NOT NULL,
    PHONE_NO TEXT NOT NULL,
    GENDER TEXT NOT NULL,
    DOB TEXT NOT NULL,
    STREAM TEXT NOT NULL
)
""")

connector.commit()

# ==========================================
# MAIN WINDOW
# ==========================================

main = tk.Tk()

main.title("School Management System - Mr Jai")
main.geometry("1150x700")
main.minsize(950, 600)
main.configure(bg="#eaf2f8")

# ==========================================
# VARIABLES
# ==========================================

name_var = tk.StringVar()
email_var = tk.StringVar()
phone_var = tk.StringVar()
gender_var = tk.StringVar()
stream_var = tk.StringVar()
search_var = tk.StringVar()

selected_id = None

# ==========================================
# DATABASE FUNCTIONS
# ==========================================

def get_records():

    cursor.execute("""
        SELECT * FROM SCHOOL_MANAGEMENT
        ORDER BY STUDENT_ID DESC
    """)

    return cursor.fetchall()


def display_records():

    tree.delete(*tree.get_children())

    for record in get_records():

        tree.insert("", tk.END, values=record)


# ==========================================
# VALIDATION
# ==========================================

def validate_input():

    name = name_var.get().strip()
    email = email_var.get().strip()
    phone = phone_var.get().strip()
    gender = gender_var.get()
    stream = stream_var.get().strip()
    dob = dob_entry.get_date()

    if not all([name, email, phone, gender, stream]):

        messagebox.showerror(
            "Missing Information",
            "Please fill in all fields."
        )
        return False

    if not re.fullmatch(r"[A-Za-z ]+", name):

        messagebox.showerror(
            "Invalid Name",
            "Please enter a valid student name."
        )
        return False

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):

        messagebox.showerror(
            "Invalid Email",
            "Please enter a valid email address."
        )
        return False

    if not re.fullmatch(r"[0-9]{10,15}", phone):

        messagebox.showerror(
            "Invalid Phone",
            "Phone number must contain 10 to 15 digits."
        )
        return False

    if dob > datetime.date.today():

        messagebox.showerror(
            "Invalid DOB",
            "Date of birth cannot be in the future."
        )
        return False

    return True


# ==========================================
# CLEAR INPUT FIELDS
# ==========================================

def reset_fields():

    global selected_id

    name_var.set("")
    email_var.set("")
    phone_var.set("")
    gender_var.set("")
    stream_var.set("")

    dob_entry.set_date(datetime.date.today())

    selected_id = None

    for item in tree.selection():
        tree.selection_remove(item)


# ==========================================
# ADD STUDENT
# ==========================================

def add_record():

    if not validate_input():
        return

    name = name_var.get().strip()
    email = email_var.get().strip()
    phone = phone_var.get().strip()
    gender = gender_var.get()
    dob = dob_entry.get_date().isoformat()
    stream = stream_var.get().strip()

    try:

        cursor.execute("""
            SELECT STUDENT_ID
            FROM SCHOOL_MANAGEMENT
            WHERE LOWER(EMAIL) = LOWER(?)
        """, (email,))

        if cursor.fetchone():

            messagebox.showwarning(
                "Duplicate Email",
                "This email address already exists."
            )
            return

        cursor.execute("""
            INSERT INTO SCHOOL_MANAGEMENT
            (NAME, EMAIL, PHONE_NO, GENDER, DOB, STREAM)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, phone, gender, dob, stream))

        connector.commit()

        display_records()
        reset_fields()

        messagebox.showinfo(
            "Success",
            "Student record added successfully!"
        )

    except sqlite3.Error as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )


# ==========================================
# SELECT AND VIEW STUDENT
# ==========================================

def view_record():

    global selected_id

    selection = tree.selection()

    if not selection:

        messagebox.showwarning(
            "Selection Error",
            "Please select a student record."
        )
        return

    values = tree.item(selection[0], "values")

    selected_id = int(values[0])

    name_var.set(values[1])
    email_var.set(values[2])
    phone_var.set(values[3])
    gender_var.set(values[4])
    dob_entry.set_date(
        datetime.date.fromisoformat(values[5])
    )
    stream_var.set(values[6])


# ==========================================
# UPDATE STUDENT
# ==========================================

def update_record():

    if selected_id is None:

        messagebox.showwarning(
            "Selection Error",
            "Please select a student to update."
        )
        return

    if not validate_input():
        return

    name = name_var.get().strip()
    email = email_var.get().strip()
    phone = phone_var.get().strip()
    gender = gender_var.get()
    dob = dob_entry.get_date().isoformat()
    stream = stream_var.get().strip()

    try:

        cursor.execute("""
            SELECT STUDENT_ID
            FROM SCHOOL_MANAGEMENT
            WHERE LOWER(EMAIL) = LOWER(?)
            AND STUDENT_ID != ?
        """, (email, selected_id))

        if cursor.fetchone():

            messagebox.showwarning(
                "Duplicate Email",
                "Another student already uses this email."
            )
            return

        cursor.execute("""
            UPDATE SCHOOL_MANAGEMENT
            SET NAME = ?,
                EMAIL = ?,
                PHONE_NO = ?,
                GENDER = ?,
                DOB = ?,
                STREAM = ?
            WHERE STUDENT_ID = ?
        """, (
            name,
            email,
            phone,
            gender,
            dob,
            stream,
            selected_id
        ))

        connector.commit()

        display_records()
        reset_fields()

        messagebox.showinfo(
            "Success",
            "Student record updated successfully!"
        )

    except sqlite3.Error as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )


# ==========================================
# DELETE STUDENT
# ==========================================

def remove_record():

    selection = tree.selection()

    if not selection:

        messagebox.showwarning(
            "Selection Error",
            "Please select a student to delete."
        )
        return

    values = tree.item(selection[0], "values")

    student_id = int(values[0])

    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Delete student {values[1]}?"
    )

    if confirm:

        try:

            cursor.execute("""
                DELETE FROM SCHOOL_MANAGEMENT
                WHERE STUDENT_ID = ?
            """, (student_id,))

            connector.commit()

            display_records()
            reset_fields()

            messagebox.showinfo(
                "Deleted",
                "Student record deleted successfully!"
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )


# ==========================================
# SEARCH STUDENT
# ==========================================

def search_record():

    keyword = search_var.get().strip()

    if not keyword:

        display_records()
        return

    tree.delete(*tree.get_children())

    cursor.execute("""
        SELECT * FROM SCHOOL_MANAGEMENT
        WHERE NAME LIKE ?
        OR EMAIL LIKE ?
        OR PHONE_NO LIKE ?
        OR CAST(STUDENT_ID AS TEXT) LIKE ?
        ORDER BY STUDENT_ID DESC
    """, (
        f"%{keyword}%",
        f"%{keyword}%",
        f"%{keyword}%",
        f"%{keyword}%"
    ))

    records = cursor.fetchall()

    for record in records:

        tree.insert("", tk.END, values=record)

    if not records:

        messagebox.showinfo(
            "Search",
            "No matching student found."
        )


# ==========================================
# SHOW ALL STUDENTS
# ==========================================

def show_all_records():

    search_var.set("")
    display_records()


# ==========================================
# DELETE ALL RECORDS
# ==========================================

def delete_all_records():

    confirm = messagebox.askyesno(
        "Delete All",
        "Are you sure you want to delete ALL student records?"
    )

    if confirm:

        cursor.execute("DELETE FROM SCHOOL_MANAGEMENT")

        connector.commit()

        display_records()
        reset_fields()

        messagebox.showinfo(
            "Success",
            "All student records deleted."
        )


# ==========================================
# EXIT APPLICATION
# ==========================================

def exit_application():

    confirm = messagebox.askyesno(
        "Exit",
        "Do you want to close the application?"
    )

    if confirm:

        connector.close()
        main.destroy()


# ==========================================
# GUI DESIGN
# ==========================================

# Header

header = tk.Label(
    main,
    text="SCHOOL MANAGEMENT SYSTEM",
    font=("Arial", 24, "bold"),
    bg="#123456",
    fg="white",
    pady=15
)

header.pack(fill=tk.X)


# Main content frame

content = tk.Frame(
    main,
    bg="#eaf2f8"
)

content.pack(
    fill=tk.BOTH,
    expand=True,
    padx=15,
    pady=15
)


# ==========================================
# LEFT INPUT FRAME
# ==========================================

left_frame = tk.LabelFrame(
    content,
    text="Student Information",
    font=("Arial", 14, "bold"),
    bg="#d5f5e3",
    padx=15,
    pady=15
)

left_frame.pack(
    side=tk.LEFT,
    fill=tk.Y,
    padx=5
)

# Input field creation

fields = [
    ("Student Name", name_var),
    ("Email Address", email_var),
    ("Phone Number", phone_var),
    ("Stream", stream_var)
]

row = 0

for label_text, variable in fields:

    tk.Label(
        left_frame,
        text=label_text,
        font=("Arial", 11, "bold"),
        bg="#d5f5e3"
    ).grid(
        row=row,
        column=0,
        sticky="w",
        pady=8
    )

    tk.Entry(
        left_frame,
        textvariable=variable,
        font=("Arial", 11),
        width=24
    ).grid(
        row=row + 1,
        column=0,
        pady=5
    )

    row += 2


# Gender

tk.Label(
    left_frame,
    text="Gender",
    font=("Arial", 11, "bold"),
    bg="#d5f5e3"
).grid(row=8, column=0, sticky="w", pady=8)

gender_box = ttk.Combobox(
    left_frame,
    textvariable=gender_var,
    values=["Male", "Female", "Other"],
    state="readonly",
    width=22
)

gender_box.grid(row=9, column=0, pady=5)


# DOB

tk.Label(
    left_frame,
    text="Date of Birth",
    font=("Arial", 11, "bold"),
    bg="#d5f5e3"
).grid(row=10, column=0, sticky="w", pady=8)

dob_entry = DateEntry(
    left_frame,
    width=22,
    date_pattern="yyyy-mm-dd",
    maxdate=datetime.date.today(),
    font=("Arial", 11)
)

dob_entry.grid(row=11, column=0, pady=5)


# ==========================================
# BUTTON FRAME
# ==========================================

button_frame = tk.LabelFrame(
    left_frame,
    text="Actions",
    font=("Arial", 12, "bold"),
    bg="#d5f5e3",
    padx=5,
    pady=10
)

button_frame.grid(
    row=12,
    column=0,
    pady=15,
    sticky="ew"
)


def make_button(text, color, command):

    return tk.Button(
        button_frame,
        text=text,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        width=20,
        command=command,
        cursor="hand2"
    )


make_button(
    "ADD STUDENT",
    "#198754",
    add_record
).pack(pady=4)

make_button(
    "UPDATE STUDENT",
    "#0d6efd",
    update_record
).pack(pady=4)

make_button(
    "DELETE STUDENT",
    "#dc3545",
    remove_record
).pack(pady=4)

make_button(
    "VIEW SELECTED",
    "#6f42c1",
    view_record
).pack(pady=4)

make_button(
    "CLEAR FIELDS",
    "#fd7e14",
    reset_fields
).pack(pady=4)

make_button(
    "DELETE ALL RECORDS",
    "#6c757d",
    delete_all_records
).pack(pady=4)


# ==========================================
# RIGHT DATABASE FRAME
# ==========================================

right_frame = tk.LabelFrame(
    content,
    text="Student Database",
    font=("Arial", 14, "bold"),
    bg="#eaf2f8",
    padx=10,
    pady=10
)

right_frame.pack(
    side=tk.RIGHT,
    fill=tk.BOTH,
    expand=True,
    padx=10
)


# Search bar

search_frame = tk.Frame(
    right_frame,
    bg="#eaf2f8"
)

search_frame.pack(fill=tk.X, pady=10)

tk.Label(
    search_frame,
    text="Search:",
    font=("Arial", 11, "bold"),
    bg="#eaf2f8"
).pack(side=tk.LEFT, padx=5)

tk.Entry(
    search_frame,
    textvariable=search_var,
    font=("Arial", 11),
    width=25
).pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="SEARCH",
    bg="#0d6efd",
    fg="white",
    command=search_record
).pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="SHOW ALL",
    bg="#198754",
    fg="white",
    command=show_all_records
).pack(side=tk.LEFT, padx=5)


# ==========================================
# TREEVIEW TABLE
# ==========================================

columns = (
    "ID",
    "Name",
    "Email",
    "Phone",
    "Gender",
    "DOB",
    "Stream"
)

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    rowheight=28,
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    font=("Arial", 10, "bold"),
    background="#123456",
    foreground="white"
)

table_frame = tk.Frame(right_frame)

table_frame.pack(
    fill=tk.BOTH,
    expand=True
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="browse"
)

for column in columns:

    tree.heading(
        column,
        text=column
    )

    tree.column(
        column,
        width=100,
        anchor=tk.CENTER
    )

tree.column("ID", width=45)
tree.column("Name", width=120)
tree.column("Email", width=150)
tree.column("Phone", width=105)
tree.column("Gender", width=75)
tree.column("DOB", width=95)
tree.column("Stream", width=100)


# Scrollbars

vertical_scroll = ttk.Scrollbar(
    table_frame,
    orient=tk.VERTICAL,
    command=tree.yview
)

horizontal_scroll = ttk.Scrollbar(
    table_frame,
    orient=tk.HORIZONTAL,
    command=tree.xview
)

tree.configure(
    yscrollcommand=vertical_scroll.set,
    xscrollcommand=horizontal_scroll.set
)

tree.grid(
    row=0,
    column=0,
    sticky="nsew"
)

vertical_scroll.grid(
    row=0,
    column=1,
    sticky="ns"
)

horizontal_scroll.grid(
    row=1,
    column=0,
    sticky="ew"
)

table_frame.rowconfigure(0, weight=1)
table_frame.columnconfigure(0, weight=1)


# Double-click to view student

tree.bind(
    "<Double-1>",
    lambda event: view_record()
)


# ==========================================
# FOOTER
# ==========================================

footer = tk.Label(
    main,
    text="Developed using Python | Tkinter | SQLite | Mr Jai",
    font=("Arial", 10),
    bg="#123456",
    fg="white",
    pady=8
)

footer.pack(fill=tk.X)


# ==========================================
# START APPLICATION
# ==========================================

display_records()

main.protocol(
    "WM_DELETE_WINDOW",
    exit_application
)

main.mainloop()
