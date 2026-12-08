import sqlite3
import pytest
from contextlib import closing
from database import create_connection, delete_task, get_all_tasks, initialize_database, insert_task, get_task_by_id, DB_PATH, update_task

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

def test_insert_task(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task_id = insert_task('Test task', 'not started', 3, timestamp, timestamp, None, db_file)
    with closing(create_connection(db_file)) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        result = cursor.fetchone()
        assert result is not None
        assert result[0] == task_id
        assert result[1] == 'Test task'
        assert result[2] == 'not started'
        assert result[3] == 3
        assert result[4] == timestamp  # created_at
        assert result[5] == timestamp  # updated_at
        assert result[6] is None  # completed_at
        assert type(task_id) is int
        assert task_id == 1

def test_get_task_by_id(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task_id = insert_task('Test task', 'not started', 3, timestamp, timestamp, None, db_file)
    task = get_task_by_id(task_id, db_file)
    assert task is not None
    assert task[0] == task_id
    assert task[1] == 'Test task'
    assert task[2] == 'not started'
    assert task[3] == 3
    assert task[4] == timestamp  # created_at
    assert task[5] == timestamp  # updated_at
    assert task[6] is None  # completed_at

def test_get_task_by_id_nonexistent(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task = get_task_by_id(99999, db_file)  # 99999 is a non-existent ID
    assert task is None

def test_get_all_tasks(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    insert_task('Task 1', 'not started', 3, timestamp, timestamp, None, db_file)
    insert_task('Task 2', 'in progress', 2, timestamp, timestamp, None, db_file)
    tasks = get_all_tasks(db_file)
    assert len(tasks) == 2
    assert {task[1] for task in tasks} == {'Task 1', 'Task 2'}

def test_get_all_tasks_empty(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    tasks = get_all_tasks(db_file)
    assert tasks == []

def test_update_task(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    new_timestamp = '2023-01-02 00:00:00'
    task_id = insert_task(
        'Task to update', 'not started', 3,
        timestamp, timestamp, None, db_file
    )
    updated = update_task(
        task_id, 'Updated task', 'completed', 5,
        new_timestamp, new_timestamp, db_file
    )
    assert updated is True
    task = get_task_by_id(task_id, db_file)

    assert task is not None
    assert task[0] == task_id
    assert task[1] == 'Updated task'
    assert task[2] == 'completed'
    assert task[3] == 5
    assert task[4] == timestamp
    assert task[5] == new_timestamp
    assert task[6] == new_timestamp

def test_update_task_nonexistent(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    updated = update_task(99999, 'Non-existent task', 'completed', 5, timestamp, timestamp, db_file)  # 99999 is a non-existent ID
    assert updated is False

def test_update_task_completion(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task_id = insert_task('Task to complete', 'in progress', 3, timestamp, timestamp, None, db_file)
    updated = update_task(task_id, 'Task to complete', 'completed', 3, timestamp, timestamp, db_file)
    assert updated is True
    task = get_task_by_id(task_id, db_file)
    assert task[2] == 'completed'
    assert task[6] == timestamp  # completed_at should be set

def test_update_task_reopen(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task_id = insert_task('Task to reopen', 'completed', 3, timestamp, timestamp, timestamp, db_file)
    updated = update_task(task_id, 'Task to reopen', 'in progress', 3, timestamp, None, db_file)
    assert updated is True
    task = get_task_by_id(task_id, db_file)
    assert task[2] == 'in progress'
    assert task[6] is None  # completed_at should be cleared

def test_update_task_preserves_other_tasks(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    new_timestamp = '2023-01-02 00:00:00'
    task_id1 = insert_task(
        'Task 1', 'not started', 3,
        timestamp, timestamp, None, db_file
    )
    task_id2 = insert_task(
        'Task 2', 'in progress', 2,
        timestamp, timestamp, None, db_file
    )
    original_task2 = get_task_by_id(task_id2, db_file)
    assert original_task2 is not None
    updated = update_task(
        task_id1, 'Updated Task 1', 'completed', 5,
        new_timestamp, new_timestamp, db_file
    )
    assert updated is True
    task2 = get_task_by_id(task_id2, db_file)
    assert task2 == original_task2

def test_delete_task(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task_id = insert_task(
        'Task to delete', 'not started', 3,
        timestamp, timestamp, None, db_file
    )
    deleted = delete_task(task_id, db_file)
    assert deleted is True
    task = get_task_by_id(task_id, db_file)
    assert task is None

def test_delete_task_nonexistent(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    deleted = delete_task(99999, db_file)
    assert deleted is False
    assert get_all_tasks(db_file) == []

def test_delete_task_preserves_other_tasks(tmp_path):
    db_file = tmp_path / 'test.db'
    initialize_database(db_file)
    task_id1 = insert_task(
        'Task 1', 'not started', 3,
        timestamp, timestamp, None, db_file
    )
    task_id2 = insert_task(
        'Task 2', 'in progress', 2,
        timestamp, timestamp, None, db_file
    )
    original_task2 = get_task_by_id(task_id2, db_file)
    assert original_task2 is not None
    deleted = delete_task(task_id1, db_file)
    assert deleted is True
    assert get_task_by_id(task_id1, db_file) is None
    assert get_task_by_id(task_id2, db_file) == original_task2
    assert len(get_all_tasks(db_file)) == 1