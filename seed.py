"""
seed.py
-------
Author: Yusuf
Reviewed & finalized by: Asem

Populates the database with realistic UAE property management seed data.
Run this file to reset and repopulate the database from scratch.

Changes from Yusuf's original:
  - Added one duplicate active lease for Omar Hassan (resident_id=1, unit_id=1)
    so that Q6 (duplicate lease detection) has data to find and demonstrate
    the bug that was identified in Week 4 QA testing (BUG-11).
  - All other data is unchanged from Yusuf's original seed.
"""

from schema import create_tables, get_connection, DB_FILE


def insert_seed_data():
    """Drop, recreate, and populate all tables with test data."""
    create_tables()
    conn = get_connection()
    cursor = conn.cursor()

    # ── Properties ─────────────────────────────────────────────────────────────
    properties = [
        ("Makulli Heights",   "Al Reem Street 10",  "Abu Dhabi", "UAE", "Apartment", "2026-07-01"),
        ("Palm Residence",    "Corniche Road 22",    "Abu Dhabi", "UAE", "Apartment", "2026-07-01"),
        ("Yas Garden Villas", "Yas Island Zone 4",   "Abu Dhabi", "UAE", "Villa",     "2026-07-01"),
    ]
    cursor.executemany(
        "INSERT INTO properties (name, address, city, country, type, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        properties
    )

    # ── Units ──────────────────────────────────────────────────────────────────
    # property_id 1 = Makulli Heights
    # property_id 2 = Palm Residence
    # property_id 3 = Yas Garden Villas
    units = [
        (1, "A-101", "1BR",    72.5,  1, 1, "Occupied",    5200),
        (1, "A-102", "2BR",    110.0, 2, 2, "Occupied",    7600),
        (1, "A-103", "Studio", 45.0,  0, 1, "Vacant",      3600),
        (2, "B-201", "2BR",    118.0, 2, 2, "Occupied",    8200),
        (2, "B-202", "3BR",    152.0, 3, 3, "Maintenance", 10400),
        (2, "B-203", "1BR",    68.0,  1, 1, "Vacant",      4900),
        (3, "V-01",  "Villa",  240.0, 4, 4, "Occupied",    15000),
        (3, "V-02",  "Villa",  220.0, 3, 3, "Vacant",      13200),
    ]
    cursor.executemany(
        """INSERT INTO units
           (property_id, unit_number, type, area_sqm, bedrooms, bathrooms, status, rent_amount)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        units
    )

    # ── Residents ──────────────────────────────────────────────────────────────
    residents = [
        ("Omar",   "Hassan",  "omar.hassan@example.com",   "+971501111111", "1995-03-12", "Active",   "2026-07-01"),
        ("Sara",   "Ali",     "sara.ali@example.com",      "+971502222222", "1998-09-25", "Active",   "2026-07-01"),
        ("Khaled", "Mansour", "khaled.mansour@example.com","+971503333333", "1990-01-18", "Active",   "2026-07-01"),
        ("Mariam", "Nasser",  "mariam.nasser@example.com", "+971504444444", "1993-06-05", "Active",   "2026-07-01"),
        ("Ahmed",  "Farouk",  "ahmed.farouk@example.com",  "+971505555555", "1989-11-30", "Previous", "2026-07-01"),
    ]
    cursor.executemany(
        """INSERT INTO residents
           (first_name, last_name, email, phone, date_of_birth, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        residents
    )

    # ── Leases ─────────────────────────────────────────────────────────────────
    # unit_id, resident_id, start_date, end_date, monthly_rent, status
    leases = [
        (1, 1, "2026-01-01", "2026-12-31", 5200,  "Active"),   # Omar   → A-101
        (2, 2, "2026-02-01", "2026-11-30", 7600,  "Active"),   # Sara   → A-102
        (4, 3, "2026-03-01", "2026-09-15", 8200,  "Active"),   # Khaled → B-201
        (7, 4, "2026-04-01", "2027-03-31", 15000, "Active"),   # Mariam → V-01
        # Duplicate active lease for Omar on the same unit (A-101)
        # Intentionally seeded so Q6 can detect it — mirrors BUG-11 from Week 4
        (1, 1, "2026-01-01", "2026-12-31", 5200,  "Active"),
    ]
    cursor.executemany(
        "INSERT INTO leases (unit_id, resident_id, start_date, end_date, monthly_rent, status) VALUES (?, ?, ?, ?, ?, ?)",
        leases
    )

    # ── Staff ──────────────────────────────────────────────────────────────────
    staff = [
        ("Nour Salem",  "nour.salem@example.com",  "Property Manager", 1),
        ("Hani Adel",   "hani.adel@example.com",   "Maintenance",      1),
        ("Lina Omar",   "lina.omar@example.com",   "Leasing Agent",    1),
        ("Fadi Karim",  "fadi.karim@example.com",  "Admin",            0),
    ]
    cursor.executemany(
        "INSERT INTO staff (name, email, role, is_active) VALUES (?, ?, ?, ?)",
        staff
    )

    # ── Maintenance Requests ───────────────────────────────────────────────────
    # unit_id, staff_id, title, description, priority, status, reported_date, completed_date
    maintenance_requests = [
        (1, 2, "AC not cooling",
         "Resident reported that the AC is not cooling properly.",
         "High", "Open", "2026-07-02", None),

        (2, 2, "Water leak",
         "Small water leak under the kitchen sink.",
         "Medium", "In Progress", "2026-07-03", None),

        (5, 2, "Bathroom repair",
         "Bathroom tiles need repair before the unit can be rented.",
         "Medium", "Open", "2026-07-04", None),

        (7, 1, "Gate remote issue",
         "Villa gate remote is not working.",
         "Low", "Completed", "2026-06-25", "2026-06-27"),
    ]
    cursor.executemany(
        """INSERT INTO maintenance_requests
           (unit_id, staff_id, title, description, priority, status, reported_date, completed_date)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        maintenance_requests
    )

    conn.commit()
    conn.close()
    print(f"Seed data inserted successfully into {DB_FILE}.")


if __name__ == "__main__":
    insert_seed_data()
