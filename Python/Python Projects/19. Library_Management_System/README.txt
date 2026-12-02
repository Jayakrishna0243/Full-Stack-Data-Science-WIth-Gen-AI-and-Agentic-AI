LIBRARY MANAGEMENT SYSTEM - SETUP

FILES
- Library.py       Main Tkinter dashboard
- database.py      MySQL connection and automatic table creation
- AddBook.py       Add book form
- DeleteBook.py    Delete book form
- ViewBooks.py     Book list
- IssueBook.py     Issue and return book forms

1. Install Python packages:
   python -m pip install pymysql

2. Start MySQL Server.

3. Open database.py and change:
   "password": "root"
   to your actual MySQL root password.
   If your MySQL root password is blank, use "password": "".

4. Run from this folder:
   python Library.py

The application automatically creates database library_db and the
books and issued_books tables. You do not need to run a separate SQL
schema script.

DATABASE TABLES
books:
  book_id, title, author, quantity, created_at

issued_books:
  issue_id, book_id, student_name, student_id, issue_date,
  return_date, status, created_at

NOTE
- The application stores dates using your computer's current date.
- A book cannot be deleted while it has an active issue record.
- Returning a book increases its available quantity by one.
- This is a basic local desktop project. For multi-user production use,
  add authentication, backups, permissions and stronger audit logging.
