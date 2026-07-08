import sqlite3
from pathlib import Path

DB_FILE = Path("property_management.db")


def get_connection():
    """Create a database connection and turn on foreign keys."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Re-create the database cleanly each time schema.py runs.
    cursor.executescript("""
    DROP TABLE IF EXISTS maintenance_requests;
    DROP TABLE IF EXISTS leases;
    DROP TABLE IF EXISTS residents;
    DROP TABLE IF EXISTS units;
    DROP TABLE IF EXISTS staff;
    DROP TABLE IF EXISTS properties;

    CREATE TABLE properties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        address TEXT NOT NULL,
        city TEXT NOT NULL,
        country TEXT NOT NULL,
        type TEXT NOT NULL CHECK (type IN ('Apartment', 'Villa', 'Townhouse', 'Commercial')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE (name, address)
    );

    CREATE TABLE units (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        property_id INTEGER NOT NULL,
        unit_number TEXT NOT NULL,
        type TEXT NOT NULL CHECK (type IN ('Studio', '1BR', '2BR', '3BR', 'Office', 'Villa')),
        area_sqm REAL NOT NULL CHECK (area_sqm > 0),
        bedrooms INTEGER NOT NULL CHECK (bedrooms >= 0),
        bathrooms INTEGER NOT NULL CHECK (bathrooms >= 0),
        status TEXT NOT NULL CHECK (status IN ('Vacant', 'Occupied', 'Maintenance')),
        rent_amount REAL NOT NULL CHECK (rent_amount > 0),
        FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE RESTRICT,
        UNIQUE (property_id, unit_number)
    );

    CREATE TABLE residents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        phone TEXT NOT NULL,
        date_of_birth TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('Active', 'Inactive', 'Previous')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE leases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        unit_id INTEGER NOT NULL,
        resident_id INTEGER NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        monthly_rent REAL NOT NULL CHECK (monthly_rent > 0),
        status TEXT NOT NULL CHECK (status IN ('Active', 'Expired', 'Terminated')),
        FOREIGN KEY (unit_id) REFERENCES units(id) ON DELETE RESTRICT,
        FOREIGN KEY (resident_id) REFERENCES residents(id) ON DELETE RESTRICT,
        CHECK (end_date > start_date)
    );

    CREATE TABLE staff (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        role TEXT NOT NULL CHECK (role IN ('Property Manager', 'Maintenance', 'Leasing Agent', 'Admin')),
        is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
    );

    CREATE TABLE maintenance_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        unit_id INTEGER NOT NULL,
        staff_id INTEGER,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        priority TEXT NOT NULL CHECK (priority IN ('High', 'Medium', 'Low')),
        status TEXT NOT NULL CHECK (status IN ('Open', 'In Progress', 'Completed', 'Cancelled')),
        reported_date TEXT NOT NULL,
        completed_date TEXT,
        FOREIGN KEY (unit_id) REFERENCES units(id) ON DELETE RESTRICT,
        FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE SET NULL,
        CHECK (completed_date IS NULL OR completed_date >= reported_date)
    );
    """)

    conn.commit()
    conn.close()
    print("Database schema created successfully.")


if __name__ == "__main__":
    create_tables()
