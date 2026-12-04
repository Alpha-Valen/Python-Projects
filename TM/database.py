import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'tasks.db'

def create_connection(db_file=DB_PATH):
    conn = sqlite3.connect(db_file)
    return conn