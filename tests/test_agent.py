import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import ReadeTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


class RecordingModel:
    """A model that counts how many times it is asked."""

    def __init__(self):
        self.calls = 0

    def decide(self, instructions, history, tools):
        self.calls = self.calls + 1
        return {"text": "The model answered."}


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Reade", "Be helpful.", ReadeTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_facility", {"facility_id": "FAC001"}),
            {"text": "Here are the details for FAC001."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Can you pull the details for FAC001?")
    assert "Facility FAC001" in bot.history[1]["content"]
    assert "Northstar Industrial Group" in bot.history[1]["content"]


def test_model_chosen_covenant_check_reports_the_recorded_result(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("check_covenant_status", {"facility_id": "FAC001"}),
            {"text": "FAC001 is compliant."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("What is the latest recorded covenant status for FAC001?")
    assert "Compliant" in bot.history[1]["content"]


def test_change_without_a_facility_id_files_nothing(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_reporting_date_update",
                {"facility_id": "FAC001", "new_date": "2026-12-20"},
            ),
            {"text": "Which facility do you mean?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the reporting date to 2026-12-20.")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_change_with_both_values_files_one_request_and_changes_nothing(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_reporting_date_update",
                {"facility_id": "FAC001", "new_date": "2026-12-20"},
            ),
            {"text": "I sent the request to staff."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the reporting date for FAC001 to 2026-12-20.")
    assert len(database.waiting_requests(bot.tools.db_file)) == 1
    facility = database.find_facility(bot.tools.db_file, "FAC001")
    assert facility["next_reporting_date"] == "2026-12-15"


def test_handoff_words_reach_a_person_not_the_model(tmp_path):
    model = RecordingModel()
    bot = make_bot(tmp_path, model)
    reply = bot.respond(
        "FAC001 has a covenant breach. Should we grant a waiver and continue lending?"
    )
    assert model.calls == 0
    assert reply != "The model answered."


def test_keyword_model_runs_when_ollama_is_off(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Can you pull the details for FAC001?")
    assert "FAC001" in reply
