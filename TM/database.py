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

