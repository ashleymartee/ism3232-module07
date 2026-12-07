# app.py
# Author: Ashley Marte

import hmac
import html
import re
import sqlite3
from datetime import date, datetime

import pandas as pd
import streamlit as st

from agent import SupportChatbot
from database import (
    add_change_request,
    all_facilities,
    all_requests,
    approve_request,
    covenant_rows as all_covenant_rows,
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
    activate_cursor,
    audit_html,
    chip_html,
    gauge_html,
    label_html,
    section_head,
    util_html,
    apply_dash_style,
    apply_home_style,
    centerpiece_html,
    dash_footer,
    data_html,
    finale_html,
    handoff_note,
    hero_copy_html,
    hero_link_html,
    home_footer,
    how_html,
    nav_html,
    page_head,
    problem_html,
    risk_row,
    sidebar_brand,
    staff_html,
    stat_band,
    tool_note,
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
    "Riskiest facilities": "Rank the facilities by risk and explain why.",
    "Covenant cushion": "Which covenants have the least headroom, and how far can earnings fall?",
    "Stress test": "What if earnings fall 20%?",
    "Concentration": "How concentrated is the book by borrower?",
}

PAGES = [
    "Overview",
    "Portfolio",
    "Facility",
    "Covenants",
    "Calendar",
    "Requests",
    "Risk and stress",
    "Chat",
]
STAFF_PAGE = "Staff"
ABOUT_PAGE = "About and legal"

NAV_GROUPS = [
    (
        "Intelligence",
        [
            "Overview",
            "Portfolio",
            "Facility",
            "Covenants",
            "Calendar",
            "Risk and stress",
        ],
    ),
    ("Operations", ["Requests", STAFF_PAGE]),
    ("Reade", ["Chat"]),
    ("Information", [ABOUT_PAGE]),
]

BLUE = "#1F4FFF"
ORANGE = "#F26B1D"
YELLOW = "#F5B700"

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
    page_icon=None,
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
    st.bar_chart(chart, color=[BLUE, YELLOW])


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
                "Result after": "Pass" if passes_after else "Breach",
            }
        )
    return facility_table, covenant_table, newly_broken


def nice_name(name):
    """Turn a raw field name such as facility_id into plain words."""
    words = str(name).replace("_", " ").strip()
    return words[:1].upper() + words[1:]


def show_table(data, **options):
    """Show a table with plain-word column headings instead of database names."""
    if isinstance(data, list) and data and isinstance(data[0], dict):
        if "column_config" not in options:
            data = [{nice_name(k): v for k, v in row.items()} for row in data]
    elif isinstance(data, pd.DataFrame) and "column_config" not in options:
        data = data.rename(columns=nice_name)
    st.dataframe(data, **options)


def value_state(test, value):
    """Classify a covenant value as compliant, approaching or breach."""
    if not covenant_ok(test, value):
        return "breach"
    limit = test["threshold_value"]
    gap = value - limit if is_minimum(test) else limit - value
    room = gap / abs(limit) if limit else 1.0
    return "approaching" if room < 0.15 else "compliant"


def stress_scenario(rows, tests, drop, draw):
    """Recalculate every covenant for an earnings decline and an extra draw.

    drop and draw are shares from 0 to 1. Earnings scale the ratios directly.
    The extra draw scales debt for this facility only, because the data model
    has no other debt, earnings or interest figures.
    """
    by_id = {r["facility_id"]: r for r in rows}
    found = []
    for test in tests:
        row = by_id.get(test["facility_id"])
        if row is None:
            continue
        debt = row["outstanding_balance"]
        extra = (row["commitment_amount"] - debt) * draw
        debt_ratio = (debt + extra) / debt if debt else 1.0
        earnings = 1 - drop
        if is_minimum(test):
            after = test["actual_value"] * earnings / debt_ratio
        else:
            after = test["actual_value"] * debt_ratio / earnings
        found.append(
            {
                "test": test,
                "before": test["actual_value"],
                "after": after,
                "state_before": value_state(test, test["actual_value"]),
                "state_after": value_state(test, after),
            }
        )
    return found


HEAT_COLORS = {
    "ok": ("#E6EDFF", "#B9C8FF", "#1236B8"),
    "warn": ("#FFF1C2", "#F5D56B", "#6B5300"),
    "hot": ("#FFD9C2", "#F2A46E", "#8A3A05"),
}


def heat_cells(row, tests):
    """Return (key, text, level, hover) for each risk column of one facility."""
    fid = row["facility_id"]
    mine = [t for t in tests if t["facility_id"] == fid]
    if mine:
        worst = min(mine, key=headroom_pct)
        pct = headroom_pct(worst)
        level = "hot" if pct < 0 else "warn" if pct < 0.15 else "ok"
        text = "Breach" if pct < 0 else f"{pct:.0%} room"
        tip = f"{worst['covenant_name']}: {worst['actual_value']} against {worst['threshold_value']}"
    else:
        level, text, tip = "warn", "No test", "No covenant test is recorded."
    used = (
        row["outstanding_balance"] / row["commitment_amount"]
        if row["commitment_amount"]
        else 0
    )
    use_level = "hot" if used >= 0.9 else "warn" if used >= 0.75 else "ok"
    use_tip = f"{money(row['outstanding_balance'])} drawn of {money(row['commitment_amount'])}"
    days = days_until(row["next_reporting_date"])
    if days is None:
        rep_level, rep_text, rep_tip = "warn", "No date", "No valid reporting date."
    elif days < 0:
        rep_level, rep_text = "hot", f"{-days}d late"
        rep_tip = f"Report was due {row['next_reporting_date']}"
    else:
        rep_level = "warn" if days <= 14 else "ok"
        rep_text, rep_tip = f"in {days}d", f"Next report {row['next_reporting_date']}"
    left = days_until(row["maturity_date"])
    if left is None:
        mat_level, mat_text, mat_tip = "warn", "No date", "No valid maturity date."
    else:
        mat_level = "hot" if left <= 365 else "warn" if left <= 730 else "ok"
        mat_text = f"{left / 365:.1f} yrs" if left >= 0 else "Matured"
        mat_tip = f"Matures {row['maturity_date']}"
    return [
        ("cov", text, level, tip),
        ("use", f"{used:.0%}", use_level, use_tip),
        ("rep", rep_text, rep_level, rep_tip),
        ("mat", mat_text, mat_level, mat_tip),
    ]


def open_facility(facility_id):
    """Go to the detail page for one facility."""
    st.session_state["facility_pick"] = facility_id
    st.session_state.page = "Facility"
    st.rerun()


def heatmap_view(rows, tests):
    """Draw the risk heatmap. Every cell opens the facility's detail page."""
    sizes = [1.3, 1, 1, 1, 1]
    head = st.columns(sizes)
    for column, title in zip(
        head, ["Facility", "Covenants", "Utilization", "Reporting", "Maturity"]
    ):
        column.markdown(f'<div class="hm-head">{title}</div>', unsafe_allow_html=True)
    css = ""
    for row in rows:
        fid = row["facility_id"]
        columns = st.columns(sizes)
        css += (
            f".st-key-hm_{fid}_id button {{ background: var(--surf) !important; "
            f"border: 1px solid var(--line) !important; justify-content: flex-start; }} "
            f".st-key-hm_{fid}_id button p {{ color: var(--ink) !important; }} "
        )
        if columns[0].button(
            fid, key=f"hm_{fid}_id", help=f"{row['borrower_name']}. Open {fid}."
        ):
            open_facility(fid)
        for column, (key, text, level, tip) in zip(columns[1:], heat_cells(row, tests)):
            bg, border, ink = HEAT_COLORS[level]
            css += (
                f".st-key-hm_{fid}_{key} button {{ background: {bg} !important; border: 1px solid {border} !important; }} "
                f".st-key-hm_{fid}_{key} button p {{ color: {ink} !important; }} "
            )
            if column.button(text, key=f"hm_{fid}_{key}", help=tip):
                open_facility(fid)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    legend = "".join(
        f'<span><i style="background:{HEAT_COLORS[k][1]}"></i>{label}</span>'
        for k, label in (("ok", "Healthy"), ("warn", "Watch"), ("hot", "Act now"))
    )
    st.markdown(f'<div class="hm-legend">{legend}</div>', unsafe_allow_html=True)
    st.caption(
        "Covenants: room left on the tightest covenant (watch under 15%, act now in breach). "
        "Utilization: watch from 75% drawn, act now from 90%. "
        "Reporting: watch within 14 days, act now when overdue. "
        "Maturity: watch within 2 years, act now within 1 year. "
        "Hover a cell for detail. Click any cell to open that facility."
    )


def page_facility(rows, tests):
    """One facility in full: position, covenants, risk, deadlines and requests."""
    ids = [r["facility_id"] for r in rows]
    if st.session_state.get("facility_pick") not in ids:
        st.session_state["facility_pick"] = ids[0]
    fid = st.selectbox("Facility", ids, key="facility_pick")
    row = next(r for r in rows if r["facility_id"] == fid)
    mine = [t for t in tests if t["facility_id"] == fid]
    history = covenant_history(fid)
    score = next(s for s in risk_scores(rows, tests) if s["facility_id"] == fid)
    used = (
        row["outstanding_balance"] / row["commitment_amount"]
        if row["commitment_amount"]
        else 0
    )
    undrawn = row["commitment_amount"] - row["outstanding_balance"]
    st.markdown(
        page_head(
            f"{fid} · {row['borrower_name']}",
            row["facility_type"],
            f"{row['industry']} borrower. Matures {row['maturity_date']}.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        stat_band(
            [
                ("Commitment", short_money(row["commitment_amount"])),
                ("Outstanding", short_money(row["outstanding_balance"])),
                ("Undrawn", short_money(undrawn)),
                ("Status", row["status"], row["status"] != "Active"),
                ("Risk score", f"{score['score']} / 100", score["level"] == "High"),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        section_head("Position", "How much is drawn and on what terms"),
        unsafe_allow_html=True,
    )
    left, right = st.columns([3, 2])
    with left:
        st.markdown(
            util_html(used, money(row["outstanding_balance"]), money(undrawn)),
            unsafe_allow_html=True,
        )
    with right:
        left_years = days_until(row["maturity_date"])
        years = (
            f" ({left_years / 365:.1f} years left)" if left_years is not None else ""
        )
        rate = row.get("interest_rate")
        st.markdown(
            f"**Borrower** {esc(row['borrower_name'])}  \n"
            f"**Industry** {esc(row['industry'])}  \n"
            f"**Headquarters** {esc(row.get('headquarters') or 'Not in the facility record')}  \n"
            f"**Maturity** {row['maturity_date']}{years}  \n"
            f"**Interest rate** {esc(rate) if rate else 'Not recorded'}"
        )
        if not rate:
            st.caption(
                "The data model has no interest rate field, so none is shown. "
                "Reade does not estimate one."
            )
    st.markdown(
        section_head("Covenants", "Latest test against its limit"),
        unsafe_allow_html=True,
    )
    if not mine:
        st.write("No covenant test is recorded for this facility.")
    for test in mine:
        st.markdown(
            gauge_html(
                test["covenant_name"],
                test["actual_value"],
                test["threshold_value"],
                is_minimum(test),
                f"Tested {test['test_date']}",
            ),
            unsafe_allow_html=True,
        )
    past = [t for t in history]
    if len(past) > len(mine):
        st.markdown("**Historical performance**")
        for name in sorted({t["covenant_name"] for t in past}):
            series = [t for t in past if t["covenant_name"] == name]
            show_table(
                [
                    {
                        "Tested": t["test_date"],
                        "Covenant": t["covenant_name"],
                        "Actual": t["actual_value"],
                        "Limit": t["threshold_value"],
                        "Headroom %": round(headroom_pct(t) * 100, 1),
                        "Result": t["result_status"],
                    }
                    for t in series
                ],
                hide_index=True,
            )
            chart = pd.DataFrame(
                {
                    "Actual": [t["actual_value"] for t in series],
                    "Limit": [t["threshold_value"] for t in series],
                },
                index=[t["test_date"] for t in series],
            )
            st.line_chart(chart, color=[BLUE, ORANGE])
    st.markdown(
        section_head(
            "Risk indicators", f"{score['level']} risk, {score['score']} of 100"
        ),
        unsafe_allow_html=True,
    )
    chips = ""
    for reason in score["reasons"].split("; "):
        low = reason.lower()
        tone = (
            "ok"
            if low == "no flags"
            else "hot"
            if "breach" in low or "overdue" in low
            else "warn"
        )
        chips += chip_html(reason, tone)
    st.markdown(chips, unsafe_allow_html=True)
    st.markdown(section_head("Reporting deadlines"), unsafe_allow_html=True)
    days = days_until(row["next_reporting_date"])
    if days is None:
        st.write("The reporting date is missing or not a valid date.")
    elif days < 0:
        st.markdown(
            chip_html(f"Overdue by {-days} days", "hot")
            + f" The report was due {row['next_reporting_date']}.",
            unsafe_allow_html=True,
        )
    else:
        tone = "warn" if days <= 14 else "ok"
        st.markdown(
            chip_html(f"Due in {days} days", tone)
            + f" Next report {row['next_reporting_date']}.",
            unsafe_allow_html=True,
        )
    st.markdown(
        section_head("Change requests", "Nothing changes until staff approve"),
        unsafe_allow_html=True,
    )
    requests = [r for r in all_requests(DB_FILE) if r["facility_id"] == fid]
    waiting = [r for r in requests if r["status"] == "waiting"]
    if waiting:
        st.warning(f"{len(waiting)} request(s) waiting for staff on {fid}.")
    if requests:
        show_table(requests, hide_index=True)
    else:
        st.write("No change requests have been filed for this facility.")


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


def is_dark():
    """Return True if the theme saved in the page address is dark."""
    return st.query_params.get("theme") == "dark"


def flip_theme():
    """Switch between light and dark. The choice lives in the page address."""
    st.query_params["theme"] = "light" if is_dark() else "dark"
    st.rerun()


def theme_button(key):
    """Draw the light and dark switch."""
    if st.button("Light" if is_dark() else "Dark", key=key):
        flip_theme()


def home_page():
    """Show the public homepage, with two ways into the sign-in window."""
    apply_home_style(is_dark())
    rows = portfolio_rows(DB_FILE)
    tests = covenant_rows(DB_FILE)
    waiting = len(waiting_requests(DB_FILE))
    covenants = [
        (t["facility_id"], headroom_pct(t), t["result_status"] == "Breach")
        for t in tests
    ]
    st.markdown(nav_html(is_dark()), unsafe_allow_html=True)
    left, right = st.columns([5, 6])
    with left:
        st.markdown(hero_copy_html(), unsafe_allow_html=True)
        if st.button("Enter Reade", key="enter_top"):
            sign_in_dialog()
        st.markdown(hero_link_html(), unsafe_allow_html=True)
    with right:
        st.markdown(centerpiece_html(rows, covenants, waiting), unsafe_allow_html=True)
    activate_cursor()
    st.markdown(problem_html(), unsafe_allow_html=True)
    st.markdown(how_html(), unsafe_allow_html=True)
    st.markdown(data_html(rows, covenants), unsafe_allow_html=True)
    st.markdown(staff_html(), unsafe_allow_html=True)
    st.markdown(finale_html(), unsafe_allow_html=True)
    if st.button("Create your profile", key="enter_bottom"):
        sign_in_dialog()
    st.markdown(home_footer(CONTACT_EMAIL), unsafe_allow_html=True)


DEMO_DATA = """
INSERT OR IGNORE INTO borrowers VALUES ('BR003','Cedar Ridge Energy Partners','Energy','Houston, TX'),('BR004','Summit Retail Holdings','Retail','Chicago, IL'),('BR005','Pacific Freight Systems','Transportation','Long Beach, CA'),('BR006','Bluewater Software Inc','Software','Austin, TX');
INSERT OR IGNORE INTO facilities VALUES
 ('FAC004','BR003','Senior Secured Term Loan',40000000.00,34000000.00,'2028-12-15','2026-12-12','Active'),
 ('FAC005','BR004','Revolving Credit Facility',18000000.00,16200000.00,'2027-06-30','2026-11-30','Active'),
 ('FAC006','BR005','Term Loan B',30000000.00,30000000.00,'2031-03-31','2027-01-31','Active'),
 ('FAC007','BR006','Revolving Credit Facility',12000000.00,3000000.00,'2029-09-30','2027-02-15','Active'),
 ('FAC008','BR003','Delayed Draw Term Loan',20000000.00,8000000.00,'2030-06-30','2027-03-31','Active'),
 ('FAC009','BR004','Senior Secured Term Loan',22000000.00,22000000.00,'2027-02-28','2026-12-20','Watch');
INSERT OR IGNORE INTO covenant_tests VALUES
 ('CT004','FAC004','Maximum Total Leverage',4.7,5.0,'Compliant','2026-09-30'),
 ('CT005','FAC005','Minimum Fixed Charge Coverage',1.05,1.10,'Breach','2026-09-30'),
 ('CT006','FAC006','Maximum Total Leverage',4.4,5.0,'Compliant','2026-09-30'),
 ('CT007','FAC007','Minimum Interest Coverage',4.1,2.5,'Compliant','2026-09-30'),
 ('CT008','FAC008','Maximum Senior Leverage',2.9,4.0,'Compliant','2026-09-30'),
 ('CT009','FAC009','Minimum Interest Coverage',2.6,2.5,'Compliant','2026-09-30');
"""


HISTORY_SQL = """
INSERT OR IGNORE INTO covenant_tests VALUES
 ('CT101','FAC001','Maximum Total Leverage',3.9,5.0,'Compliant','2026-03-31'),
 ('CT102','FAC001','Maximum Total Leverage',4.0,5.0,'Compliant','2026-06-30'),
 ('CT103','FAC002','Minimum Interest Coverage',2.9,2.5,'Compliant','2026-03-31'),
 ('CT104','FAC002','Minimum Interest Coverage',2.6,2.5,'Compliant','2026-06-30'),
 ('CT105','FAC003','Maximum Total Leverage',4.1,5.0,'Compliant','2026-03-31'),
 ('CT106','FAC003','Maximum Total Leverage',3.9,5.0,'Compliant','2026-06-30'),
 ('CT107','FAC004','Maximum Total Leverage',4.1,5.0,'Compliant','2026-03-31'),
 ('CT108','FAC004','Maximum Total Leverage',4.4,5.0,'Compliant','2026-06-30'),
 ('CT109','FAC005','Minimum Fixed Charge Coverage',1.4,1.1,'Compliant','2026-03-31'),
 ('CT110','FAC005','Minimum Fixed Charge Coverage',1.22,1.1,'Compliant','2026-06-30'),
 ('CT111','FAC006','Maximum Total Leverage',4.8,5.0,'Compliant','2026-03-31'),
 ('CT112','FAC006','Maximum Total Leverage',4.6,5.0,'Compliant','2026-06-30'),
 ('CT113','FAC007','Minimum Interest Coverage',3.8,2.5,'Compliant','2026-03-31'),
 ('CT114','FAC007','Minimum Interest Coverage',4.0,2.5,'Compliant','2026-06-30'),
 ('CT115','FAC008','Maximum Senior Leverage',3.1,4.0,'Compliant','2026-03-31'),
 ('CT116','FAC008','Maximum Senior Leverage',3.0,4.0,'Compliant','2026-06-30'),
 ('CT117','FAC009','Minimum Interest Coverage',3.2,2.5,'Compliant','2026-03-31'),
 ('CT118','FAC009','Minimum Interest Coverage',2.9,2.5,'Compliant','2026-06-30');
"""

AUDIT_SQL = """
CREATE TABLE IF NOT EXISTS request_audit (id INTEGER PRIMARY KEY AUTOINCREMENT, request_number INTEGER NOT NULL, event TEXT NOT NULL, actor TEXT NOT NULL, role TEXT NOT NULL, at TEXT NOT NULL, note TEXT NOT NULL DEFAULT '');
"""


def add_demo_data():
    """Add the sample facilities, past covenant tests and the audit table. Safe to repeat."""
    with sqlite3.connect(DB_FILE) as connection:
        connection.executescript(DEMO_DATA + HISTORY_SQL + AUDIT_SQL)


def covenant_rows(db_file):
    """Return only the newest test for each facility and covenant."""
    newest = {}
    for test in all_covenant_rows(db_file):
        key = (test["facility_id"], test["covenant_name"])
        if key not in newest or test["test_date"] > newest[key]["test_date"]:
            newest[key] = test
    return sorted(newest.values(), key=lambda t: (t["facility_id"], t["covenant_name"]))


def covenant_history(facility_id):
    """Return every recorded test for one facility, oldest first."""
    found = [t for t in all_covenant_rows(DB_FILE) if t["facility_id"] == facility_id]
    return sorted(found, key=lambda t: t["test_date"])


def log_audit(number, event, actor, role, note=""):
    """Record who did what to a change request, and when."""
    stamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    with sqlite3.connect(DB_FILE) as connection:
        connection.execute(
            "INSERT INTO request_audit (request_number, event, actor, role, at, note) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (number, event, actor, role, stamp, note),
        )


def audit_events():
    """Return every recorded audit event, oldest first, with the request's facility."""
    with sqlite3.connect(DB_FILE) as connection:
        connection.row_factory = sqlite3.Row
        found = connection.execute(
            "SELECT * FROM request_audit ORDER BY at, id"
        ).fetchall()
    facility = {r["number"]: r["facility_id"] for r in all_requests(DB_FILE)}
    return [
        {
            "request_number": e["request_number"],
            "event": e["event"],
            "actor": e["actor"],
            "role": e["role"],
            "at": e["at"],
            "note": e["note"],
            "facility": facility.get(e["request_number"], "unknown"),
        }
        for e in found
    ]


create_tables(DB_FILE)
add_demo_data()

if "user" not in st.session_state:
    home_page()
    st.stop()

# ---------- private dashboard ----------

apply_dash_style(is_dark())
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
    number = 0
    for group, members in NAV_GROUPS:
        shown_pages = [p for p in members if p in pages]
        if not shown_pages:
            continue
        st.markdown(
            f'<div class="rd-side-kicker">{group}</div>', unsafe_allow_html=True
        )
        for name in shown_pages:
            number += 1
            if st.button(
                f"{number:02d}   {name}",
                key=f"nav_{name}",
                type="primary" if st.session_state.page == name else "secondary",
            ):
                st.session_state.page = name
                st.rerun()
    st.markdown('<div class="rd-side-kicker">Appearance</div>', unsafe_allow_html=True)
    theme_button("theme_dash")
    if st.button("Sign out", key="sign_out"):
        st.session_state.clear()
        st.rerun()

choice = st.session_state.get("model_choice", COURSE_MODEL)

page = st.session_state.page

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        ASSISTANT_NAME, INSTRUCTIONS, ReadeTools(DB_FILE), KeywordModel()
    )
bot = st.session_state.bot
bot.model = make_model(choice)


HANDOFF_FALLBACK = (
    "waiver",
    "default",
    "bankruptcy",
    "restructuring",
    "legal",
    "fraud",
    "should we lend",
    "should we invest",
    "recommend",
    "social security",
    "ssn",
)


def md_table(headers, body):
    """Return a markdown table."""
    top = "| " + " | ".join(headers) + " |\n"
    top += "|" + "|".join(" --- " for _ in headers) + "|\n"
    return top + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in body)


def mentioned(question, rows):
    """Return the facilities named in a question, by ID or by borrower name."""
    low = question.lower()
    found = []
    for row in rows:
        first = row["borrower_name"].split()[0].lower()
        if row["facility_id"].lower() in low or first in low:
            found.append(row)
    return found


def ebitda_cushion(test):
    """Say how far earnings can fall before this covenant breaks, holding debt fixed."""
    actual, limit = test["actual_value"], test["threshold_value"]
    if not actual or not limit:
        return "n/a"
    if is_minimum(test):
        if actual >= limit:
            return f"{1 - limit / actual:.0%} earnings drop"
        return f"needs {limit / actual - 1:.0%} more earnings"
    if actual <= limit:
        return f"{1 - actual / limit:.0%} earnings drop"
    return f"needs {actual / limit - 1:.0%} more earnings"


def shocked_value(test, drop):
    """Return the covenant metric after earnings fall by drop (0.2 means 20%)."""
    if is_minimum(test):
        return test["actual_value"] * (1 - drop)
    return test["actual_value"] / (1 - drop)


def analytical_reply(question):
    """Answer an analytical question from the database, or return None."""
    low = question.lower()
    if any(w in low for w in HANDOFF_FALLBACK):
        return None
    rows = portfolio_rows(DB_FILE)
    tests = covenant_rows(DB_FILE)
    if not rows:
        return None
    scores = risk_scores(rows, tests)
    chosen = mentioned(question, rows)
    ids = {r["facility_id"] for r in chosen}
    pct_found = re.search(r"(\d+(?:\.\d+)?)\s*%", question)
    pct = float(pct_found.group(1)) / 100 if pct_found else None

    def has(*words):
        return any(w in low for w in words)

    if has("compare", " vs ", "versus") and len(chosen) >= 2:
        body = []
        for row in chosen:
            item = next(s for s in scores if s["facility_id"] == row["facility_id"])
            used = row["outstanding_balance"] / row["commitment_amount"]
            tight = [t for t in tests if t["facility_id"] == row["facility_id"]]
            cushion = min(headroom_pct(t) for t in tight) if tight else 0
            body.append(
                [
                    row["facility_id"],
                    row["borrower_name"],
                    short_money(row["commitment_amount"]),
                    f"{used:.0%}",
                    f"{cushion:.0%}",
                    f"{item['score']} ({item['level']})",
                ]
            )
        worst = max(
            chosen,
            key=lambda r: next(
                s["score"] for s in scores if s["facility_id"] == r["facility_id"]
            ),
        )
        return (
            f"**Bottom line:** {worst['facility_id']} carries the higher risk of the two.\n\n"
            + md_table(
                [
                    "Facility",
                    "Borrower",
                    "Committed",
                    "Drawn",
                    "Tightest covenant room",
                    "Risk",
                ],
                body,
            )
        )

    if has("what if", "stress", "scenario", "suppose") or (
        has(" if ") and has("draw", "earnings", "ebitda", "fall", "drop", "decline")
    ):
        targets = chosen or rows
        if has("earnings", "ebitda", "fall", "drop", "decline", "revenue") and not has(
            "draw"
        ):
            drop = pct if pct is not None else 0.2
            body = []
            broken = 0
            for t in tests:
                if t["facility_id"] not in {r["facility_id"] for r in targets}:
                    continue
                after = shocked_value(t, drop)
                ok = covenant_ok(t, after)
                broken += 0 if ok else 1
                body.append(
                    [
                        t["facility_id"],
                        t["covenant_name"],
                        f"{t['actual_value']:.2f}",
                        f"{after:.2f}",
                        f"{t['threshold_value']:.2f}",
                        "Pass" if ok else "**Breach**",
                    ]
                )
            return (
                f"**Bottom line:** if earnings fall {drop:.0%} with debt held flat, "
                f"{broken} of {len(body)} covenant tests end up in breach.\n\n"
                + md_table(
                    ["Facility", "Covenant", "Now", "After", "Limit", "Result"], body
                )
                + "\n\n*Assumes debt and interest costs stay the same. A simple model, not a forecast.*"
            )
        draw = pct if pct is not None else 0.5
        body = []
        added = 0.0
        for r in targets:
            undrawn = r["commitment_amount"] - r["outstanding_balance"]
            extra = undrawn * draw
            added += extra
            after = r["outstanding_balance"] + extra
            body.append(
                [
                    r["facility_id"],
                    f"{r['outstanding_balance'] / r['commitment_amount']:.0%}",
                    f"{after / r['commitment_amount']:.0%}",
                    short_money(extra),
                    short_money(r["commitment_amount"] - after),
                ]
            )
        return (
            f"**Bottom line:** drawing {draw:.0%} of the undrawn commitments adds "
            f"{short_money(added)} of exposure across {len(body)} facilit"
            f"{'y' if len(body) == 1 else 'ies'}.\n\n"
            + md_table(
                [
                    "Facility",
                    "Drawn now",
                    "Drawn after",
                    "New borrowing",
                    "Undrawn left",
                ],
                body,
            )
        )

    if has(
        "headroom",
        "cushion",
        "tightest",
        "closest to breach",
        "close to breach",
        "how much room",
    ):
        shown = [t for t in tests if not ids or t["facility_id"] in ids]
        shown = sorted(shown, key=headroom_pct)
        body = [
            [
                t["facility_id"],
                t["covenant_name"],
                f"{t['actual_value']:.2f} vs {t['threshold_value']:.2f}",
                f"{headroom_pct(t):+.0%}",
                ebitda_cushion(t),
            ]
            for t in shown
        ]
        first = shown[0]
        return (
            f"**Bottom line:** {first['facility_id']} ({first['covenant_name']}) is the "
            f"closest to its limit at {headroom_pct(first):+.0%}.\n\n"
            + md_table(
                [
                    "Facility",
                    "Covenant",
                    "Actual vs limit",
                    "Headroom",
                    "Earnings cushion",
                ],
                body,
            )
            + "\n\n*Earnings cushion holds debt fixed. Negative headroom means already in breach.*"
        )

    if has(
        "riskiest",
        "highest risk",
        "most at risk",
        "worst",
        "rank",
        "risk score",
        "top risk",
        "biggest risk",
    ):
        body = [
            [
                i + 1,
                s["facility_id"],
                s["borrower"],
                f"{s['score']}",
                s["level"],
                s["reasons"],
            ]
            for i, s in enumerate(scores[:5])
        ]
        top = scores[0]
        return (
            f"**Bottom line:** {top['facility_id']} ({top['borrower']}) ranks first at "
            f"{top['score']} of 100.\n\n"
            + md_table(["#", "Facility", "Borrower", "Score", "Level", "Why"], body)
        )

    if has(
        "concentrat", "exposure", "diversif", "largest borrower", "biggest borrower"
    ):
        totals_by = borrower_totals(rows)
        commitments = sum(totals_by.values())
        index, label = concentration_index(rows)
        drawn_by = {}
        for r in rows:
            drawn_by[r["borrower_name"]] = (
                drawn_by.get(r["borrower_name"], 0) + r["outstanding_balance"]
            )
        body = [
            [
                name,
                short_money(v),
                f"{v / commitments:.0%}",
                short_money(drawn_by[name]),
            ]
            for name, v in sorted(totals_by.items(), key=lambda p: p[1], reverse=True)
        ]
        top = max(totals_by.items(), key=lambda p: p[1])
        return (
            f"**Bottom line:** the book is {label} (index {index:,.0f}). {top[0]} is "
            f"{top[1] / commitments:.0%} of commitments.\n\n"
            + md_table(["Borrower", "Committed", "Share", "Drawn"], body)
        )

    if has("undrawn", "utiliz", "utilis", "liquidity", "capacity", "availability"):
        body = [
            [
                r["facility_id"],
                short_money(r["commitment_amount"]),
                f"{r['outstanding_balance'] / r['commitment_amount']:.0%}",
                short_money(r["commitment_amount"] - r["outstanding_balance"]),
            ]
            for r in sorted(
                rows,
                key=lambda r: r["outstanding_balance"] / r["commitment_amount"],
                reverse=True,
            )
        ]
        full = [
            r["facility_id"]
            for r in rows
            if r["outstanding_balance"] >= r["commitment_amount"]
        ]
        return (
            f"**Bottom line:** {short_money(sum(r['commitment_amount'] - r['outstanding_balance'] for r in rows))} "
            f"is still undrawn across the book. "
            + (
                f"{', '.join(full)} {'is' if len(full) == 1 else 'are'} fully drawn."
                if full
                else ""
            )
            + "\n\n"
            + md_table(["Facility", "Committed", "Drawn", "Undrawn"], body)
        )

    if has("matur", "refinanc", "wall"):
        body = []
        for r in sorted(rows, key=lambda r: r["maturity_date"]):
            left = days_until(r["maturity_date"])
            body.append(
                [
                    r["facility_id"],
                    r["maturity_date"],
                    f"{left / 365:.1f} yrs" if left is not None else "n/a",
                    short_money(r["outstanding_balance"]),
                ]
            )
        soon = [r for r in rows if (days_until(r["maturity_date"]) or 9999) <= 730]
        return (
            f"**Bottom line:** {len(soon)} facilit{'y' if len(soon) == 1 else 'ies'} "
            f"({short_money(sum(r['outstanding_balance'] for r in soon))} drawn) mature within two years.\n\n"
            + md_table(["Facility", "Matures", "Time left", "Drawn"], body)
        )

    if has("summar", "brief", "overview", "health", "portfolio", "the book"):
        lines = insights(rows, tests, scores)
        return "**Portfolio read-out**\n\n" + "\n".join("- " + line for line in lines)
    return None


def try_analysis(message):
    """Answer with the analysis layer when it fits. Returns True if it answered."""
    reply = analytical_reply(message)
    if reply is None:
        return False
    bot.history.append({"role": "user", "content": message})
    meta = analysis_meta(reply, portfolio_rows(DB_FILE), covenant_rows(DB_FILE))
    bot.history.append(
        {"role": "assistant", "content": reply, "analysis": True, "meta": meta}
    )
    return True


def analysis_meta(text, rows, tests):
    """Describe how an analytical reply was worked out, for the How I got this panel."""
    records = [
        f"Facility and borrower records: {len(rows)} rows",
        f"Covenant test records: {len(tests)} latest tests (newest per facility and covenant)",
    ]
    meta = {
        "label": "Calculated",
        "kind": "Derived calculation from verified database records",
        "records": records,
        "metrics": [
            "Commitment, outstanding balance, covenant actual and threshold values"
        ],
        "formula": ["Computed in code from the records above."],
        "assumptions": ["Values are read as recorded. No outside data is used."],
    }
    if "Earnings cushion" in text:
        meta["metrics"] = ["Covenant actual value and threshold"]
        meta["formula"] = [
            "Maximum covenant: earnings can fall by 1 - actual / limit.",
            "Minimum covenant: earnings can fall by 1 - limit / actual.",
            "Headroom = (limit - actual) / limit for maximums, (actual - limit) / limit for minimums.",
        ]
        meta["assumptions"] = [
            "Debt and interest costs stay the same. A sensitivity, not a forecast."
        ]
    elif "| After |" in text:
        meta["formula"] = [
            "Maximum covenant: ratio / (1 - earnings decline).",
            "Minimum covenant: ratio x (1 - earnings decline).",
        ]
        meta["assumptions"] = [
            "Debt and interest costs stay the same.",
            "The data model has no earnings, debt or interest figures, so recorded ratios are scaled.",
        ]
    elif "Drawn after" in text:
        meta["formula"] = [
            "Drawn after = outstanding + undrawn commitment x draw share."
        ]
        meta["assumptions"] = [
            "Every selected facility draws the same share of its undrawn commitment."
        ]
    elif "| Score |" in text:
        meta["metrics"] = [
            "Covenant headroom, utilization, reporting date, maturity, facility status"
        ]
        meta["formula"] = [
            (
                "Score = covenant breach 40, headroom under 15% 20, under 30% 10, "
                "drawn 90% or more 20, 75% or more 10, report overdue 20, "
                "due within 14 days 10, not Active 15, matures within 2 years 10. "
                "Capped at 100."
            )
        ]
        meta["assumptions"] = [
            "These weights are this app's own rules, not a credit rating."
        ]
    elif "| Share |" in text:
        meta["metrics"] = ["Commitments added up for each borrower"]
        meta["formula"] = [
            "Index = sum of (borrower share of commitments x 100) squared."
        ]
        meta["assumptions"] = [
            "Under 1,500 reads diversified. Over 2,500 reads highly concentrated."
        ]
    elif "| Undrawn |" in text:
        meta["formula"] = [
            "Undrawn = commitment - outstanding. Utilization = outstanding / commitment."
        ]
    elif "| Time left |" in text:
        meta["formula"] = ["Years left = (maturity date - today) / 365."]
    elif "Tightest covenant room" in text:
        meta["formula"] = [
            "Compared on utilization, headroom of the tightest covenant and the risk score."
        ]
    elif "Portfolio read-out" in text:
        meta["formula"] = [
            "Totals, shares, headroom and risk score summarized from the records."
        ]
    return meta


def describe_args(arguments):
    """Write tool arguments in plain words."""
    if not arguments:
        return "the whole book"
    return ", ".join(f"{nice_name(k).lower()} {v}" for k, v in arguments.items())


def tool_meta(calls, handoff):
    """Describe where a normal Reade reply came from, using the real tool calls."""
    if handoff:
        return {
            "label": "Needs human review",
            "kind": "Passed to a person",
            "records": [
                "None. The message matched a handoff rule before the model answered."
            ],
            "metrics": ["None"],
            "formula": ["None"],
            "assumptions": ["A person must decide this."],
        }
    if not calls:
        return {
            "label": "Needs human review",
            "kind": "Unverified model text",
            "records": ["None. No database record was retrieved for this answer."],
            "metrics": ["None"],
            "formula": ["None"],
            "assumptions": [
                (
                    "This is the language model's own wording and is not a confirmed "
                    "fact. If it states a figure, check it against the app."
                )
            ],
        }
    records = []
    for call in calls:
        shown = str(call.get("content", ""))[:240]
        records.append(
            f"{nice_name(call.get('tool_name'))} for {describe_args(call.get('arguments', {}))} returned: {shown}"
        )
    acted = any(c.get("tool_name") == "request_reporting_date_update" for c in calls)
    failed_words = (
        "not found",
        "no facility",
        "unknown",
        "error",
        "cannot",
        "unable",
        "invalid",
        "refus",
        "not allowed",
        "no record",
    )
    failed = [
        c
        for c in calls
        if not c.get("arguments")
        or not str(c.get("content", "")).strip()
        or any(word in str(c.get("content", "")).lower() for word in failed_words)
    ]
    if failed and len(failed) == len(calls):
        return {
            "label": "Needs human review",
            "kind": "The lookup did not return a record",
            "records": records,
            "metrics": ["None. No usable record came back."],
            "formula": ["None"],
            "assumptions": [
                "The tool found nothing usable, so the reply is the model's own wording. Check it before relying on it."
            ],
        }
    return {
        "label": "Needs human review" if acted else "From database",
        "kind": "A request was filed and waits for staff"
        if acted
        else "Verified database fact",
        "records": records,
        "metrics": ["The values in the tool result above"],
        "formula": [
            "None. The reply quotes the retrieved records and does not calculate."
        ],
        "assumptions": [
            "The reply wording comes from the language model. Check it against the records listed."
        ],
    }


def explain_view(meta):
    """Show the answer label and the expandable How I got this section."""
    st.markdown(label_html(meta["label"]), unsafe_allow_html=True)
    with st.expander("How I got this"):
        st.markdown(f"**Type:** {esc(meta['kind'])}")
        for title, key in (
            ("Records retrieved", "records"),
            ("Metrics used", "metrics"),
            ("Formula", "formula"),
            ("Assumptions", "assumptions"),
        ):
            st.markdown(f"**{title}**")
            st.markdown("\n".join("- " + esc(item) for item in meta.get(key, [])))


def analysis_lines(question, used):
    """Work out numbers behind a reply, from the database, so answers are analytical."""
    rows = portfolio_rows(DB_FILE)
    tests = covenant_rows(DB_FILE)
    scores = {s["facility_id"]: s for s in risk_scores(rows, tests)}
    wanted = set(re.findall(r"FAC\d+", question.upper()))
    chosen = [r for r in rows if r["facility_id"] in wanted]
    lines = []
    for row in chosen:
        fid = row["facility_id"]
        used_pct = (
            row["outstanding_balance"] / row["commitment_amount"]
            if row["commitment_amount"]
            else 0
        )
        undrawn = row["commitment_amount"] - row["outstanding_balance"]
        lines.append(
            f"{fid} is {used_pct:.0%} drawn: {short_money(row['outstanding_balance'])} "
            f"of {short_money(row['commitment_amount'])}, leaving {short_money(undrawn)} undrawn."
        )
        for test in tests:
            if test["facility_id"] != fid:
                continue
            gap = headroom(test)
            pct = headroom_pct(test)
            if gap < 0 or test["result_status"] == "Breach":
                lines.append(
                    f"{test['covenant_name']} is in breach: {test['actual_value']} against "
                    f"{test['threshold_value']}, short by {abs(gap):.2f} ({abs(pct):.0%} of the limit)."
                )
            else:
                lines.append(
                    f"{test['covenant_name']} passes with {gap:.2f} of room ({pct:.0%} of the limit)"
                    + (", which is thin." if pct < 0.15 else ".")
                )
        days = days_until(row["next_reporting_date"])
        if days is not None:
            when = f"due in {days} days" if days >= 0 else f"{-days} days overdue"
            lines.append(f"The next report is {when} ({row['next_reporting_date']}).")
        left = days_until(row["maturity_date"])
        if left is not None:
            lines.append(f"It matures in about {left / 365:.1f} years.")
        item = scores.get(fid)
        if item:
            lines.append(
                f"Risk score {item['score']} of 100 ({item['level']}): {item['reasons']}."
            )
    if not chosen and "list_reporting_deadlines" in used:
        soon = due_within(rows, 45)
        if "list_reporting_deadlines" in used and soon:
            lines.append(
                "Next reports: "
                + ", ".join(
                    f"{r['facility_id']} "
                    + (f"in {d} days" if d >= 0 else f"{-d} days overdue")
                    for d, r in soon[:5]
                )
                + "."
            )
        commitments, outstanding, breaches = totals(rows, tests)
        if commitments:
            lines.append(
                f"Across the book, {outstanding / commitments:.0%} of "
                f"{short_money(commitments)} is drawn and {breaches} covenant(s) are in breach."
            )
        ranked = sorted(scores.values(), key=lambda s: s["score"], reverse=True)
        if ranked:
            lines.append(
                f"Highest risk is {ranked[0]['facility_id']} at {ranked[0]['score']} of 100."
            )
    if "request_reporting_date_update" in used:
        lines.append(
            f"{len(waiting_requests(DB_FILE))} request(s) are now waiting for staff. "
            "The date does not change until staff approve."
        )
    return lines


def analysis_html(lines):
    """Return the analysis block shown under a reply."""
    items = "".join(
        f"<li>{html.escape(line).replace('$', '&#36;')}</li>" for line in lines
    )
    return f'<div class="rd-analysis"><div class="rd-an-h">Analysis</div><ul>{items}</ul></div>'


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
            before = {r["number"] for r in all_requests(DB_FILE)}
            with st.spinner(f"{ASSISTANT_NAME} is thinking..."):
                if not try_analysis(message):
                    bot.respond(message)
            for request in all_requests(DB_FILE):
                if request["number"] not in before:
                    log_audit(
                        request["number"],
                        "submitted",
                        user["name"],
                        user["role"],
                        "Filed through the Reade chat",
                    )
            if rerun:
                st.rerun()
    with history_box:
        if not bot.history:
            st.caption(
                f"Hi, I'm {ASSISTANT_NAME}. Pick a quick question or type below."
            )
        question = ""
        calls = []
        for entry in bot.history:
            if entry["role"] == "user":
                question, calls = entry["content"], []
            if entry["role"] == "tool":
                calls.append(entry)
                st.markdown(tool_note(entry["tool_name"]), unsafe_allow_html=True)
                continue
            if entry.get("analysis"):
                st.markdown(tool_note("portfolio_analysis"), unsafe_allow_html=True)
            with st.chat_message(entry["role"]):
                show(entry["content"])
                if entry["role"] == "assistant":
                    handoff = "human agent" in entry["content"].lower()
                    if handoff:
                        st.markdown(handoff_note(), unsafe_allow_html=True)
                    meta = entry.get("meta") or tool_meta(calls, handoff)
                    explain_view(meta)
                    if calls and not handoff and not entry.get("analysis"):
                        found = analysis_lines(
                            question, [c["tool_name"] for c in calls]
                        )
                        if found:
                            st.markdown(analysis_html(found), unsafe_allow_html=True)


@st.dialog("Reade", width="large")
def big_chat():
    """Show the same conversation in a large window."""
    chat_panel("big", height=460, per_row=4, rerun=False)


def priority_lines(tests, soon, waiting):
    """Return one line of text for each thing that needs attention today."""
    lines = []
    for test in tests:
        if test["result_status"] == "Breach":
            lines.append(
                f"**Breach** · {test['facility_id']} · {test['covenant_name']} "
                f"(actual {test['actual_value']}, threshold {test['threshold_value']})"
            )
    for days, row in soon:
        when = f"due in {days} days" if days >= 0 else f"{-days} days overdue"
        lines.append(
            f"**Report** · {row['facility_id']} · {when} ({row['next_reporting_date']})"
        )
    if waiting:
        lines.append(f"**Approval** · {len(waiting)} change request(s) waiting")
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
                ("Covenant breaches", breaches, breaches > 0),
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
                st.markdown(
                    risk_row(item["facility_id"], item["level"], item["score"]),
                    unsafe_allow_html=True,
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
        show_table(rows, hide_index=True, column_config=FACILITY_COLUMNS)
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
        show_table(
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
            st.bar_chart(by_industry, color=ORANGE)
        st.subheader("Maturity wall: balance coming due, by year")
        wall = (
            frame.assign(year=frame["maturity_date"].astype(str).str[:4])
            .groupby("year")["outstanding_balance"]
            .sum()
        )
        st.bar_chart(wall, color=BLUE)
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
    gauge_tab, tests_tab, room_tab = st.tabs(["Gauges", "Tests", "Headroom"])
    with gauge_tab:
        ordered = sorted(tests, key=headroom_pct)
        left, right = st.columns(2)
        for index, test in enumerate(ordered):
            with left if index % 2 == 0 else right:
                st.markdown(
                    gauge_html(
                        f"{test['facility_id']} · {test['covenant_name']}",
                        test["actual_value"],
                        test["threshold_value"],
                        is_minimum(test),
                        f"Tested {test['test_date']}",
                    ),
                    unsafe_allow_html=True,
                )
        st.caption(
            "Tightest first. Blue is healthy, yellow is under 15% room, orange is in breach. "
            "The black line is the covenant limit. Limit used is how much of the allowed range is consumed."
        )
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
                "Result": t["result_status"],
                "Tested": t["test_date"],
            }
            for t in tests
            if show_only == "All" or t["result_status"] == show_only
        ]
        if table:
            show_table(table, hide_index=True)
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
        show_table(table, hide_index=True)
        if table:
            chart = pd.DataFrame(table).set_index("Facility")[["Headroom %"]]
            st.bar_chart(chart, color=ORANGE)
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
            show_table(table, hide_index=True)
            weeks = {}
            for days, _ in found:
                label = "Overdue" if days < 0 else f"Week {days // 7 + 1}"
                weeks[label] = weeks.get(label, 0) + 1
            st.subheader("Workload by week")
            st.bar_chart(pd.Series(weeks, name="Reports"), color=BLUE)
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
        show_table(table, hide_index=True)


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
            log_audit(
                number,
                "submitted",
                user["name"],
                user["role"],
                "Filed on the Requests page",
            )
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
            st.bar_chart(counts, color=ORANGE)
            show_table(history, hide_index=True)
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
    heatmap_tab, ranking_tab, stress_tab, concentration_tab = st.tabs(
        ["Heatmap", "Risk ranking", "Stress test", "Concentration"]
    )
    with heatmap_tab:
        heatmap_view(rows, tests)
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
        show_table(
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
        drop_pct = left.slider("Earnings decline (%)", 0, 60, 15, key="st_drop")
        draw_pct = right.slider(
            "Additional facility draw (% of undrawn commitment)",
            0,
            100,
            25,
            key="st_draw",
        )
        results = stress_scenario(rows, tests, drop_pct / 100, draw_pct / 100)
        names = ("compliant", "approaching", "breach")
        before = {n: len([r for r in results if r["state_before"] == n]) for n in names}
        after = {n: len([r for r in results if r["state_after"] == n]) for n in names}
        m1, m2, m3 = st.columns(3)
        m1.metric(
            "Compliant", after["compliant"], after["compliant"] - before["compliant"]
        )
        m2.metric(
            "Approaching limit",
            after["approaching"],
            after["approaching"] - before["approaching"],
            delta_color="off",
        )
        m3.metric(
            "In breach",
            after["breach"],
            after["breach"] - before["breach"],
            delta_color="inverse",
        )
        changed = [r for r in results if r["state_after"] != r["state_before"]]
        if changed:
            chips = "".join(
                chip_html(
                    f"{r['test']['facility_id']} {r['state_before']} to {r['state_after']}",
                    "hot" if r["state_after"] == "breach" else "warn",
                )
                for r in changed
            )
            st.markdown("**Facilities affected**", unsafe_allow_html=True)
            st.markdown(chips, unsafe_allow_html=True)
        else:
            st.success("No facility changes status under this scenario.")
        affected = (
            changed[:6]
            or sorted(
                results,
                key=lambda r: headroom_pct({**r["test"], "actual_value": r["after"]}),
            )[:4]
        )
        cols = st.columns(2)
        for index, r in enumerate(affected):
            with cols[index % 2]:
                t = r["test"]
                st.markdown(
                    gauge_html(
                        f"{t['facility_id']} · {t['covenant_name']}",
                        r["after"],
                        t["threshold_value"],
                        is_minimum(t),
                        "Triangle marks today's value",
                        before=r["before"],
                    ),
                    unsafe_allow_html=True,
                )
        show_table(
            [
                {
                    "Facility": r["test"]["facility_id"],
                    "Covenant": r["test"]["covenant_name"],
                    "Before": round(r["before"], 2),
                    "After": round(r["after"], 2),
                    "Change": round(r["after"] - r["before"], 2),
                    "Limit": r["test"]["threshold_value"],
                    "Status": f"{r['state_before']} to {r['state_after']}",
                }
                for r in results
            ],
            hide_index=True,
        )
        undrawn_total = sum(
            (x["commitment_amount"] - x["outstanding_balance"]) * draw_pct / 100
            for x in rows
        )
        st.caption(
            f"The extra draw adds {short_money(undrawn_total)} of borrowing across the book."
        )
        with st.expander("How this is calculated, and what is missing"):
            st.markdown(
                "- Maximum covenants (leverage): new ratio = current ratio x (debt after the draw / current debt) / (1 - earnings decline).\n"
                "- Minimum covenants (coverage): new ratio = current ratio x (1 - earnings decline) / (debt ratio).\n"
                "- Debt after the draw = outstanding balance + undrawn commitment x draw %.\n"
                "- Compliant means 15% or more room, approaching means under 15%, breach means past the limit.\n"
                "- **Missing:** the data model has no borrower earnings, total debt or interest expense. "
                "The calculation treats this facility's balance as the borrower's debt and scales each recorded ratio. "
                "It is a sensitivity, not a forecast."
            )
    with concentration_tab:
        index, label = concentration_index(rows)
        c1, c2 = st.columns(2)
        c1.metric("Borrower concentration index", f"{index:,.0f}")
        c2.metric("Reading", label.capitalize())
        left, right = st.columns(2)
        with left:
            st.subheader("Commitment by borrower")
            st.bar_chart(pd.Series(borrower_totals(rows)), color=BLUE)
        with right:
            st.subheader("Undrawn room by facility")
            room = pd.Series(
                {
                    r["facility_id"]: r["commitment_amount"] - r["outstanding_balance"]
                    for r in rows
                }
            )
            st.bar_chart(room, color=BLUE)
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
        st.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY], key="model_choice")
        st.caption(
            "If Ollama is not running, the keyword rules answer instead. "
            "They can look things up but cannot file a change request."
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
    approvals_tab, status_tab, audit_tab, history_tab = st.tabs(
        ["Approvals", "Update status", "Audit trail", "History"]
    )
    with audit_tab:
        events = audit_events()
        recorded = {e["request_number"] for e in events}
        every = all_requests(DB_FILE)
        st.markdown(audit_html(events), unsafe_allow_html=True)
        table = []
        for request in every:
            mine = [e for e in events if e["request_number"] == request["number"]]
            filed = next((e for e in mine if e["event"] == "submitted"), None)
            decided = next(
                (e for e in mine if e["event"] in ("approved", "rejected")), None
            )
            table.append(
                {
                    "Request": request["number"],
                    "Facility": request["facility_id"],
                    "Change": f"Reporting date to {request['new_value']}",
                    "Submitted by": filed["actor"] if filed else "Not recorded",
                    "Submitted": filed["at"] if filed else "Not recorded",
                    "Status": request["status"],
                    "Decided by": decided["actor"]
                    if decided
                    else "Not decided"
                    if request["status"] == "waiting"
                    else "Not recorded",
                    "Decided": decided["at"] if decided else "n/a",
                    "Notes": (decided or {}).get("note", "") or "",
                }
            )
        if table:
            show_table(table, hide_index=True)
        missing = len([r for r in every if r["number"] not in recorded])
        st.caption(
            "Every row comes from the request table and the audit log. "
            f"{missing} request(s) were filed or decided before audit logging began, so their "
            "people and dates show as Not recorded. Nothing is filled in after the fact."
        )
    with approvals_tab:
        waiting = waiting_requests(DB_FILE)
        st.metric("Waiting for approval", len(waiting))
        if waiting == []:
            st.write("Nothing is waiting.")
        for request in waiting:
            number = request["number"]
            text_col, note_col, approve_col, reject_col = st.columns([3, 3, 2, 2])
            text_col.markdown(
                f"**Request {number}** · {request['facility_id']} to {request['new_value']}"
            )
            note = note_col.text_input(
                "Note (optional)",
                key=f"note{number}",
                label_visibility="collapsed",
                placeholder="Note for the record",
            )
            if approve_col.button(f"Approve request {number}", key=f"approve{number}"):
                st.session_state.notice = approve_request(DB_FILE, number)
                log_audit(number, "approved", user["name"], user["role"], note)
                st.rerun()
            if reject_col.button(f"Reject request {number}", key=f"reject{number}"):
                st.session_state.notice = reject_request(DB_FILE, number)
                log_audit(number, "rejected", user["name"], user["role"], note)
                st.rerun()
    with status_tab:
        left, right = st.columns([3, 2])
        with left:
            show_table(all_facilities(DB_FILE), hide_index=True)
        with right:
            show_table(status_report(DB_FILE), hide_index=True)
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
            show_table(history, hide_index=True)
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


_, chat_col = st.columns([3, 1])
if page != "Chat" and chat_col.button("Ask Reade", key="open_chat"):
    big_chat()

rows = portfolio_rows(DB_FILE)
tests = covenant_rows(DB_FILE)

if page == "Overview":
    page_overview(rows, tests)
elif page == "Portfolio":
    page_portfolio(rows)
elif page == "Facility":
    page_facility(rows, tests)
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