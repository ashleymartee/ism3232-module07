import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_facilities(db_file)) == 3


def test_find_facility_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_facility(db_file, "FAC001")["borrower_name"] == (
        "Northstar Industrial Group"
    )
    assert database.find_facility(db_file, "FAC00") is None


def test_sql_in_a_facility_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_facility(db_file, "FAC001' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "FAC001", "2026-12-20")
    assert number == 1
    assert len(database.waiting_requests(db_file)) == 1
    assert database.find_facility(db_file, "FAC001")["next_reporting_date"] == (
        "2026-12-15"
    )


def test_approve_changes_the_reporting_date_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "FAC001", "2026-12-20")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_facility(db_file, "FAC001")["next_reporting_date"] == (
        "2026-12-20"
    )
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "FAC001", "2026-12-20")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_facility(db_file, "FAC001")["next_reporting_date"] == (
        "2026-12-15"
    )
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."


def test_deadlines_between_two_dates(tmp_path):
    db_file = make_db(tmp_path)
    due = database.facilities_due_between(db_file, "2026-12-01", "2026-12-31")
    assert [f["facility_id"] for f in due] == ["FAC001", "FAC002"]


def test_status_report_counts_facilities(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "Active", "facilities": 3},
    ]


def test_update_facility_status(tmp_path):
    db_file = make_db(tmp_path)
    database.update_facility_status(db_file, "FAC001", "Watch")
    rows = database.query_all(
        db_file,
        "SELECT status FROM facilities WHERE facility_id = ?",
        ("FAC001",),
    )
    assert rows[0]["status"] == "Watch"


def test_update_facility_status_leaves_others_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.update_facility_status(db_file, "FAC001", "Watch")
    rows = database.query_all(
        db_file,
        "SELECT status FROM facilities WHERE facility_id = ?",
        ("FAC002",),
    )
    assert rows[0]["status"] == "Active"


def test_portfolio_rows_join_borrowers(tmp_path):
    db_file = make_db(tmp_path)
    rows = database.portfolio_rows(db_file)
    assert len(rows) == 3
    assert rows[0]["facility_id"] == "FAC001"
    assert rows[0]["borrower_name"] == "Northstar Industrial Group"
