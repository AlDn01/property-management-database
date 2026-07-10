"""
queries.py
----------
Q1 - Q4  : Implemented by Asem Ahmed
Q5 - Q8  : To be implemented by Allaa Belaiche

Run this file directly:  python queries.py
Requires seed data:      python seed.py  (run first)

Important notes for Allaa:
  - Status values are Title Case: 'Active', 'Open', 'Occupied', etc.
  - The maintenance FK column is 'staff_id' (not 'assigned_to')
  - Use the print_header() and print_table() helpers for consistent output
  - For Q7, unit_id=1 (A-101, Makulli Heights) is a good demo unit
"""

from schema import get_connection


# ── Output formatting helpers ──────────────────────────────────────────────────

def print_header(query_id, title):
    """Print a clearly labelled section header for each query."""
    print()
    print("=" * 65)
    print(f"  {query_id} | {title}")
    print("=" * 65)


def print_table(rows, headers):
    """
    Print query results as a clean aligned table.
    - Calculates column widths automatically from data
    - Shows a clear '(no results found)' message when empty
    - Prints row count at the bottom
    """
    if not rows:
        print("  (no results found)")
        return

    # Column width = max of header length vs longest value in that column
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val) if val is not None else "-"))

    fmt       = "  " + "  ".join(f"{{:<{w}}}" for w in col_widths)
    separator = "  " + "  ".join("-" * w for w in col_widths)

    print(fmt.format(*headers))
    print(separator)
    for row in rows:
        display = [str(v) if v is not None else "-" for v in row]
        print(fmt.format(*display))

    print(f"\n  {len(rows)} row(s) returned.")


# ══════════════════════════════════════════════════════════════════════════════
#  Q1 — All occupied units with current resident full name
#
#  JOIN path:
#    units  → properties   (units.property_id  = properties.id)
#    units  → leases       (units.id           = leases.unit_id)
#    leases → residents    (leases.resident_id = residents.id)
#
#  INNER JOIN is used throughout: we only want rows that satisfy
#  all three relationships simultaneously.
#
#  Filter: units.status = 'Occupied' AND leases.status = 'Active'
#  ensures we get the live lease, not expired or terminated ones.
# ══════════════════════════════════════════════════════════════════════════════

def q1_occupied_units(conn):
    print_header("Q1", "All Occupied Units with Current Resident Name")

    query = """
        SELECT
            p.name                                 AS property_name,
            u.unit_number                          AS unit,
            u.type                                 AS unit_type,
            r.first_name || ' ' || r.last_name     AS resident_name
        FROM units AS u
            INNER JOIN properties AS p
                ON u.property_id = p.id
            INNER JOIN leases AS l
                ON l.unit_id = u.id
            INNER JOIN residents AS r
                ON l.resident_id = r.id
        WHERE
            u.status = 'Occupied'
            AND l.status = 'Active'
        ORDER BY
            p.name,
            u.unit_number
    """

    rows = conn.execute(query).fetchall()
    print_table(rows, ["Property", "Unit", "Type", "Resident Name"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q2 — Total monthly revenue per property (active leases only)
#
#  JOIN path:
#    properties → units    (units.property_id = properties.id)
#    units      → leases   (leases.unit_id    = units.id)
#
#  LEFT JOIN from properties ensures properties with zero active leases
#  still appear in the results with AED 0.00 revenue.
#
#  COALESCE(SUM(...), 0) handles the NULL that SUM returns when
#  there are no matching rows after a LEFT JOIN.
#
#  GROUP BY p.id groups the sum per property.
#  ORDER BY revenue DESC shows highest earners first.
# ══════════════════════════════════════════════════════════════════════════════

def q2_monthly_revenue(conn):
    print_header("Q2", "Total Monthly Revenue per Property (Active Leases)")

    query = """
        SELECT
            p.name                            AS property_name,
            COUNT(l.id)                       AS active_leases,
            COALESCE(SUM(l.monthly_rent), 0)  AS total_monthly_revenue
        FROM properties AS p
            LEFT JOIN units AS u
                ON u.property_id = p.id
            LEFT JOIN leases AS l
                ON l.unit_id = u.id
                AND l.status = 'Active'
        GROUP BY
            p.id,
            p.name
        ORDER BY
            total_monthly_revenue DESC
    """

    rows = conn.execute(query).fetchall()
    formatted = [
        (row[0], row[1], f"AED {row[2]:,.2f}")
        for row in rows
    ]
    print_table(formatted, ["Property", "Active Leases", "Monthly Revenue"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q3 — Leases expiring within the next 60 days
#
#  JOIN path:
#    leases → residents    (leases.resident_id = residents.id)
#    leases → units        (leases.unit_id     = units.id)
#    units  → properties   (units.property_id  = properties.id)
#
#  Date logic:
#    julianday() converts date strings to a floating-point day number.
#    Subtracting julianday('now') gives exact days remaining.
#    CAST(... AS INTEGER) truncates decimals for clean display.
#    BETWEEN 0 AND 60 excludes already-expired leases (negative days).
#
#  ORDER BY days_remaining ASC puts most urgent expiries at the top.
# ══════════════════════════════════════════════════════════════════════════════

def q3_expiring_leases(conn):
    print_header("Q3", "Leases Expiring Within the Next 60 Days")

    query = """
        SELECT
            r.first_name || ' ' || r.last_name           AS resident_name,
            u.unit_number                                 AS unit,
            p.name                                        AS property,
            l.end_date                                    AS lease_end_date,
            CAST(julianday(l.end_date) - julianday('now') AS INTEGER)
                                                          AS days_remaining
        FROM leases AS l
            INNER JOIN residents AS r
                ON l.resident_id = r.id
            INNER JOIN units AS u
                ON l.unit_id = u.id
            INNER JOIN properties AS p
                ON u.property_id = p.id
        WHERE
            l.status = 'Active'
            AND julianday(l.end_date) - julianday('now') BETWEEN 0 AND 60
        ORDER BY
            days_remaining ASC
    """

    rows = conn.execute(query).fetchall()
    print_table(rows, ["Resident", "Unit", "Property", "End Date", "Days Left"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q4 — All vacant units available for lease
#
#  JOIN path:
#    units → properties    (units.property_id = properties.id)
#
#  No lease join needed — vacant units have no active lease by definition.
#  INNER JOIN since every unit must belong to a valid property.
#
#  ORDER BY property then rent DESC helps leasing agents prioritise
#  higher-value vacant units within each property.
# ══════════════════════════════════════════════════════════════════════════════

def q4_vacant_units(conn):
    print_header("Q4", "All Vacant Units Available for Lease")

    query = """
        SELECT
            p.name          AS property,
            u.unit_number   AS unit,
            u.type          AS type,
            u.area_sqm      AS area_sqm,
            u.bedrooms      AS beds,
            u.bathrooms     AS baths,
            u.rent_amount   AS rent_per_month
        FROM units AS u
            INNER JOIN properties AS p
                ON u.property_id = p.id
        WHERE
            u.status = 'Vacant'
        ORDER BY
            p.name,
            u.rent_amount DESC
    """

    rows = conn.execute(query).fetchall()
    formatted = [
        (row[0], row[1], row[2], f"{row[3]:.1f} sqm", row[4], row[5], f"AED {row[6]:,.2f}")
        for row in rows
    ]
    print_table(formatted, ["Property", "Unit", "Type", "Area", "Beds", "Baths", "Rent / Month"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q5 — Open maintenance requests per property, grouped by priority
#
#  JOIN path:
#    maintenance_requests → units        (maintenance_requests.unit_id = units.id)
#    units                → properties   (units.property_id = properties.id)
#
#  INNER JOIN throughout: a maintenance request always belongs to a real
#  unit, and every unit belongs to a real property, so no rows are lost.
#
#  Filter: status IN ('Open', 'In Progress') — matches Title Case values
#  from the CHECK constraint on maintenance_requests.status.
#
#  GROUP BY property name AND priority gives one row per
#  (property, priority) combination, e.g. "Makulli Heights / High".
#
#  ORDER BY property, then priority (High → Medium → Low) via a CASE
#  expression, since the alphabetical order of the words themselves
#  doesn't match urgency order.
# ══════════════════════════════════════════════════════════════════════════════

def q5_maintenance_by_priority(conn):
    print_header("Q5", "Open Maintenance Requests per Property by Priority")

    query = """
        SELECT
            p.name          AS property,
            m.priority      AS priority,
            COUNT(m.id)     AS open_requests
        FROM maintenance_requests AS m
            INNER JOIN units AS u
                ON m.unit_id = u.id
            INNER JOIN properties AS p
                ON u.property_id = p.id
        WHERE
            m.status IN ('Open', 'In Progress')
        GROUP BY
            p.name,
            m.priority
        ORDER BY
            p.name,
            CASE m.priority
                WHEN 'High'   THEN 1
                WHEN 'Medium' THEN 2
                WHEN 'Low'    THEN 3
            END
    """

    rows = conn.execute(query).fetchall()
    print_table(rows, ["Property", "Priority", "Open Requests"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q6 — Residents with more than one active lease (BUG-11 detection)
#
#  JOIN path:
#    leases → residents    (leases.resident_id = residents.id)
#
#  INNER JOIN since every lease must reference a real resident.
#
#  Filter: leases.status = 'Active' — only currently active leases count
#  toward the duplicate check (an old expired lease plus a new active
#  one is normal, not a bug).
#
#  GROUP BY l.resident_id groups leases per resident.
#  HAVING COUNT(*) > 1 keeps only residents with 2+ active leases —
#  this is what surfaces the seeded BUG-11 duplicate for Omar Hassan
#  (resident_id = 1, both leases on unit_id = 1).
#
#  ORDER BY active_lease_count DESC puts the worst offenders first.
# ══════════════════════════════════════════════════════════════════════════════

def q6_duplicate_leases(conn):
    print_header("Q6", "Residents with More Than One Active Lease (BUG-11 Detection)")

    query = """
        SELECT
            r.id                                   AS resident_id,
            r.first_name || ' ' || r.last_name     AS resident_name,
            COUNT(*)                               AS active_lease_count
        FROM leases AS l
            INNER JOIN residents AS r
                ON l.resident_id = r.id
        WHERE
            l.status = 'Active'
        GROUP BY
            l.resident_id
        HAVING
            COUNT(*) > 1
        ORDER BY
            active_lease_count DESC
    """

    rows = conn.execute(query).fetchall()
    print_table(rows, ["Resident ID", "Resident Name", "Active Leases"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q7 — Full maintenance history for a given unit, newest first
#
#  JOIN path:
#    maintenance_requests → staff   (maintenance_requests.staff_id = staff.id)
#
#  LEFT JOIN to staff (not INNER) because staff_id is nullable —
#  a request can exist with no staff assigned yet, or staff_id can be
#  set to NULL if a staff member is deleted (ON DELETE SET NULL).
#  An INNER JOIN would silently drop those unassigned requests.
#
#  Hardcoded to unit_id = 1 (A-101, Makulli Heights) for the demo, per
#  Asem's note.
#
#  ORDER BY reported_date DESC shows the most recent request first.
# ══════════════════════════════════════════════════════════════════════════════

def q7_maintenance_history(conn, unit_id=1):
    print_header("Q7", f"Full Maintenance History for Unit A-101 (unit_id = {unit_id})")

    query = """
        SELECT
            m.reported_date    AS reported,
            m.title             AS title,
            m.priority          AS priority,
            m.status            AS status,
            COALESCE(s.name, 'Unassigned')
                                AS assigned_staff,
            m.completed_date    AS completed
        FROM maintenance_requests AS m
            LEFT JOIN staff AS s
                ON m.staff_id = s.id
        WHERE
            m.unit_id = ?
        ORDER BY
            m.reported_date DESC
    """

    rows = conn.execute(query, (unit_id,)).fetchall()
    print_table(rows, ["Reported", "Title", "Priority", "Status", "Assigned Staff", "Completed"])


# ══════════════════════════════════════════════════════════════════════════════
#  Q8 — All staff and how many maintenance requests each is assigned
#
#  JOIN path:
#    staff → maintenance_requests   (staff.id = maintenance_requests.staff_id)
#
#  LEFT JOIN from staff (not INNER) so staff members with zero
#  assignments — e.g. non-Maintenance roles like Property Manager,
#  Leasing Agent, Admin — still appear in the results with a count of 0,
#  instead of being silently excluded.
#
#  COUNT(m.id) rather than COUNT(*) is important here: COUNT(*) would
#  count 1 for every staff row even when the LEFT JOIN produced no
#  matching maintenance_requests row (m.id would be NULL, and COUNT
#  ignores NULLs).
#
#  GROUP BY staff.id, staff.name groups the count per staff member.
#  ORDER BY requests_assigned DESC shows the busiest staff first.
# ══════════════════════════════════════════════════════════════════════════════

def q8_staff_maintenance_count(conn):
    print_header("Q8", "Staff Members and Number of Maintenance Requests Assigned")

    query = """
        SELECT
            s.name          AS staff_name,
            s.role          AS role,
            COUNT(m.id)     AS requests_assigned
        FROM staff AS s
            LEFT JOIN maintenance_requests AS m
                ON m.staff_id = s.id
        GROUP BY
            s.id,
            s.name
        ORDER BY
            requests_assigned DESC
    """

    rows = conn.execute(query).fetchall()
    print_table(rows, ["Staff Name", "Role", "Requests Assigned"])



# ── Main runner ───────────────────────────────────────────────────────────────

def run_all():
    conn = get_connection()

    # Asem's queries — Q1 through Q4
    q1_occupied_units(conn)
    q2_monthly_revenue(conn)
    q3_expiring_leases(conn)
    q4_vacant_units(conn)

    # Allaa's queries — Q5 through Q8
    q5_maintenance_by_priority(conn)
    q6_duplicate_leases(conn)
    q7_maintenance_history(conn)
    q8_staff_maintenance_count(conn)

    conn.close()
    print()
    print("=" * 65)
    print("  All queries complete.")
    print("=" * 65)


if __name__ == "__main__":
    run_all()
