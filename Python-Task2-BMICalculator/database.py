import sqlite3
import os

DB_NAME = "bmi_records.db"

def get_db_path():
    """Returns the absolute path to the database file in the same directory as this script."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, DB_NAME)

def init_db():
    """Initializes the database and creates the bmi_history table if it doesn't exist."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bmi_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT NOT NULL,
            weight REAL NOT NULL,
            height REAL NOT NULL,
            bmi REAL NOT NULL,
            category TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_record(user_name, weight, height, bmi, category):
    """Saves a new BMI calculation record to the database."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO bmi_history (user_name, weight, height, bmi, category)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_name.strip(), weight, height, bmi, category))
    conn.commit()
    conn.close()

def fetch_records(search_query=None):
    """Fetches BMI records from the database, optionally filtered by user name."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    if search_query:
        cursor.execute('''
            SELECT id, user_name, weight, height, bmi, category, datetime(timestamp, 'localtime')
            FROM bmi_history
            WHERE user_name LIKE ?
            ORDER BY timestamp DESC
        ''', (f"%{search_query.strip()}%",))
    else:
        cursor.execute('''
            SELECT id, user_name, weight, height, bmi, category, datetime(timestamp, 'localtime')
            FROM bmi_history
            ORDER BY timestamp DESC
        ''')
    records = cursor.fetchall()
    conn.close()
    return records

def delete_record(record_id):
    """Deletes a specific record from the database by ID."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bmi_history WHERE id = ?', (record_id,))
    conn.commit()
    conn.close()

def clear_all_records():
    """Clears all records from the database."""
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bmi_history')
    conn.commit()
    conn.close()
