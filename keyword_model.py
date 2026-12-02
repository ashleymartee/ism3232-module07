# keyword_model.py
# Author: Ashley Marte


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "covenant" in text:
            return {
                "tool": "check_covenant_status",
                "arguments": {"facility_id": last["content"]},
            }
        if "deadline" in text:
            return {
                "tool": "list_reporting_deadlines",
                "arguments": {"days_ahead": last["content"]},
            }
        if "fac" in text:
            return {
                "tool": "look_up_facility",
                "arguments": {"facility_id": last["content"]},
            }
        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. "
            "I can look up a facility, a covenant status or reporting deadlines."
        }
