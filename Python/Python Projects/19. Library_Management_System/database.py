import pymysql
from pymysql import MySQLError

DB_CONFIG = {
    "host": "MRJAI",
    "user": "MRJAI",
    "password": "jaya579941",  # Change this to your MySQL password
    "database": "library_db",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
}

def get_connection():
    return pymysql.connect(**DB_CONFIG)

def initialize_database():
    """Create the database and tables if they do not already exist."""
    server_config = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = pymysql.connect(**server_config)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE DATABASE IF NOT EXISTS library_db "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()
    finally:
        conn.close()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    book_id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(200) NOT NULL,
                    author VARCHAR(150) NOT NULL,
                    quantity INT NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS issued_books (
                    issue_id INT AUTO_INCREMENT PRIMARY KEY,
                    book_id INT NOT NULL,
                    student_name VARCHAR(150) NOT NULL,
                    student_id VARCHAR(80) NOT NULL,
                    issue_date DATE NOT NULL,
                    return_date DATE DEFAULT NULL,
                    status ENUM('Issued', 'Returned') NOT NULL DEFAULT 'Issued',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT fk_issued_book
                        FOREIGN KEY (book_id) REFERENCES books(book_id)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
                    INDEX idx_issue_status (status),
                    INDEX idx_student_id (student_id)
                ) ENGINE=InnoDB
            """)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
