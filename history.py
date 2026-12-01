
import sqlite3
import os
from datetime import datetime

# Database path
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "users.db"
)


def create_history_table():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            job_description TEXT NOT NULL,
            ml_result TEXT,
            fake_probability REAL,
            risk_score INTEGER,
            risk_level TEXT,
            analysis_date TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_history(
    username,
    job_description,
    ml_result,
    fake_probability,
    risk_score,
    risk_level
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    analysis_date = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    cursor.execute("""
        INSERT INTO prediction_history (
            username,
            job_description,
            ml_result,
            fake_probability,
            risk_score,
            risk_level,
            analysis_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        username,
        job_description,
        ml_result,
        fake_probability,
        risk_score,
        risk_level,
        analysis_date
    ))

    conn.commit()
    conn.close()


def get_history(username):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            job_description,
            ml_result,
            fake_probability,
            risk_score,
            risk_level,
            analysis_date
        FROM prediction_history
        WHERE username = ?
        ORDER BY id DESC
    """, (username,))

    records = cursor.fetchall()

    conn.close()

    return records

def get_all_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            username,
            job_description,
            ml_result,
            fake_probability,
            risk_score,
            risk_level,
            analysis_date
        FROM prediction_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records
