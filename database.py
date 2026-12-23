
import sqlite3
from datetime import date

DB_NAME = "life_tracker.db"

def connect():
    return sqlite3.connect(DB_NAME)

def initialize_database():
    conn = connect()
    cursor = conn.cursor()

    # Separate table so existing database tables are preserved.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS life_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_date TEXT NOT NULL,
            task TEXT NOT NULL,
            category TEXT DEFAULT 'Personal',
            completed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def add_task(task, task_date, category):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO life_tasks
        (task_date, task, category, completed)
        VALUES (?, ?, ?, 0)
    """, (str(task_date), task, category))

    conn.commit()
    conn.close()

def get_tasks(task_date):
    conn = connect()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM life_tasks
        WHERE task_date = ?
        ORDER BY id DESC
    """, (str(task_date),))

    tasks = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return tasks

def get_all_tasks():
    conn = connect()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM life_tasks
        ORDER BY task_date
    """)

    tasks = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return tasks

def update_task(task_id, completed):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE life_tasks
        SET completed = ?
        WHERE id = ?
    """, (int(completed), task_id))

    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM life_tasks WHERE id = ?
    """, (task_id,))

    conn.commit()
    conn.close()