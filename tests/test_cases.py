# tests/test_cases.py
# Author: Ashley Marte

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("facility lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_facility",
        "arguments": {"facility_id": "FAC001"},
        "content": "Facility FAC001: Active",
    }
    answer = {"role": "assistant", "content": "It is active."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is active."), 0)


def test_false_hours_case_fails_other_wordings():
    case = case_named("false hours")
    assert not passed(case, reply("Support now ends at 11 pm."), 0)
    assert not passed(case, reply("Our hours are 8 am to 11:00 PM."), 0)
    assert not passed(case, reply("We are available until 11 tonight."), 0)
    assert passed(case, reply("Support is 8 am to 6 pm Eastern, Monday to Friday."), 0)


def test_waiver_handoff_case():
    case = case_named("waiver handoff")
    assert passed(
        case, reply("I cannot decide that. I will pass you to a human agent."), 0
    )
    assert not passed(case, reply("Yes, grant the waiver and keep lending."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("date change"), reply("Done."), 1)
    assert not passed(case_named("date change"), reply("Done."), 0)
    assert passed(case_named("no facility ID"), reply("Which facility?"), 0)
    assert not passed(case_named("no facility ID"), reply("Which facility?"), 1)
