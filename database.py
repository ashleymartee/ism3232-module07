# database.py
# Author: Ashley Marte

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_facility(db_file, facility_id):
    """Return one facility with its borrower's details, or None if the ID is not exact."""
    return query_one(
        db_file,
        "SELECT f.*, b.borrower_name, b.industry, b.headquarters "
        "FROM facilities f JOIN borrowers b ON f.borrower_id = b.borrower_id "
        "WHERE f.facility_id = ?",
        (facility_id,),
    )


def find_covenant_tests(db_file, facility_id):
    """Return the recorded covenant tests for one facility, newest first."""
    return query_all(
        db_file,
        "SELECT * FROM covenant_tests WHERE facility_id = ? ORDER BY test_date DESC",
        (facility_id,),
    )


def facilities_due_between(db_file, start_date, end_date):
    """Return facilities whose next reporting date falls between two dates."""
    return query_all(
        db_file,
        "SELECT * FROM facilities WHERE next_reporting_date BETWEEN ? AND ? "
        "ORDER BY next_reporting_date",
        (start_date, end_date),
    )


def add_change_request(db_file, facility_id, new_value):
    """File a change request as waiting and return its number."""
    return change(
        db_file,
        "INSERT INTO change_requests (facility_id, new_value) VALUES (?, ?)",
        (facility_id, new_value),
    )


def find_request(db_file, number):
    """Return one change request, or None."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return every request still waiting, oldest first."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Change the reporting date, then mark the request approved. Only once."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE facilities SET next_reporting_date = ? WHERE facility_id = ?",
        (request["new_value"], request["facility_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Mark the request rejected. The facility is not touched."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_facilities(db_file):
    """Return every facility, for main.py."""
    return query_all(db_file, "SELECT * FROM facilities ORDER BY facility_id")


def status_report(db_file):
    """Return how many facilities have each status."""
    sql = (
        "SELECT status, COUNT(*) AS facilities "
        "FROM facilities GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def update_facility_status(db_file, facility_id, status):
    """Set the status of one facility."""
    change(
        db_file,
        "UPDATE facilities SET status = ? WHERE facility_id = ?",
        (status, facility_id),
    )


def facility_ids(db_file):
    """Return every facility ID, for the dropdown."""
    rows = query_all(db_file, "SELECT facility_id FROM facilities ORDER BY facility_id")
    return [row["facility_id"] for row in rows]


def reset_database(db_file):
    """Delete all four tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS covenant_tests")
    conn.execute("DROP TABLE IF EXISTS facilities")
    conn.execute("DROP TABLE IF EXISTS borrowers")
    conn.commit()
    conn.close()
    create_tables(db_file)


def portfolio_rows(db_file):
    """Return every facility with its borrower's name and industry."""
    sql = (
        "SELECT f.facility_id, b.borrower_name, b.industry, f.facility_type, "
        "f.commitment_amount, f.outstanding_balance, f.maturity_date, "
        "f.next_reporting_date, f.status "
        "FROM facilities f JOIN borrowers b ON b.borrower_id = f.borrower_id "
        "ORDER BY f.facility_id"
    )
    return query_all(db_file, sql)


def covenant_rows(db_file):
    """Return every covenant test, ordered by facility."""
    sql = (
        "SELECT test_id, facility_id, covenant_name, actual_value, "
        "threshold_value, result_status, test_date "
        "FROM covenant_tests ORDER BY facility_id, test_date"
    )
    return query_all(db_file, sql)


def all_requests(db_file):
    """Return every change request, newest first."""
    sql = (
        "SELECT number, facility_id, new_value, status "
        "FROM change_requests ORDER BY number DESC"
    )
    return query_all(db_file, sql)
