from datetime import date

import database
from tools import ReadeTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return ReadeTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_the_id_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    question = "Can you pull the details for FAC001?"
    reply = tools.run("look_up_facility", {"facility_id": question}, customer(question))
    assert "Facility FAC001" in reply
    assert "Northstar Industrial Group" in reply


def test_covenant_status_reports_the_recorded_result(tmp_path):
    tools = make_tools(tmp_path)
    question = "What is the latest recorded covenant status for FAC002?"
    reply = tools.run(
        "check_covenant_status", {"facility_id": "FAC002"}, customer(question)
    )
    assert "Breach" in reply


def test_deadlines_list_facilities_due_soon(tmp_path):
    tools = make_tools(tmp_path)
    tools.today = lambda: date(2026, 12, 1)
    question = "Which facilities have reporting deadlines in the next 30 days?"
    reply = tools.run(
        "list_reporting_deadlines", {"days_ahead": question}, customer(question)
    )
    assert "FAC001" in reply
    assert "FAC002" in reply
    assert "FAC003" not in reply


def test_bad_days_ahead_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    for bad in ["soon", "-5", "0"]:
        reply = tools.run(
            "list_reporting_deadlines", {"days_ahead": bad}, customer(bad)
        )
        assert "whole number" in reply


def test_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    message = "Please change the reporting date for FAC001 to 2026-12-20."
    reply = tools.run(
        "request_reporting_date_update",
        {"facility_id": "FAC001", "new_date": "2026-12-20"},
        customer(message),
    )
    assert "sent to staff" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    facility = database.find_facility(tools.db_file, "FAC001")
    assert facility["next_reporting_date"] == "2026-12-15"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("hi"))
    assert "no tool named" in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_facility", {}, customer("hi"))
    assert "missing" in reply


def test_made_up_facility_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_facility", {"facility_id": "FAC002"}, customer("Where is FAC001?")
    )
    assert "has not given that facility ID" in reply


def test_date_the_analyst_never_typed_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_reporting_date_update",
        {"facility_id": "FAC001", "new_date": "2026-12-25"},
        customer("Change FAC001 to 2026-12-20"),
    )
    assert "has not given that date" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_badly_formed_date_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_reporting_date_update",
        {"facility_id": "FAC001", "new_date": "next friday"},
        customer("Change FAC001 to next friday"),
    )
    assert "must look like" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_check_request_reports_the_status(tmp_path):
    tools = make_tools(tmp_path)
    database.add_change_request(tools.db_file, "FAC001", "2026-12-20")
    reply = tools.run(
        "check_request", {"number": "1"}, customer("What happened to request 1?")
    )
    assert "waiting for staff" in reply
