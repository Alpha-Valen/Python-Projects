import sqlite3
import pytest
from database import create_connection
from contextlib import closing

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
    