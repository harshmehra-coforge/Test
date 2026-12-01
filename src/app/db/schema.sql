PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
  customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  customer_type TEXT NOT NULL DEFAULT 'individual',
  email TEXT, phone TEXT, address TEXT,
  status TEXT NOT NULL DEFAULT 'active',
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS submissions (
  submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE RESTRICT,
  products TEXT NOT NULL, risk_details TEXT NOT NULL, coverage_needs TEXT NOT NULL,
  claims_history TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'in_progress',
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS quotes (
  quote_id INTEGER PRIMARY KEY AUTOINCREMENT,
  submission_id INTEGER NOT NULL REFERENCES submissions(submission_id) ON DELETE RESTRICT,
  product TEXT NOT NULL, premium REAL NOT NULL, status TEXT NOT NULL,
  selected INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS coverage_terms (
  term_id INTEGER PRIMARY KEY AUTOINCREMENT,
  quote_id INTEGER NOT NULL REFERENCES quotes(quote_id) ON DELETE RESTRICT,
  term_type TEXT NOT NULL, term_value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS policies (
  policy_id INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE RESTRICT,
  submission_id INTEGER NOT NULL REFERENCES submissions(submission_id) ON DELETE RESTRICT,
  quote_id INTEGER NOT NULL UNIQUE REFERENCES quotes(quote_id) ON DELETE RESTRICT,
  premium REAL NOT NULL, status TEXT NOT NULL,
  effective_from TEXT NOT NULL, effective_to TEXT,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS claims (
  claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
  policy_id INTEGER NOT NULL REFERENCES policies(policy_id) ON DELETE RESTRICT,
  customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE RESTRICT,
  claimant_name TEXT NOT NULL, incident_at TEXT NOT NULL, location TEXT NOT NULL,
  description TEXT NOT NULL, cause TEXT NOT NULL, involved_parties TEXT NOT NULL,
  loss_details TEXT NOT NULL, initial_estimate REAL, official_report_reference TEXT,
  witnesses TEXT NOT NULL, status TEXT NOT NULL, registered_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
