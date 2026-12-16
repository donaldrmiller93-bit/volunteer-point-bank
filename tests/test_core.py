"""Test that proves core can be imported, init_db creates the tables needed,
 pytest fixtures don't point the tests to the real database, init_db can
  safely be called multiple times, foreign_keys are turned on with every
  connection, the database rejects a volunteer who is active without
  a shirt_received_date, get_volunteer returns none if volunteer_id doesn't 
  exist, add_volunteer saves to database correctly, and the data validation
  in core.py is working (no blank name, dates are ISO format)"""
import core
import pytest
from sqlite3 import IntegrityError
from datetime import date 


@pytest.fixture
def db(tmp_path, monkeypatch):
    """pytest fixture sets up the path and enviorn var for tests"""
    path = tmp_path / "test.db"
    monkeypatch.setenv("VPB_DB", str(path))
    core.init_db()

    

def test_init_db_creates_tables(db):
    """test whether the init_db fnct creates the three tables 
    volunteer, hours_log, and redemptions"""
    #1 open connection 
    conn = core.connect()
    #2 run sqlite_master query and get every row back
    rows = conn.execute("""SELECT name FROM sqlite_master WHERE type = 'table'""").fetchall() 
    #3 close connection
    conn.close()
    # 4 turn the rows into plain list of table names
    #the cursor returned in step 2 returns a list of tuples, each tuple 
    #holds the name of the tables
    table_names = []
    for row in rows:
        table_names.append(row[0])
    #5 Assert each of the three tables is in that list
    assert "volunteers" in table_names
    assert "hours_log" in table_names
    assert "redemptions" in table_names

def test_db_fixture_uses_temp_files(db):
    """tests the test, makes sure that the db fixture doesn't point to the 
    real database if a typo in this file occurs"""
    fetched_path =  core.get_db_path()
    assert fetched_path.endswith("test.db")

def test_init_db_twice(db):
    """this proves that init_db() does not crash the core when called
    multiple times and that the data survives multiple calls of init_db()"""
    # 1. Open a connection, insert one volunteer, commit, close
    conn = core.connect()
    conn.execute('''
        INSERT INTO volunteers (first_name, last_name, join_date) VALUES (?, ?, ?)''', 
        ("Joe", "Blow", "2026-01-01"), 
    )
    conn.commit()
    conn.close()
    # 2. Call init_db() again (fixture already called it once at the start of the test)
    core.init_db()
    # 3. Open a connection, count the rows in the volunteers table, close
    conn = core.connect()
    row = conn.execute("""SELECT COUNT(*) FROM volunteers""").fetchone() 
    count = row[0]
    conn.close()
    # 4. Assert the count is 1
    assert count == 1 

def test_foreign_keys_on(db):
    """Proves that foreign_keys are on."""
    # 1. Open a connection with core's connect() fnct
    conn = core.connect()
    # 2. Run PRAGMA foreign_keys and fetch the one row
    foreign_key_status = conn.execute('PRAGMA foreign_keys').fetchone()
    # 3. Close connection
    conn.close()
    # 4. assert if foreign_keys are on (1)
    assert foreign_key_status[0] == 1 

def test_active_needs_shirt_date(db):
    """Proves the database adheres to the logic of the 'Volunteer Pipeline' 
    i.e. a volunteer cannot be active without a received_shirt_date"""
    # 1. Open connection.
    conn = core.connect()
    # 2. with pytest.raises block volunteer that is active without any dates 
    with pytest.raises(IntegrityError):
        conn.execute('''INSERT INTO volunteers (first_name, last_name, join_date,
        status) VALUES (?, ?, ?, ?)''', ("Jane", "Blow", "2026-01-01", "active"),
        )
    # 3. Close connection. 
    conn.close() 

def test_get_volunteer_missing_returns_none(db):
    """proves get_volunteer returns None if the volunteer_id doesn't exist"""
    result = core.get_volunteer(1) 
    assert result is None

def test_add_volunteer_saves_record(db):
    """Proves that add_volunteer actually saves multiple insertions of
      volunteers to volunteers table"""
    volunteer_id = core.add_volunteer("Joe", "Blow", "1234567890", "joe.blow@email.com" )
    volunteer = core.get_volunteer(volunteer_id) 
    assert volunteer is not None
    assert volunteer.first_name == "Joe"
    assert volunteer.last_name == "Blow"
    assert volunteer.join_date == date.today().isoformat() 
    assert volunteer.status == "pending" #proves column default is working 
    volunteer_id = core.add_volunteer("Jane", "blow", "0987654321", "jane.blow@email.com")
    volunteer = core.get_volunteer(volunteer_id)
    assert volunteer is not None
    assert volunteer.first_name == "Jane"
    assert volunteer.last_name == "blow"
    assert volunteer.join_date == date.today().isoformat() 
    assert volunteer.status == "pending"

def test_add_volunteer_blank_name_raises(db):
    """proves that passing a blank name into add_volunteer will cause it
    raise a ValueError"""
    with pytest.raises(ValueError):
        core.add_volunteer(" ", "Blow", "1234567890", "jane.blow@email.com")
    

def test_add_volunteer_non_iso_date_format_raises(db):
    """Proves that a ValueError is raised if join_date is not YYYY-MM-DD"""
    with pytest.raises(ValueError):
        core.add_volunteer("Joe", "Blow", "1234567890", "joe.blow@email.com", join_date="01-01-2026")

def test_add_volunteer_compact_date_format_raises(db):
    """Proves that a ValueError is raised if join_date is compact format YYYYMMDD"""
    with pytest.raises(ValueError):
        core.add_volunteer("Joe", "Blow", "1234567890", "joe.blow@email.com", join_date="20260101")

def test_complete_step_invited(db):
    """Proves that complete_step can add the date a volunteer was invited
    to the volunteer table"""
    new_id = core.add_volunteer("Joe", "Blow")
    core.complete_step(new_id, "invited", "2026-12-15")
    assert core.get_volunteer(new_id).invited_date == "2026-12-15"
    