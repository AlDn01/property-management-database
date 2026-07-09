# Property Management Database

A relational database layer for a property management platform, modeled after **Makulli** - the application tested during Week 4 QA testing. This week's task was to design the schema properly, using several of the Week 4 bugs as the basis for real constraints.

Built as part of the AMTEC Links IT internship, Week 5 - Databases & SQL.

---

## Tech Stack

- **Python 3** - `sqlite3` module (built-in, no external dependencies)
- **SQLite** - file-based relational database
- **DB Browser for SQLite** - optional GUI for visual inspection ([sqlitebrowser.org](https://sqlitebrowser.org))

---

## Repository Structure

```
property_management/
├── schema.py                  # Table definitions, constraints, PRAGMA setup
├── seed.py                    # Realistic seed data (3 properties, 8 units, 5 residents, 5 leases, 4 requests)
├── queries.py                 # All 8 required queries with labelled, formatted output
├── property_management.db     # Populated SQLite database file
└── README.md                  # This file
```

---

## How to Run

```bash
# Clone the repository
git clone <repo-url>
cd property_management

# Create the schema and populate with seed data
python seed.py

# Run all 8 queries - prints clean, labelled output to the terminal
python queries.py
```

`seed.py` calls `schema.py` internally, so running it alone rebuilds the database from scratch every time. This keeps the `.db` file reproducible - nobody needs to share database files manually, just re-run the two scripts.

To inspect the database visually, open `property_management.db` in **DB Browser for SQLite**.

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    PROPERTIES ||--o{ UNITS : contains
    UNITS ||--o{ LEASES : has
    RESIDENTS ||--o{ LEASES : signs
    UNITS ||--o{ MAINTENANCE_REQUESTS : has
    STAFF ||--o{ MAINTENANCE_REQUESTS : "assigned to"

    PROPERTIES {
        int id PK
        text name
        text address
        text city
        text country
        text type
        text created_at
    }
    UNITS {
        int id PK
        int property_id FK
        text unit_number
        text type
        real area_sqm
        int bedrooms
        int bathrooms
        text status
        real rent_amount
    }
    RESIDENTS {
        int id PK
        text first_name
        text last_name
        text email UK
        text phone UK
        text date_of_birth
        text status
    }
    LEASES {
        int id PK
        int unit_id FK
        int resident_id FK
        text start_date
        text end_date
        real monthly_rent
        text status
    }
    STAFF {
        int id PK
        text name
        text email UK
        text role
        int is_active
    }
    MAINTENANCE_REQUESTS {
        int id PK
        int unit_id FK
        int staff_id FK
        text title
        text priority
        text status
        text reported_date
        text completed_date
    }
```

---

## Bug Fixes - Verified and Extended by Asem

Part of my contribution this week was auditing the schema against every bug found during Week 4 QA testing on Makulli, and confirming each constraint actually rejects the bad data it claims to. I ran live insert tests against three of the fixes below to confirm they throw `IntegrityError` rather than just looking correct on paper.

### ✅ Fixed at the schema level

| Bug | Constraint | Status |
|---|---|---|
| BUG-02 - zero/negative unit area accepted | `CHECK(area_sqm > 0)` | Verified |
| BUG-03 - bedrooms/bathrooms accepted absurd values (e.g. 100,000,000) | `CHECK(bedrooms/bathrooms BETWEEN 0 AND 20)` | Added & tested by Asem |
| BUG-04 - duplicate unit number crashed with an Internal Server Error | `UNIQUE(property_id, unit_number)` | Verified - now fails cleanly with a constraint error instead of crashing |
| BUG-05 - duplicate resident email accepted | `UNIQUE(email)` | Verified |
| BUG-06 - duplicate phone number accepted with no warning | `UNIQUE(phone)` | Added & tested by Asem |
| BUG-07 - 500+ character names broke the residents list UI | `CHECK(length(name) BETWEEN 1 AND 50)` | Added & tested by Asem |
| BUG-09 - negative monthly rent accepted on leases | `CHECK(monthly_rent > 0)` | Verified |
| BUG-10 - lease end date before start date accepted | `CHECK(end_date > start_date)` | Verified |
| BUG-12 (partial) - maintenance completion date before report date | `CHECK(completed_date >= reported_date)` | Verified |

### 🟡 Intentionally NOT prevented (detected instead)

| Bug | Why it isn't blocked |
|---|---|
| BUG-11 - duplicate active leases for the same resident/unit | Not blocked by a constraint on purpose. **Q6** exists specifically to *detect* this pattern rather than prevent it - this mirrors real-world data auditing, where some inconsistent data needs a reporting query rather than a hard insert-time block. A duplicate lease is seeded intentionally so Q6 has something to find. |

### 🚫 Cannot be fixed at the database layer

| Bug | Reason |
|---|---|
| BUG-08 - special characters in name/address fields | A CHECK constraint strict enough to catch this would also reject legitimate names like `O'Brien` or `Al-Rashid`. This needs input sanitization at the application layer, not a SQL rule. |
| BUG-15 / BUG-16 - .exe / .zip file uploads accepted | No `documents` or file-upload table exists in this schema. This is an application/UI concern, not a database one. |
| BUG-17 - mobile layout breaking in portrait mode | Pure frontend/CSS issue. |
| BUG-18 - browser back button losing unsaved form data | Pure frontend/UX issue. |

---

## Queries - Asem's Contribution (Q1–Q4)

All four queries use **explicit `INNER JOIN` / `LEFT JOIN`** syntax rather than implicit joins via `WHERE`, per the task's guidance on writing clear, debuggable, professional SQL.

| Query | Description | Join Pattern |
|---|---|---|
| **Q1** | Lists all occupied units with their current active resident | `units → properties`, `units → leases → residents` (INNER JOIN - only rows with a full match) |
| **Q2** | Total monthly revenue per property, summed from active leases | `properties → units → leases` (LEFT JOIN - properties with zero active leases still appear with AED 0.00) |
| **Q3** | Leases expiring within the next 60 days, with days remaining | `leases → residents`, `leases → units → properties`, using `julianday()` date math |
| **Q4** | All vacant units with property, type, area, and rent | `units → properties` (INNER JOIN - no lease join needed since vacant units have none) |

Each query function in `queries.py` includes inline comments explaining the exact join path and why that join type (INNER vs LEFT) was chosen.

---

## Queries - Allaa's Contribution (Q5-Q8)

*[Allaa - replace this section with a short description of your query logic once implemented: Q5 (maintenance by priority), Q6 (duplicate lease detection), Q7 (maintenance history), Q8 (staff workload)]*

---

## Team Contributions

| Member | Contribution |
|---|---|
| **Yusuf** | Designed and implemented the original `schema.py` (all 6 tables, PRAGMA foreign key enforcement, initial constraints) and `seed.py` (realistic UAE property data) |
| **Asem** | Audited Yusuf's schema against all Week 4 bugs, added 3 missing constraints (BUG-03, BUG-06, BUG-07) with live insert tests to verify they work, added the intentional duplicate lease to `seed.py` for Q6 demonstration, implemented and documented **Q1-Q4** in `queries.py` |
| **Allaa** | *[Allaa - add a short summary of your Q5–Q8 implementation and any output formatting improvements you made]* |

---

## Notes for Future Development

- Status values throughout the schema use **Title Case** (`'Active'`, `'Occupied'`, `'Open'`) - any new queries or app code should match this casing exactly, since SQLite string comparisons are case-sensitive by default.
- The `staff_id` foreign key column on `maintenance_requests` is intentionally named `staff_id`, not `assigned_to` - keep this consistent across any new code.
- This schema is designed to be the backend for the Week 7 capstone project - table and constraint choices were made with that reuse in mind.
