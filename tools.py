# tools.py
# Author: Ashley Marte

from datetime import date, datetime, timedelta

import database


class ReadeTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def today(self):
        """Return today's date. Tests replace this so they use a fixed day."""
        return datetime.now().astimezone().date()

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_facility,
            self.check_covenant_status,
            self.list_reporting_deadlines,
            self.request_reporting_date_update,
            self.check_request,
        ]

    def look_up_facility(self, facility_id):
        """Look up one facility and its borrower's details.

        Args:
            facility_id: The facility ID, like FAC001.
        """
        for word in facility_id.upper().split():
            facility = database.find_facility(self.db_file, word.strip("?.!,"))
            if facility is not None:
                return (
                    f"Facility {facility['facility_id']} "
                    f"({facility['facility_type']}) belongs to "
                    f"{facility['borrower_name']} ({facility['industry']}, "
                    f"{facility['headquarters']}). "
                    f"Commitment ${facility['commitment_amount']:,.0f}, "
                    f"outstanding ${facility['outstanding_balance']:,.0f}, "
                    f"matures {facility['maturity_date']}, "
                    f"next reporting date {facility['next_reporting_date']}, "
                    f"status {facility['status']}."
                )
        return "No facility with that ID was found. Facility IDs look like FAC001."

    def check_covenant_status(self, facility_id):
        """Look up the latest recorded covenant test for one facility.

        Args:
            facility_id: The facility ID, like FAC001.
        """
        for word in facility_id.upper().split():
            word = word.strip("?.!,")
            if database.find_facility(self.db_file, word) is not None:
                tests = database.find_covenant_tests(self.db_file, word)
                if tests == []:
                    return f"No covenant tests are recorded for facility {word}."
                latest = tests[0]
                return (
                    f"Latest recorded covenant test for facility {word}: "
                    f"{latest['covenant_name']} on {latest['test_date']} was "
                    f"{latest['result_status']} (actual {latest['actual_value']}, "
                    f"threshold {latest['threshold_value']})."
                )
        return "No facility with that ID was found. Facility IDs look like FAC001."

    def list_reporting_deadlines(self, days_ahead):
        """Find facilities whose next reporting date is within the next days_ahead days.

        Args:
            days_ahead: How many days ahead to look, a positive whole number like 30.
        """
        days = None
        for word in str(days_ahead).split():
            word = word.strip("?.!,")
            if word.isdigit():
                days = int(word)
                break
        if days is None or days < 1 or days > 3650:
            return "days_ahead must be a whole number from 1 to 3650, like 30."
        start = self.today()
        end = start + timedelta(days=days)
        due = database.facilities_due_between(
            self.db_file, start.isoformat(), end.isoformat()
        )
        if due == []:
            return f"No facilities have a reporting date in the next {days} days."
        lines = []
        for facility in due:
            lines.append(
                f"{facility['facility_id']} on {facility['next_reporting_date']}"
            )
        return f"Reporting deadlines in the next {days} days: " + "; ".join(lines) + "."

    def request_reporting_date_update(self, facility_id, new_date):
        """Ask staff to change one facility's next reporting date. Staff must approve it.

        Args:
            facility_id: The facility ID, like FAC001.
            new_date: The new reporting date, like 2026-12-20.
        """
        facility_id = facility_id.upper()
        if database.find_facility(self.db_file, facility_id) is None:
            return "No facility with that ID was found. Facility IDs look like FAC001."
        try:
            parsed = date.fromisoformat(new_date.strip())
        except ValueError:
            return "The new date must look like 2026-12-20."
        number = database.add_change_request(
            self.db_file, facility_id, parsed.isoformat()
        )
        return (
            f"Request {number} was sent to staff. "
            "The reporting date has not changed yet."
        )

    def check_request(self, number):
        """Check what staff decided about one change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        facility_id = request["facility_id"]
        if request["status"] == "waiting":
            return f"Request {number} for facility {facility_id} is waiting for staff."
        return f"Request {number} for facility {facility_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_facility":
            facility_id = self.clean(arguments, "facility_id")
            if facility_id == "":
                return "The facility ID is missing. Ask the analyst for it."
            if not self.customer_said(history, facility_id):
                return "The analyst has not given that facility ID. Ask them for it."
            return self.look_up_facility(facility_id)
        if name == "check_covenant_status":
            facility_id = self.clean(arguments, "facility_id")
            if facility_id == "":
                return "The facility ID is missing. Ask the analyst for it."
            if not self.customer_said(history, facility_id):
                return "The analyst has not given that facility ID. Ask them for it."
            return self.check_covenant_status(facility_id)
        if name == "list_reporting_deadlines":
            days_ahead = self.clean(arguments, "days_ahead")
            if days_ahead == "":
                return "The number of days is missing. Ask the analyst for it."
            return self.list_reporting_deadlines(days_ahead)
        if name == "request_reporting_date_update":
            facility_id = self.clean(arguments, "facility_id")
            new_date = self.clean(arguments, "new_date")
            if facility_id == "" or new_date == "":
                return "The facility ID and the new date are both needed."
            if not self.customer_said(history, facility_id):
                return "The analyst has not given that facility ID. Ask them for it."
            if not self.customer_said(history, new_date):
                return "The analyst has not given that date. Ask them for it."
            return self.request_reporting_date_update(facility_id, new_date)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the analyst for it."
            if not self.customer_said(history, number):
                return "The analyst has not given that request number. Ask them for it."
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
