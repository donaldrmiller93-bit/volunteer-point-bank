'''This is the core. It houses the logic and database of the project. 
The core should never print, read input, draw, or serve.
It will only take values in and give values back.
It will be run with: uv run pytest 
'''

import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime

def get_db_path() -> str:
    '''decides which database file to use: the test file if VPB_DB is set,
      otherwise the real one.
    '''
    return os.environ.get("VPB_DB", "volunteer_point_bank.db")

def connect() -> sqlite3.Connection:
    '''opens that file, turns foreign keys on, and returns the connection
      for other functions to use.
    '''
    conn = sqlite3.connect(get_db_path())
    conn.execute("PRAGMA foreign_keys = ON")
    return conn 

SCHEMA = """
CREATE TABLE IF NOT EXISTS volunteers (
    volunteer_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name           TEXT NOT NULL,
    last_name            TEXT NOT NULL,
    phone                TEXT,
    email                TEXT,
    join_date            TEXT NOT NULL,
    status               TEXT NOT NULL DEFAULT 'pending'
                         CHECK (status IN ('pending', 'active', 'inactive')),
    invited_date         TEXT,
    video_submitted_date TEXT,
    video_approved_date  TEXT,
    shirt_received_date  TEXT,
    pin_hash             TEXT,
    pin_salt             TEXT,
    CHECK (invited_date IS NULL
           OR invited_date >= join_date),
    CHECK (video_submitted_date IS NULL
           OR (invited_date IS NOT NULL AND video_submitted_date >= invited_date)),
    CHECK (video_approved_date IS NULL
           OR (video_submitted_date IS NOT NULL AND video_approved_date >= video_submitted_date)),
    CHECK (shirt_received_date IS NULL
           OR (video_approved_date IS NOT NULL AND shirt_received_date >= video_approved_date)),
    CHECK (status != 'active'
           OR shirt_received_date IS NOT NULL)
);


CREATE TABLE IF NOT EXISTS hours_log (
    hours_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    volunteer_id INTEGER NOT NULL,
    event_name   TEXT NOT NULL,
    start_time   TEXT NOT NULL,
    end_time     TEXT NOT NULL,
    CHECK (end_time > start_time),
    FOREIGN KEY (volunteer_id) REFERENCES volunteers (volunteer_id)
);


CREATE TABLE IF NOT EXISTS redemptions (
    redemption_id INTEGER PRIMARY KEY AUTOINCREMENT,
    volunteer_id  INTEGER NOT NULL,
    redeemed_item TEXT NOT NULL,
    points_used   INTEGER NOT NULL CHECK (points_used > 0),
    redeemed_date TEXT NOT NULL,
    FOREIGN KEY (volunteer_id) REFERENCES volunteers (volunteer_id)
);
"""
@dataclass
class Volunteer:
    '''a specific individual who will be completing activation steps,
    volunteering hours, earning points, and redeeming points for items'''
    volunteer_id: int
    first_name: str
    last_name: str
    phone: str | None
    email: str | None 
    join_date: str 
    status: str
    invited_date: str | None
    video_submitted_date: str | None
    video_approved_date: str | None
    shirt_received_date: str | None 

def get_volunteer(volunteer_id) -> Volunteer | None:
    '''a lookup function that goes to the volunteers table with a volunteer_id
    and returns a Volunteer Object if the id exists or None if id doesn't exist'''
    # 1. Make a connection
    conn = connect()
    # 2. lookup the row based on the volunteer_id using sql in a try block
    try:
        row = conn.execute('''SELECT volunteer_id, first_name, last_name, phone, email, join_date, status,
       invited_date, video_submitted_date, video_approved_date, shirt_received_date 
       FROM volunteers 
       WHERE volunteer_id = ?''', (volunteer_id,)).fetchone()
    # 3. close connection
    finally:
        conn.close()
    # 4. return Volunteer(*row) if sucessful, None if not. 
    if row is None:
        return None
    else:
        return Volunteer(*row)


def init_db():
    '''Function responsible for building the three tables, volunteers,
        hours_log, and redemptions. It will make a connection, hand SCHEMA 
        to SQLite, save, and close the connection.
    '''
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()

