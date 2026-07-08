# Yusuf Part - Week 5 Database Task

This part contains the database schema and seed data for the Property Management Database.

## Files

- `schema.py` creates all database tables, constraints, foreign keys, and turns on `PRAGMA foreign_keys = ON`.
- `seed.py` inserts realistic sample data for properties, units, residents, leases, staff, and maintenance requests.
- `property_management.db` is created after running `seed.py`.

## How to run

```bash
python seed.py
```

This will create a fresh database and insert the seed data.

## Tables included

- properties
- units
- residents
- leases
- staff
- maintenance_requests

## Constraints included

- Primary keys on all tables
- Foreign keys between related tables
- NOT NULL constraints
- UNIQUE constraints for emails and unit numbers inside each property
- CHECK constraints for rent, area, dates, status, priority, and active flags

The schema also uses `ON DELETE RESTRICT` for important linked records so a property or unit cannot be deleted while residents, leases, or maintenance records still depend on it. This helps avoid the Week 4 bug where residents stayed in the system without a linked property or unit.
