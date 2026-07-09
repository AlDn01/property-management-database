"""
schema.py
---------
Author: Yusuf
Reviewed & finalized by: Asem

Defines and creates all tables for the Property Management Database.
Implements:
  - PRAGMA foreign_keys = ON (enforced FK relationships)
  - NOT NULL constraints on all required fields
  - UNIQUE constraints (email, unit_number+property_id, property name+address)
  - CHECK constraints fixing bugs found in Week 4 QA testing on Makulli:
      CHECK(area_sqm > 0)                    — fixes BUG-02: zero/negative area accepted
      CHECK(bedrooms/bathrooms BETWEEN 0-20)  — fixes BUG-03: unrealistic values (100,000,000) accepted
      UNIQUE(property_id, unit_number)        — fixes BUG-04: duplicate unit number crashed server
      UNIQUE(email) on residents              — fixes BUG-05: duplicate emails accepted
      UNIQUE(phone) on residents               — fixes BUG-06: duplicate phone numbers accepted
      CHECK(length(name) BETWEEN 1-50)        — fixes BUG-07: 500+ char names breaking UI
      CHECK(rent_amount > 0)                  — fixes BUG-09: negative rent accepted
      CHECK(end_date > start_date)            — fixes BUG-10: inverted lease dates accepted
      CHECK(completed_date >= reported_date)  — fixes part of BUG-12: bad maintenance dates

  Bugs intentionally NOT fixed at the schema level (see README for full explanation):
      BUG-08 (special characters in names) — a CHECK here would reject legitimate
          names like "O'Brien" or "Al-Rashid". Requires app-level validation instead.
      BUG-11 (duplicate active leases) — intentionally left undetected by constraints
          because Q6 is a detection query, not a prevention mechanism. This mirrors
          real-world QA/audit tooling where some bad data is caught after the fact.
      BUG-15, BUG-16 (file uploads), BUG-17, BUG-18 (UI/browser bugs) — not
          applicable to a database schema; these are application/UI layer concerns.

Notes on Yusuf's schema (reviewed by Asem):
  - All tables, constraints, and FK relationships are correctly implemented.
  - One correction: maintenance_requests uses 'staff_id' as the FK column name.
    queries.py uses this name consistently — do not rename it.
  - Property type CHECK includes 'Apartment','Villa','Townhouse','Commercial'.
    Seed data only uses 'Apartment' and 'Villa' — both are valid values.
  - Status values use Title Case ('Active', 'Occupied', etc.) — queries must
    match this casing exactly in WHERE clauses.
"""

import sqlite3
from pathlib import Path

DB_FILE = Path("property_management.db")


def get_connection():
    """Return a database connection with foreign key enforcement enabled."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Drop all tables in reverse dependency order before re-creating
    cursor.executescript("""
    DROP TABLE IF EXISTS maintenance_requests;
    DROP TABLE IF EXISTS leases;
    DROP TABLE IF EXISTS residents;
    DROP TABLE IF EXISTS units;
    DROP TABLE IF EXISTS staff;
    DROP TABLE IF EXISTS properties;

    CREATE TABLE properties (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        name       TEXT    NOT NULL,
        address    TEXT    NOT NULL,
        city       TEXT    NOT NULL,
        country    TEXT    NOT NULL,
        type       TEXT    NOT NULL
                       CHECK (type IN ('Apartment', 'Villa', 'Townhouse', 'Commercial')),
        created_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE (name, address)
    );

    CREATE TABLE units (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        property_id INTEGER NOT NULL,
        unit_number TEXT    NOT NULL,
        type        TEXT    NOT NULL
                        CHECK (type IN ('Studio', '1BR', '2BR', '3BR', 'Office', 'Villa')),
        area_sqm    REAL    NOT NULL CHECK (area_sqm > 0),
        bedrooms    INTEGER NOT NULL CHECK (bedrooms BETWEEN 0 AND 20),
        bathrooms   INTEGER NOT NULL CHECK (bathrooms BETWEEN 0 AND 20),
        status      TEXT    NOT NULL
                        CHECK (status IN ('Vacant', 'Occupied', 'Maintenance')),
        rent_amount REAL    NOT NULL CHECK (rent_amount > 0),
        FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE RESTRICT,
        UNIQUE (property_id, unit_number)
    );

    CREATE TABLE residents (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name    TEXT    NOT NULL CHECK (length(first_name) BETWEEN 1 AND 50),
        last_name     TEXT    NOT NULL CHECK (length(last_name) BETWEEN 1 AND 50),
        email         TEXT    NOT NULL UNIQUE,
        phone         TEXT    NOT NULL UNIQUE,
        date_of_birth TEXT    NOT NULL,
        status        TEXT    NOT NULL
                          CHECK (status IN ('Active', 'Inactive', 'Previous')),
        created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE leases (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        unit_id      INTEGER NOT NULL,
        resident_id  INTEGER NOT NULL,
        start_date   TEXT    NOT NULL,
        end_date     TEXT    NOT NULL,
        monthly_rent REAL    NOT NULL CHECK (monthly_rent > 0),
        status       TEXT    NOT NULL
                         CHECK (status IN ('Active', 'Expired', 'Terminated')),
        FOREIGN KEY (unit_id)     REFERENCES units(id)     ON DELETE RESTRICT,
        FOREIGN KEY (resident_id) REFERENCES residents(id) ON DELETE RESTRICT,
        CHECK (end_date > start_date)
    );

    CREATE TABLE staff (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        name      TEXT    NOT NULL,
        email     TEXT    NOT NULL UNIQUE,
        role      TEXT    NOT NULL
                      CHECK (role IN ('Property Manager', 'Maintenance', 'Leasing Agent', 'Admin')),
        is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
    );

    CREATE TABLE maintenance_requests (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        unit_id        INTEGER NOT NULL,
        staff_id       INTEGER,
        title          TEXT    NOT NULL,
        description    TEXT    NOT NULL,
        priority       TEXT    NOT NULL
                           CHECK (priority IN ('High', 'Medium', 'Low')),
        status         TEXT    NOT NULL
                           CHECK (status IN ('Open', 'In Progress', 'Completed', 'Cancelled')),
        reported_date  TEXT    NOT NULL,
        completed_date TEXT,
        FOREIGN KEY (unit_id)  REFERENCES units(id)  ON DELETE RESTRICT,
        FOREIGN KEY (staff_id) REFERENCES staff(id)  ON DELETE SET NULL,
        CHECK (completed_date IS NULL OR completed_date >= reported_date)
    );
    """)

    conn.commit()
    conn.close()
    print("Database schema created successfully.")


if __name__ == "__main__":
    create_tables()
