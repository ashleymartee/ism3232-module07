# app.py
# Author: Ashley Marte

import hmac
import re
from datetime import date, datetime

import pandas as pd
import streamlit as st

from agent import SupportChatbot
from database import (
    add_change_request,
    all_facilities,
    all_requests,
    approve_request,
    covenant_rows,
    create_tables,
    facility_ids,
    find_request,
    portfolio_rows,
    reject_request,
    status_report,
    update_facility_status,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from legal import CONTACT_EMAIL, show_legal
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME, STAFF_CODE
from style import (
    apply_dash_style,
    apply_home_style,
    chapters_html,
    dash_footer,
    finale_html,
    hero_html,
    home_footer,
    page_head,
    sidebar_brand,
    stat_band,
)
from tools import ReadeTools

ASSISTANT_NAME = "Reade"

SSN_PATTERN = re.compile(r"\b\d{3}-?\d{2}-?\d{4}\b")

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"

QUICK_QUESTIONS = {
    "Pull FAC001 details": "Can you pull the details for FAC001?",
    "Covenant status": "What is the latest recorded covenant status for FAC001?",
    "Deadlines in 30 days": "Which facilities have a reporting date in the next 30 days?",
    "Change a date": "Please change the reporting date for FAC001 to 2026-12-20.",
}

PAGES = [
    "Overview",
    "Portfolio",
    "Covenants",
    "Calendar",
    "Requests",
    "Risk and stress",
    "Chat",
]
STAFF_PAGE = "Staff"
ABOUT_PAGE = "About and legal"

NAV_CSS = """
<style>
[data-testid="stToolbar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] {
  visibility: visible !important;
}
[data-testid="stSidebar"] .stButton { margin: 0 0 .2rem; }
[data-testid="stSidebar"] .stButton > button {
  width: 100%; justify-content: flex-start; text-align: left; white-space: pre;
  background: transparent !important; color: #F2EBDD !important;
  border: 1px solid transparent !important; border-radius: 8px; padding: .55rem .8rem;
}
[data-testid="stSidebar"] .stButton > button p { color: #F2EBDD !important; text-align: left; }
[data-testid="stSidebar"] .stButton > button:hover { background: rgba(217,177,90,.15) !important; }
[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
  background: rgba(217,177,90,.22) !important; border-left: 3px solid #D9B15A !important;
}
</style>
"""

FACILITY_COLUMNS = {
    "facility_id": st.column_config.TextColumn("Facility"),
    "borrower_name": st.column_config.TextColumn("Borrower"),
    "industry": st.column_config.TextColumn("Industry"),
    "facility_type": st.column_config.TextColumn("Type"),
    "commitment_amount": st.column_config.NumberColumn("Commitment", format="$%.0f"),
    "outstanding_balance": st.column_config.NumberColumn("Outstanding", format="$%.0f"),
    "maturity_date": st.column_config.TextColumn("Maturity"),
    "next_reporting_date": st.column_config.TextColumn("Next report"),
    "status": st.column_config.TextColumn("Status"),
}

st.set_page_config(
    page_title="Reade Intelligence",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def esc(text):
    """Escape $ so Streamlit does not read it as math."""
    return str(text).replace("$", "\\$")


def show(text):
    """Write text in the page."""
    st.markdown(esc(text))


def money(amount):
    """Format a dollar amount for display."""
    return f"${amount:,.0f}"


def today():
    """Return today's date in this computer's own time zone."""
    return datetime.now().astimezone().date()


def short_money(amount):
    """Format a large dollar amount in millions, for the small tiles."""
    return f"${amount / 1_000_000:,.1f}M"


def days_until(text):
    """Return the days from today to an ISO date, or None if it is not a date."""
    try:
        return (date.fromisoformat(text) - today()).days
    except (TypeError, ValueError):
        return None


def due_within(rows, limit):
    """Return (days, facility) pairs reporting within limit days, soonest first."""
    found = []
    for row in rows:
        days = days_until(row["next_reporting_date"])
        if days is not None and days <= limit:
            found.append((days, row))
    return sorted(found, key=lambda pair: pair[0])


def totals(rows, tests):
    """Return total commitments, total outstanding and the number of breaches."""
    commitments = sum(r["commitment_amount"] for r in rows)
    outstanding = sum(r["outstanding_balance"] for r in rows)
    breaches = len([t for t in tests if t["result_status"] == "Breach"])
    return commitments, outstanding, breaches


def balance_chart(rows):
    """Draw commitment and outstanding balance for each facility."""
    chart = pd.DataFrame(rows).set_index("facility_id")[
        ["commitment_amount", "outstanding_balance"]
    ]
    chart.columns = ["Commitment", "Outstanding"]
    st.bar_chart(chart, color=["#B8892B", "#1F3A2F"])


# ---------- analysis ----------


def is_minimum(test):
    """A minimum covenant must stay above its threshold; others must stay below."""
    return test["covenant_name"].lower().startswith("minimum")


def headroom(test):
    """Return how far a covenant is from its limit. Negative means in breach."""
    if is_minimum(test):
        return test["actual_value"] - test["threshold_value"]
    return test["threshold_value"] - test["actual_value"]


def headroom_pct(test):
    """Return headroom as a share of the threshold."""
    threshold = abs(test["threshold_value"])
    return headroom(test) / threshold if threshold else 0.0


def covenant_ok(test, actual):
    """Return True if this actual value would pass the covenant."""
    if is_minimum(test):
        return actual >= test["threshold_value"]
    return actual <= test["threshold_value"]


def risk_scores(rows, tests):
    """Score every facility from 0 to 100 and say why."""
    scored = []
    for row in rows:
        points = 0
        reasons = []
        for test in tests:
            if test["facility_id"] != row["facility_id"]:
                continue
            pct = headroom_pct(test)
            if test["result_status"] == "Breach" or pct < 0:
                points += 40
                reasons.append(f"{test['covenant_name']} is in breach")
            elif pct < 0.15:
                points += 20
                reasons.append(f"{test['covenant_name']} has only {pct:.0%} headroom")
            elif pct < 0.30:
                points += 10
                reasons.append(f"{test['covenant_name']} headroom is {pct:.0%}")
        used = (
            row["outstanding_balance"] / row["commitment_amount"]
            if row["commitment_amount"]
            else 0
        )
        if used >= 0.9:
            points += 20
            reasons.append(f"{used:.0%} drawn, almost no room left")
        elif used >= 0.75:
            points += 10
            reasons.append(f"{used:.0%} drawn")
        days = days_until(row["next_reporting_date"])
        if days is None:
            points += 10
            reasons.append("reporting date is missing or not a date")
        elif days < 0:
            points += 20
            reasons.append(f"report is {-days} days overdue")
        elif days <= 14:
            points += 10
            reasons.append(f"report due in {days} days")
        if row["status"] != "Active":
            points += 15
            reasons.append(f"status is {row['status']}")
        left = days_until(row["maturity_date"])
        if left is not None and 0 <= left <= 730:
            points += 10
            reasons.append("matures within 2 years")
        points = min(points, 100)
        level = "High" if points >= 50 else "Medium" if points >= 25 else "Low"
        scored.append(
            {
                "facility_id": row["facility_id"],
                "borrower": row["borrower_name"],
                "score": points,
                "level": level,
                "reasons": "; ".join(reasons) if reasons else "No flags",
            }
        )
    return sorted(scored, key=lambda item: item["score"], reverse=True)


def borrower_totals(rows):
    """Return commitments added up for each borrower."""
    found = {}
    for row in rows:
        name = row["borrower_name"]
        found[name] = found.get(name, 0) + row["commitment_amount"]
    return found


def concentration_index(rows):
    """Return the HHI of borrower commitments (0 to 10,000) and a label."""
    commitments = sum(r["commitment_amount"] for r in rows)
    if not commitments:
        return 0, "empty"
    index = sum((v / commitments * 100) ** 2 for v in borrower_totals(rows).values())
    if index > 2500:
        return index, "highly concentrated"
    if index > 1500:
        return index, "moderately concentrated"
    return index, "diversified"


def insights(rows, tests, scores):
    """Write plain-English findings from the numbers."""
    if not rows:
        return ["There are no facilities in the book."]
    commitments, outstanding, breaches = totals(rows, tests)
    lines = [
        (
            f"The book is {outstanding / commitments:.0%} drawn: "
            f"{short_money(outstanding)} of {short_money(commitments)} committed, "
            f"with {short_money(commitments - outstanding)} still undrawn."
        )
    ]
    by_borrower = borrower_totals(rows)
    top, top_amount = max(by_borrower.items(), key=lambda pair: pair[1])
    index, label = concentration_index(rows)
    lines.append(
        f"{top} is {top_amount / commitments:.0%} of all commitments. "
        f"The concentration index is {index:,.0f}, so the book is {label}."
    )
    if breaches:
        names = [
            f"{t['facility_id']} ({t['covenant_name']})"
            for t in tests
            if t["result_status"] == "Breach"
        ]
        lines.append(f"{breaches} covenant breach(es): {', '.join(names)}.")
    else:
        lines.append("No covenant is in breach.")
    tight = [t for t in tests if 0 <= headroom_pct(t) < 0.15]
    if tight:
        lines.append(
            f"{len(tight)} covenant(s) pass with less than 15% headroom and could "
            "breach on a small slip."
        )
    worst = scores[0]
    lines.append(
        f"Highest risk is {worst['facility_id']} ({worst['borrower']}), scoring "
        f"{worst['score']} of 100: {worst['reasons']}."
    )
    soon = due_within(rows, 30)
    overdue = len([1 for days, _ in soon if days < 0])
    lines.append(
        f"{len(soon)} report(s) are due in the next 30 days, {overdue} already overdue."
    )
    return lines


def stress_test(rows, tests, draw_pct, worsen_pct):
    """Draw part of the undrawn commitments and worsen every covenant metric."""
    facility_table = []
    for row in rows:
        undrawn = row["commitment_amount"] - row["outstanding_balance"]
        after = row["outstanding_balance"] + undrawn * draw_pct / 100
        facility_table.append(
            {
                "Facility": row["facility_id"],
                "Drawn now": row["outstanding_balance"],
                "Drawn after": after,
                "Utilization now": row["outstanding_balance"]
                / row["commitment_amount"],
                "Utilization after": after / row["commitment_amount"],
            }
        )
    covenant_table = []
    newly_broken = 0
    for test in tests:
        factor = 1 - worsen_pct / 100 if is_minimum(test) else 1 + worsen_pct / 100
        actual_after = test["actual_value"] * factor
        passes_now = test["result_status"] != "Breach"
        passes_after = covenant_ok(test, actual_after)
        newly_broken += 1 if passes_now and not passes_after else 0
        covenant_table.append(
            {
                "Facility": test["facility_id"],
                "Covenant": test["covenant_name"],
                "Actual now": test["actual_value"],
                "Actual after": round(actual_after, 2),
                "Threshold": test["threshold_value"],
                "Result after": "✅ Pass" if passes_after else "⚠️ Breach",
            }
        )
    return facility_table, covenant_table, newly_broken


# ---------- public homepage ----------


@st.dialog("Enter Reade")
def sign_in_dialog():
    """Ask for a demo profile. No account is created and nothing is saved."""
    st.caption(
        "No account is created and nothing is saved. Your profile lives only "
        "while this page is open."
    )
    with st.form("signup"):
        name = st.text_input("Display name", max_chars=40)
        role = st.selectbox("Role", ["Analyst", "Staff"])
        code = st.text_input("Staff passcode (Staff role only)", type="password")
        agreed = st.checkbox(
            "I understand this is a demo with sample data, and I will not "
            "enter personal or confidential information."
        )
        if st.form_submit_button("Create demo profile"):
            name = name.strip()
            if not name:
                st.error("Please enter a display name.")
            elif SSN_PATTERN.search(name):
                st.error("Please do not enter personal numbers.")
            elif not agreed:
                st.error("Please tick the box to continue.")
            elif role == "Staff" and not hmac.compare_digest(
                code.encode(), STAFF_CODE.encode()
            ):
                st.error("That staff passcode is not correct.")
            else:
                st.session_state.user = {"name": name, "role": role}
                st.rerun()


def home_page():
    """Show the public homepage, with two ways into the sign-in window."""
    apply_home_style()
    rows = portfolio_rows(DB_FILE)
    commitments, _, breaches = totals(rows, covenant_rows(DB_FILE))
    st.markdown(hero_html(), unsafe_allow_html=True)
    if st.button("Enter Reade  →", key="enter_top"):
        sign_in_dialog()
    st.markdown(chapters_html(commitments, len(rows), breaches), unsafe_allow_html=True)
    st.markdown(finale_html(), unsafe_allow_html=True)
    if st.button("Create your demo profile", key="enter_bottom"):
        sign_in_dialog()
    st.markdown(home_footer(CONTACT_EMAIL), unsafe_allow_html=True)


create_tables(DB_FILE)

if "user" not in st.session_state:
    home_page()
    st.stop()

# ---------- private dashboard ----------

apply_dash_style()
st.markdown(NAV_CSS, unsafe_allow_html=True)
user = st.session_state.user
is_staff = user["role"] == "Staff"

pages = list(PAGES)
if is_staff:
    pages.append(STAFF_PAGE)
pages.append(ABOUT_PAGE)

if st.session_state.get("page") not in pages:
    st.session_state.page = "Overview"

with st.sidebar:
    st.markdown(sidebar_brand(user["name"], user["role"]), unsafe_allow_html=True)
    st.markdown('<div class="rd-side-kicker">Navigate</div>', unsafe_allow_html=True)
    for number, name in enumerate(pages, start=1):
        current = st.session_state.page == name
        if st.button(
            f"{number:02d}   {name}",
            key=f"nav_{name}",
            type="primary" if current else "secondary",
        ):
            st.session_state.page = name
            st.rerun()
    st.markdown('<div class="rd-side-kicker">Assistant</div>', unsafe_allow_html=True)
    choice = st.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY], key="model_choice")
    st.caption(
        "If Ollama is not running, the keyword rules answer instead. "
        "They can look things up but cannot file a change request."
    )
    if st.button("Sign out", key="sign_out"):
        st.session_state.clear()
        st.rerun()

page = st.session_state.page

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        ASSISTANT_NAME, INSTRUCTIONS, ReadeTools(DB_FILE), KeywordModel()
    )
bot = st.session_state.bot
bot.model = make_model(choice)


def chat_panel(key, height, per_row, rerun):
    """Draw the quick questions, the conversation and the message form."""
    message = None
    names = list(QUICK_QUESTIONS)
    for start in range(0, len(names), per_row):
        columns = st.columns(per_row)
        for column, label in zip(columns, names[start : start + per_row]):
            if column.button(label, key=f"{key}_quick_{label}"):
                message = QUICK_QUESTIONS[label]
    history_box = st.container(height=height)
    with st.form(f"{key}_form", clear_on_submit=True):
        text = st.text_input(
            f"Message {ASSISTANT_NAME}",
            placeholder="Ask about a facility, a covenant test, or a change request",
        )
        sent = st.form_submit_button("Send")
    if sent and text.strip():
        message = text.strip()
    if message:
        if SSN_PATTERN.search(message):
            st.warning(
                "That looks like a Social Security number. For your safety it was "
                "not sent. Please do not enter personal numbers."
            )
        else:
            with st.spinner(f"{ASSISTANT_NAME} is thinking..."):
                bot.respond(message)
            if rerun:
                st.rerun()
    with history_box:
        shown = [m for m in bot.history if m["role"] != "tool"]
        if not shown:
            st.caption(
                f"Hi, I'm {ASSISTANT_NAME}. Pick a quick question or type below."
            )
        for entry in shown:
            with st.chat_message(entry["role"]):
                show(entry["content"])


@st.dialog("Reade, expanded chat", width="large")
def big_chat():
    """Show the same conversation in a large window."""
    chat_panel("big", height=460, per_row=4, rerun=False)


def priority_lines(tests, soon, waiting):
    """Return one line of text for each thing that needs attention today."""
    lines = []
    for test in tests:
        if test["result_status"] == "Breach":
            lines.append(
                f"⚠️ **{test['facility_id']}** · {test['covenant_name']} breach "
                f"(actual {test['actual_value']}, threshold {test['threshold_value']})"
            )
    for days, row in soon:
        when = f"due in {days} days" if days >= 0 else f"{-days} days overdue"
        lines.append(
            f"📅 **{row['facility_id']}** · report {when} ({row['next_reporting_date']})"
        )
    if waiting:
        lines.append(f"🖋️ **{len(waiting)}** change request(s) waiting for approval")
    return lines


def page_overview(rows, tests):
    """The daily briefing: totals, findings, and what needs attention."""
    hour = datetime.now().astimezone().hour
    hello = (
        "Good morning"
        if hour < 12
        else "Good afternoon"
        if hour < 18
        else "Good evening"
    )
    st.markdown(
        page_head(
            "Overview",
            f"{hello}, {user['name']}",
            "Your book at a glance: what is committed, what is drawn, and what needs you today.",
        ),
        unsafe_allow_html=True,
    )
    commitments, outstanding, breaches = totals(rows, tests)
    soon = due_within(rows, 30)
    scores = risk_scores(rows, tests)
    st.markdown(
        stat_band(
            [
                ("Facilities", len(rows)),
                ("Committed", short_money(commitments)),
                ("Drawn", short_money(outstanding)),
                ("Covenant breaches", breaches),
                ("Due in 30 days", len(soon)),
            ]
        ),
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.subheader("What the numbers say")
        for line in insights(rows, tests, scores):
            st.markdown("- " + esc(line))
    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.subheader("Commitment and balance")
            balance_chart(rows)
        with st.container(border=True):
            st.subheader("How much of each facility is drawn")
            for row in rows:
                share = row["outstanding_balance"] / row["commitment_amount"]
                st.progress(
                    min(share, 1.0),
                    text=f"{row['facility_id']} · {row['borrower_name']}: {share:.0%} drawn",
                )
    with right:
        with st.container(border=True):
            st.subheader("Risk ranking")
            for item in scores:
                icon = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}[item["level"]]
                st.markdown(
                    f"{icon} **{item['facility_id']}** · {item['level']} "
                    f"({item['score']}/100)"
                )
        with st.container(border=True):
            st.subheader("Today's priorities")
            waiting = waiting_requests(DB_FILE) if is_staff else []
            lines = priority_lines(tests, soon, waiting)
            for line in lines:
                st.markdown(line)
            if not lines:
                st.write("Nothing needs attention right now.")


def page_portfolio(rows):
    """Facilities, borrowers and exposure."""
    st.markdown(
        page_head(
            "Portfolio",
            "The book",
            "Every facility, who borrowed it, and how much is drawn.",
        ),
        unsafe_allow_html=True,
    )
    facilities_tab, borrowers_tab, exposure_tab = st.tabs(
        ["Facilities", "Borrowers", "Exposure"]
    )
    frame = pd.DataFrame(rows)
    with facilities_tab:
        pick = st.selectbox(
            "Open a facility", [r["facility_id"] for r in rows], key="pf_pick"
        )
        row = next(r for r in rows if r["facility_id"] == pick)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Status", row["status"])
        c2.metric("Commitment", money(row["commitment_amount"]))
        c3.metric("Outstanding", money(row["outstanding_balance"]))
        c4.metric(
            "Drawn", f"{row['outstanding_balance'] / row['commitment_amount']:.0%}"
        )
        st.caption(
            esc(
                f"{row['facility_type']} · {row['borrower_name']} · matures "
                f"{row['maturity_date']} · next report {row['next_reporting_date']}"
            )
        )
        st.dataframe(rows, hide_index=True, column_config=FACILITY_COLUMNS)
        st.download_button(
            "Download facilities as CSV",
            frame.to_csv(index=False),
            file_name="facilities.csv",
            mime="text/csv",
        )
    with borrowers_tab:
        by_borrower = frame.groupby(["borrower_name", "industry"], as_index=False).agg(
            Facilities=("facility_id", "count"),
            Commitment=("commitment_amount", "sum"),
            Outstanding=("outstanding_balance", "sum"),
        )
        by_borrower["Share of book"] = (
            by_borrower["Commitment"] / by_borrower["Commitment"].sum()
        )
        by_borrower.columns = [
            "Borrower",
            "Industry",
            "Facilities",
            "Commitment",
            "Outstanding",
            "Share of book",
        ]
        st.dataframe(
            by_borrower,
            hide_index=True,
            column_config={
                "Commitment": st.column_config.NumberColumn(
                    "Commitment", format="$%.0f"
                ),
                "Outstanding": st.column_config.NumberColumn(
                    "Outstanding", format="$%.0f"
                ),
                "Share of book": st.column_config.NumberColumn(
                    "Share of book", format="percent"
                ),
            },
        )
    with exposure_tab:
        left, right = st.columns(2)
        with left:
            st.subheader("By facility")
            balance_chart(rows)
        with right:
            st.subheader("Drawn balance by industry")
            by_industry = frame.groupby("industry")["outstanding_balance"].sum()
            st.bar_chart(by_industry, color="#7A1F2B")
        st.subheader("Maturity wall: balance coming due, by year")
        wall = (
            frame.assign(year=frame["maturity_date"].astype(str).str[:4])
            .groupby("year")["outstanding_balance"]
            .sum()
        )
        st.bar_chart(wall, color="#1F3A2F")
        total_share = (
            frame["outstanding_balance"].sum() / frame["commitment_amount"].sum()
        )
        st.progress(min(total_share, 1.0), text=f"Whole book: {total_share:.0%} drawn")


def page_covenants(tests):
    """Covenant test results and how much room is left."""
    st.markdown(
        page_head(
            "Covenants",
            "The watch",
            "Every recorded test, and how close each one sits to its limit.",
        ),
        unsafe_allow_html=True,
    )
    tests_tab, room_tab = st.tabs(["Tests", "Headroom"])
    with tests_tab:
        show_only = st.radio(
            "Show", ["All", "Compliant", "Breach"], horizontal=True, key="cv_filter"
        )
        table = [
            {
                "Facility": t["facility_id"],
                "Covenant": t["covenant_name"],
                "Actual": t["actual_value"],
                "Threshold": t["threshold_value"],
                "Result": ("⚠️ " if t["result_status"] == "Breach" else "✅ ")
                + t["result_status"],
                "Tested": t["test_date"],
            }
            for t in tests
            if show_only == "All" or t["result_status"] == show_only
        ]
        if table:
            st.dataframe(table, hide_index=True)
        else:
            st.write("No tests match that filter.")
    with room_tab:
        table = []
        for test in tests:
            pct = headroom_pct(test)
            flag = "Breach" if pct < 0 else "Tight" if pct < 0.15 else "Comfortable"
            table.append(
                {
                    "Facility": test["facility_id"],
                    "Covenant": test["covenant_name"],
                    "Headroom": round(headroom(test), 2),
                    "Headroom %": round(pct * 100, 1),
                    "Flag": flag,
                }
            )
        tight = [row for row in table if row["Flag"] != "Comfortable"]
        st.metric("Covenants that are tight or in breach", len(tight))
        st.dataframe(table, hide_index=True)
        if table:
            chart = pd.DataFrame(table).set_index("Facility")[["Headroom %"]]
            st.bar_chart(chart, color="#7A1F2B")
        st.caption(
            "Headroom % is the room left divided by the threshold. "
            "Negative means in breach. Under 15% is flagged as tight."
        )


def page_calendar(rows):
    """Reporting dates and maturities."""
    st.markdown(
        page_head(
            "Calendar",
            "What is coming",
            "Reporting dates to chase and maturities to plan for.",
        ),
        unsafe_allow_html=True,
    )
    reports_tab, maturity_tab = st.tabs(["Reporting dates", "Maturities"])
    with reports_tab:
        look_ahead = st.slider("Look ahead (days)", 7, 365, 30, key="cal_days")
        found = due_within(rows, look_ahead)
        st.metric(f"Reports due within {look_ahead} days", len(found))
        table = [
            {
                "Facility": row["facility_id"],
                "Borrower": row["borrower_name"],
                "Next report": row["next_reporting_date"],
                "Days": days,
                "Flag": "Overdue"
                if days < 0
                else "Due soon"
                if days <= 30
                else "Scheduled",
            }
            for days, row in found
        ]
        if table:
            st.dataframe(table, hide_index=True)
            weeks = {}
            for days, _ in found:
                label = "Overdue" if days < 0 else f"Week {days // 7 + 1}"
                weeks[label] = weeks.get(label, 0) + 1
            st.subheader("Workload by week")
            st.bar_chart(pd.Series(weeks, name="Reports"), color="#B8892B")
        else:
            st.write("Nothing is due in that window.")
        bad = [
            r["facility_id"]
            for r in rows
            if days_until(r["next_reporting_date"]) is None
        ]
        if bad:
            st.warning(
                "These facilities have a reporting date that is missing or not "
                f"a date: {', '.join(bad)}."
            )
    with maturity_tab:
        table = []
        for row in sorted(rows, key=lambda r: r["maturity_date"]):
            days = days_until(row["maturity_date"])
            years = round(days / 365.25, 1) if days is not None else None
            table.append(
                {
                    "Facility": row["facility_id"],
                    "Borrower": row["borrower_name"],
                    "Maturity": row["maturity_date"],
                    "Years left": years,
                }
            )
        st.dataframe(table, hide_index=True)


def page_requests():
    """File a reporting-date change, then follow it."""
    st.markdown(
        page_head(
            "Requests",
            "Ask for a change",
            "Propose a new reporting date. Nothing changes until a staff member approves it.",
        ),
        unsafe_allow_html=True,
    )
    new_tab, track_tab, all_tab = st.tabs(
        ["New request", "Track a request", "All requests"]
    )
    with new_tab, st.form("new_request"):
        facility = st.selectbox("Facility", facility_ids(DB_FILE))
        new_date = st.date_input("New reporting date", value=today(), min_value=today())
        if st.form_submit_button("File request"):
            number = add_change_request(DB_FILE, facility, new_date.isoformat())
            st.success(
                f"Request {number} is filed for {facility}. "
                "Staff must approve it before anything changes."
            )
    with track_tab:
        number = st.number_input(
            "Request number", min_value=1, step=1, value=1, key="trk_num"
        )
        request = find_request(DB_FILE, int(number))
        if request is None:
            st.info(f"There is no request {int(number)} yet.")
        else:
            st.metric(f"Request {request['number']}", request["status"].capitalize())
            st.caption(f"{request['facility_id']} to {request['new_value']}")
    with all_tab:
        history = all_requests(DB_FILE)
        if history:
            counts = pd.DataFrame(history)["status"].value_counts()
            decided = int(counts.get("approved", 0) + counts.get("rejected", 0))
            a, b, c = st.columns(3)
            a.metric("Requests filed", len(history))
            b.metric("Waiting", int(counts.get("waiting", 0)))
            rate = f"{counts.get('approved', 0) / decided:.0%}" if decided else "n/a"
            c.metric("Approval rate", rate)
            st.bar_chart(counts, color="#7A1F2B")
            st.dataframe(history, hide_index=True)
        else:
            st.write("No requests have been filed.")


def page_risk(rows, tests):
    """Risk scores, a what-if stress test, and concentration."""
    st.markdown(
        page_head(
            "Risk and stress",
            "What could go wrong",
            "Scores every facility, then tests the book against a bad quarter.",
        ),
        unsafe_allow_html=True,
    )
    ranking_tab, stress_tab, concentration_tab = st.tabs(
        ["Risk ranking", "Stress test", "Concentration"]
    )
    with ranking_tab:
        scores = risk_scores(rows, tests)
        table = [
            {
                "Facility": s["facility_id"],
                "Borrower": s["borrower"],
                "Score": s["score"],
                "Level": s["level"],
                "Why": s["reasons"],
            }
            for s in scores
        ]
        st.dataframe(
            table,
            hide_index=True,
            column_config={
                "Score": st.column_config.ProgressColumn(
                    "Score", min_value=0, max_value=100, format="%d"
                ),
            },
        )
        chart = pd.DataFrame(table).set_index("Facility")[["Score"]]
        st.bar_chart(chart, color="#7A1F2B")
        st.caption(
            "Points: covenant breach 40, tight headroom 10 to 20, drawn 75% or more "
            "10 to 20, report overdue 20 or due within 14 days 10, not Active 15, "
            "matures within 2 years 10. High is 50 or more, Medium is 25 or more."
        )
    with stress_tab:
        left, right = st.columns(2)
        draw_pct = left.slider(
            "Borrowers draw this share of their undrawn commitment (%)",
            0,
            100,
            25,
            key="stress_draw",
        )
        worsen_pct = right.slider(
            "Every covenant metric gets worse by (%)", 0, 50, 10, key="stress_worsen"
        )
        facility_table, covenant_table, newly_broken = stress_test(
            rows, tests, draw_pct, worsen_pct
        )
        now_drawn = sum(r["Drawn now"] for r in facility_table)
        after_drawn = sum(r["Drawn after"] for r in facility_table)
        m1, m2, m3 = st.columns(3)
        m1.metric("Drawn after the shock", short_money(after_drawn))
        m2.metric("Extra drawn", short_money(after_drawn - now_drawn))
        m3.metric("New covenant breaches", newly_broken)
        if newly_broken:
            st.error(
                f"{newly_broken} covenant(s) that pass today would breach under this scenario."
            )
        else:
            st.success("No new covenant breaches under this scenario.")
        st.dataframe(
            facility_table,
            hide_index=True,
            column_config={
                "Drawn now": st.column_config.NumberColumn(format="$%.0f"),
                "Drawn after": st.column_config.NumberColumn(format="$%.0f"),
                "Utilization now": st.column_config.NumberColumn(format="percent"),
                "Utilization after": st.column_config.NumberColumn(format="percent"),
            },
        )
        st.dataframe(covenant_table, hide_index=True)
    with concentration_tab:
        index, label = concentration_index(rows)
        c1, c2 = st.columns(2)
        c1.metric("Borrower concentration index", f"{index:,.0f}")
        c2.metric("Reading", label.capitalize())
        left, right = st.columns(2)
        with left:
            st.subheader("Commitment by borrower")
            st.bar_chart(pd.Series(borrower_totals(rows)), color="#B8892B")
        with right:
            st.subheader("Undrawn room by facility")
            room = pd.Series(
                {
                    r["facility_id"]: r["commitment_amount"] - r["outstanding_balance"]
                    for r in rows
                }
            )
            st.bar_chart(room, color="#1F3A2F")
        st.caption(
            "The index adds up each borrower's share of the book squared. "
            "Under 1,500 is diversified, over 2,500 is highly concentrated."
        )


def page_chat():
    """The full-size conversation with Reade."""
    st.markdown(
        page_head(
            "Chat with Reade",
            "Ask the book",
            "Reade looks things up and files requests. Credit decisions are handed to a person.",
        ),
        unsafe_allow_html=True,
    )
    left, right = st.columns([3, 1])
    with left:
        chat_panel("page", height=480, per_row=4, rerun=True)
    with right:
        st.markdown("**Reade can**")
        st.markdown(
            "- look up a facility\n- check covenant status\n- list reporting deadlines\n- file a date change for staff"
        )
        st.markdown("**Reade hands to a person**")
        st.markdown(
            "- waivers and defaults\n- lending advice\n- anything with a Social Security number"
        )


def page_staff():
    """Approvals, status edits and the request history. Staff only."""
    st.markdown(
        page_head(
            "Staff desk",
            "The seal",
            "Approve or reject requests, and keep each facility's status current.",
        ),
        unsafe_allow_html=True,
    )
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice
    approvals_tab, status_tab, history_tab = st.tabs(
        ["Approvals", "Update status", "History"]
    )
    with approvals_tab:
        waiting = waiting_requests(DB_FILE)
        st.metric("Waiting for approval", len(waiting))
        if waiting == []:
            st.write("Nothing is waiting.")
        for request in waiting:
            number = request["number"]
            text_col, approve_col, reject_col = st.columns([3, 2, 2])
            text_col.text(
                f"Request {number}: {request['facility_id']} to {request['new_value']}"
            )
            if approve_col.button(f"Approve request {number}", key=f"approve{number}"):
                st.session_state.notice = approve_request(DB_FILE, number)
                st.rerun()
            if reject_col.button(f"Reject request {number}", key=f"reject{number}"):
                st.session_state.notice = reject_request(DB_FILE, number)
                st.rerun()
    with status_tab:
        left, right = st.columns([3, 2])
        with left:
            st.dataframe(all_facilities(DB_FILE), hide_index=True)
        with right:
            st.dataframe(status_report(DB_FILE), hide_index=True)
        with st.form("update_status"):
            facility = st.selectbox("Facility", facility_ids(DB_FILE))
            status = st.selectbox("New status", ["Active", "Watch", "Closed"])
            if st.form_submit_button("Save status"):
                update_facility_status(DB_FILE, facility, status)
                st.session_state.notice = f"{facility} is now {status}."
                st.rerun()
    with history_tab:
        history = all_requests(DB_FILE)
        if history:
            st.dataframe(history, hide_index=True)
        else:
            st.write("No requests have been filed.")


def page_about():
    """Business details, privacy, terms, cookies and accessibility."""
    st.markdown(
        page_head(
            "About and legal",
            "The fine print",
            "Who we are, what we keep, and how to reach us.",
        ),
        unsafe_allow_html=True,
    )
    show_legal()


_, chat_col = st.columns([5, 1])
if page != "Chat" and chat_col.button("💬 Ask Reade", key="open_chat"):
    big_chat()

rows = portfolio_rows(DB_FILE)
tests = covenant_rows(DB_FILE)

if page == "Overview":
    page_overview(rows, tests)
elif page == "Portfolio":
    page_portfolio(rows)
elif page == "Covenants":
    page_covenants(tests)
elif page == "Calendar":
    page_calendar(rows)
elif page == "Requests":
    page_requests()
elif page == "Risk and stress":
    page_risk(rows, tests)
elif page == "Chat":
    page_chat()
elif page == STAFF_PAGE:
    page_staff()
else:
    page_about()

st.markdown(dash_footer(CONTACT_EMAIL), unsafe_allow_html=True)