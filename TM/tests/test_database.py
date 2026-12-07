import sqlite3
import pytest
from database import create_connection
from contextlib import closing
from database import create_connection, initialize_database

def test_create_connection():
    with closing(create_connection(':memory:')) as conn:  # Use an in-memory database for testing
        assert isinstance(conn, sqlite3.Connection)

def test_custom_db_path(tmp_path):
    db_file = tmp_path / "test.db"
    with closing(create_connection(db_file)) as conn:
        assert isinstance(conn, sqlite3.Connection)
        assert db_file.is_file()  # Check if the database file was created

def test_connection_executes_sql():
    with closing(create_connection(':memory:')) as conn:
        cursor = conn.execute('select 2 + 2')
        result = cursor.fetchone()
        assert result[0] == 4

def test_invalid_db_path(tmp_path):
    with pytest.raises(sqlite3.OperationalError):
        create_connection(tmp_path)

def test_initialize_database_creates_table(tmp_path):
    db_file = tmp_path / "test.db"
    initialize_database(db_file)
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks';")
        result = cursor.fetchone()
        assert result == ('tasks',)  # Check if the 'tasks' table was created

def test_tasks_table_columns(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('PRAGMA table_info(tasks);')
        result = cursor.fetchall()
        expected_columns = [
            (0, 'id', 'INTEGER', 0, None, 1),
            (1, 'description', 'TEXT', 1, None, 0),
            (2, 'status', 'TEXT', 1, None, 0),
            (3, 'priority', 'INTEGER', 1, None, 0),
            (4, 'created_at', 'TEXT', 1, None, 0),
            (5, 'updated_at', 'TEXT', 1, None, 0),
            (6, 'completed_at', 'TEXT', 0, None, 0)
        ]
        assert result == expected_columns

timestamp = '2023-01-01 00:00:00'  # Define a fixed timestamp for testing
def test_valid_task_insertion(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (
            description, status, priority, created_at, updated_at, completed_at)
            VALUES (?, ?, ?, ?, ?, NULL)
        ''', ('Test task', 'not started', 3, timestamp, timestamp))
        conn.commit()
        cursor.execute('SELECT * FROM tasks WHERE description = ?', ('Test task',))
        result = cursor.fetchone()
        assert result is not None
        assert result[0] == 1
        assert result[1] == 'Test task'
        assert result[2] == 'not started'
        assert result[3] == 3
        assert result[4] == timestamp  # created_at
        assert result[5] == timestamp  # updated_at
        assert result[6] is None  # completed_at

def test_invalid_task_insertion(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        with pytest.raises(sqlite3.IntegrityError):
            cursor.execute('''
                INSERT INTO tasks (
                description, status, priority, created_at, updated_at, completed_at)
                VALUES (?, ?, ?, ?, ?, NULL)
            ''', ('Invalid task', 'invalid_status', 3, timestamp, timestamp))
        