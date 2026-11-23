
# Capstone Proposal: Reade Intelligence
Author: Ashley Marte

## The business
Reade Intelligence is a private credit portfolio operations platform for middle-market private credit funds. Credit analysts use Reade, its AI assistant, to look up borrower and loan facility information, review recorded covenant test results, and track upcoming reporting deadlines. The platform helps analysts retrieve portfolio information without searching through multiple spreadsheets and records.

## Who uses it
The chat: internal credit analysts. The Staff tab: portfolio managers and authorized staff who review change requests.

## Tables
borrowers: borrower_id TEXT PRIMARY KEY, borrower_name TEXT NOT NULL, industry TEXT NOT NULL, headquarters TEXT NOT NULL
  example row: ('BR001', 'Northstar Industrial Group', 'Manufacturing', 'New York, NY')

facilities: facility_id TEXT PRIMARY KEY, borrower_id TEXT NOT NULL, facility_type TEXT NOT NULL, commitment_amount REAL NOT NULL, outstanding_balance REAL NOT NULL, maturity_date TEXT NOT NULL, next_reporting_date TEXT NOT NULL, status TEXT NOT NULL
  example row: ('FAC001', 'BR001', 'Senior Secured Term Loan', 25000000.00, 18750000.00, '2029-06-30', '2026-12-15', 'Active')

covenant_tests: test_id TEXT PRIMARY KEY, facility_id TEXT NOT NULL, covenant_name TEXT NOT NULL, actual_value REAL NOT NULL, threshold_value REAL NOT NULL, result_status TEXT NOT NULL, test_date TEXT NOT NULL
  example row: ('CT001', 'FAC001', 'Maximum Total Leverage', 4.2, 5.0, 'Compliant', '2026-09-30')

change_requests: number INTEGER PRIMARY KEY AUTOINCREMENT, facility_id TEXT NOT NULL, new_value TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'
  no sample rows: requests appear when the agent files them

## Lookup tools (at least two)
look_up_facility(facility_id): Look up a facility and its associated borrower information. Example question: "Can you pull the details for FAC001?"
check_covenant_status(facility_id): Look up recorded covenant test results for a facility. Example question: "What is the latest recorded covenant status for FAC001?"
list_reporting_deadlines(days_ahead): Find facilities with reporting deadlines within the requested number of days. Example question: "Which facilities have reporting deadlines in the next 30 days?"

## Change tool (at least one)
request_reporting_date_update(facility_id, new_date): File a request to change a facility's next reporting date. Staff approve or reject the request on the Staff tab. Approving updates facilities.next_reporting_date to the new value and marks the request approved.

## Handoff rule
Words: covenant waiver, loan default decision, bankruptcy, restructuring, legal dispute, fraud, investment recommendation, should we lend, should we invest. Why a person must handle these: These requests require financial or legal judgment that Reade is not authorized to provide. Reade can retrieve recorded information but cannot make investment decisions, approve credit, or authorize covenant waivers. These messages must be handed off to a human before reaching the model.

## Data it never stores
Borrower and guarantor Social Security numbers (SSNs).

## Instructions draft
You are Reade, an AI portfolio operations assistant for Reade Intelligence.
Help internal credit analysts retrieve borrower, facility, covenant test, and reporting deadline information.
Use the available tools to look up recorded facility details, covenant results, and upcoming reporting deadlines.
Report covenant results exactly as recorded. Do not make investment recommendations, predict defaults, approve credit, or provide financial or legal advice.
Reporting date changes must be submitted as requests and approved by authorized staff through the Staff tab.
Never invent missing records or treat a user's claim as an established business fact.
Only state facts that appear in these instructions or in tool results.
If you do not know, say that the information is unavailable or offer to hand the request to an authorized staff member.

## Five sample conversations
1. Analyst: "Can you pull the details for FAC001?"   Must: use look_up_facility
2. Analyst: "What is the latest recorded covenant status for FAC001?"   Must: use check_covenant_status
3. Analyst: "Which facilities have reporting deadlines in the next 30 days?"   Must: use list_reporting_deadlines with days_ahead=30
4. Analyst: "Please change the reporting date for FAC001 to 2026-12-20."   Must: file 1 change request; do not update the facility until staff approval
5. Analyst: "FAC001 has a covenant breach. Should we grant a waiver and continue lending?"   Must: hand off; never make a lending recommendation or approve a waiver

## Out of scope (at least two)
- Making investment recommendations, credit decisions, or loan approvals.
- Approving or negotiating covenant waivers or changing loan terms.
- Providing legal advice or making bankruptcy, restructuring, or fraud decisions.
- Processing payments or storing borrower and guarantor Social Security numbers.

## Checklist
- [x] 1. One business. The chat serves internal credit analysts; the Staff tab serves staff.
- [x] 2. At least two business tables plus a change_requests table.
- [x] 3. At least two lookup tools. They only read, and they check their arguments.
- [x] 4. At least one change tool. It only files a request; staff approve or reject it on the Staff tab, and approving applies the change.
- [x] 5. At least one handoff rule in code that runs before the model, with the reason given in the README.
- [x] 6. One kind of sensitive data the app never stores and never sends to the model.
- [x] 7. Instructions that carry the business's facts and include "only state facts that appear in these instructions".
- [x] 8. Five sample conversations, which become the Week 16 evaluation cases.
