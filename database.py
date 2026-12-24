
import sqlite3
import os

DB_FOLDER = "database"
DB_PATH = os.path.join(DB_FOLDER, "nexusflow.db")

os.makedirs(DB_FOLDER, exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_name TEXT NOT NULL,
            device_status TEXT DEFAULT 'Online'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            temperature REAL,
            humidity REAL,
            device_status TEXT DEFAULT 'Online',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Check existing columns
    cursor.execute("PRAGMA table_info(sensor_data)")
    columns = [row["name"] for row in cursor.fetchall()]

    if "device_status" not in columns:
        cursor.execute("""
            ALTER TABLE sensor_data
            ADD COLUMN device_status TEXT DEFAULT 'Online'
        """)

    if "created_at" not in columns:
        cursor.execute("""
            ALTER TABLE sensor_data
            ADD COLUMN created_at TIMESTAMP
        """)

        cursor.execute("""
            UPDATE sensor_data
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule_name TEXT,
            threshold REAL,
            status TEXT DEFAULT 'Active'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM devices")
    count = cursor.fetchone()[0]

    if count == 0:
        devices = [
            ("Temperature Sensor", "Online"),
            ("Humidity Sensor", "Online"),
            ("Motion Sensor", "Offline")
        ]

        cursor.executemany(
            "INSERT INTO devices (device_name, device_status) VALUES (?, ?)",
            devices
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
    print("NexusFlow database updated successfully!")







