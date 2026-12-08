from contextlib import closing
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'tasks.db'

def create_connection(db_file=DB_PATH):
    conn = sqlite3.connect(db_file)
    return conn

def initialize_database(db_file=DB_PATH):
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                description TEXT NOT NULL CHECK(length(trim(description)) > 0),
                status TEXT NOT NULL CHECK(status IN ('not started', 'in progress', 'completed')),
                priority INTEGER NOT NULL CHECK(priority BETWEEN 1 AND 5 AND TYPEOF(priority) = 'integer'),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                completed_at TEXT
            )
        ''')
        conn.commit()

def insert_task(description, status, priority, created_at, updated_at, completed_at=None, db_file=DB_PATH):
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (description, status, priority, created_at, updated_at, completed_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (description, status, priority, created_at, updated_at, completed_at))
        conn.commit()
        return cursor.lastrowid

def get_task_by_id(task_id, db_file=DB_PATH):
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        return cursor.fetchone()


def get_all_tasks(db_file=DB_PATH):
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks')
        return cursor.fetchall()

def update_task(task_id, description, status, priority, updated_at, completed_at,db_file=DB_PATH):
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE tasks
            SET description = ?, status = ?, priority = ?, updated_at = ?, completed_at = ?
            WHERE id = ?
        ''', (description, status, priority, updated_at, completed_at, task_id))
        conn.commit()
        return cursor.rowcount > 0

def delete_task(task_id, db_file=DB_PATH):
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        conn.commit()
        return cursor.rowcount > 0