#Test Code to prove that core.py is able to be imported
import core
import pytest

@pytest.fixture
def db(tmp_path, monkeypatch):
    '''pytest fixture sets up the path and enviorn var for tests'''
    path = tmp_path / "test.db"
    monkeypatch.setenv("VPB_DB", str(path))
    core.init_db()

    

def test_init_db_creates_tables(db):
    '''test whether the init_db fnct creates the three tables 
    volunteer, hours_log, and redemptions'''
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
    '''tests the test, makes sure that the db fixture doesn't point to the 
    real database if a typo in this file occurs'''
    fetched_path =  core.get_db_path()
    assert fetched_path.endswith("test.db")
