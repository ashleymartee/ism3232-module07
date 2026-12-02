CREATE TABLE IF NOT EXISTS borrowers (
    borrower_id TEXT PRIMARY KEY,
    borrower_name TEXT NOT NULL,
    industry TEXT NOT NULL,
    headquarters TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS facilities (
    facility_id TEXT PRIMARY KEY,
    borrower_id TEXT NOT NULL,
    facility_type TEXT NOT NULL,
    commitment_amount REAL NOT NULL,
    outstanding_balance REAL NOT NULL,
    maturity_date TEXT NOT NULL,
    next_reporting_date TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS covenant_tests (
    test_id TEXT PRIMARY KEY,
    facility_id TEXT NOT NULL,
    covenant_name TEXT NOT NULL,
    actual_value REAL NOT NULL,
    threshold_value REAL NOT NULL,
    result_status TEXT NOT NULL,
    test_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    facility_id TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO borrowers VALUES
    ('BR001', 'Northstar Industrial Group', 'Manufacturing', 'New York, NY'),
    ('BR002', 'Harbor Health Partners', 'Healthcare Services', 'Boston, MA');

INSERT OR IGNORE INTO facilities VALUES
    ('FAC001', 'BR001', 'Senior Secured Term Loan', 25000000.00, 18750000.00, '2029-06-30', '2026-12-15', 'Active'),
    ('FAC002', 'BR002', 'Revolving Credit Facility', 10000000.00, 4000000.00, '2028-03-31', '2026-12-28', 'Active'),
    ('FAC003', 'BR002', 'Delayed Draw Term Loan', 15000000.00, 15000000.00, '2030-09-30', '2027-03-15', 'Active');

INSERT OR IGNORE INTO covenant_tests VALUES
    ('CT001', 'FAC001', 'Maximum Total Leverage', 4.2, 5.0, 'Compliant', '2026-09-30'),
    ('CT002', 'FAC002', 'Minimum Interest Coverage', 2.1, 2.5, 'Breach', '2026-09-30'),
    ('CT003', 'FAC003', 'Maximum Total Leverage', 3.8, 5.0, 'Compliant', '2026-09-30');