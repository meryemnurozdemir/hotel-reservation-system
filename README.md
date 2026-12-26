# Hotel Reservation Management System

A desktop application for managing hotel guests, rooms, reservations, and summary reports using Python (Tkinter) and PostgreSQL.

## Features
- **Guests:** List, search (`ILIKE`), add, update, and delete guests with input validation (phone length, character limits, email check).
- **Reservations:** 5-table `JOIN` view, status and guest filtering, full CRUD, and overlapping room-booking prevention.
- **Rooms:** Room and category listing, category filtering, and nightly price updates.
- **Reports:** Summary statistics (`COUNT`, `SUM`, `AVG`, `GROUP BY`) by room category and reservation status.
- **Database Integrity & Security:** Parameterized SQL queries (`%s`), `CHECK` / `UNIQUE` / `FOREIGN KEY` constraints, and environment-variable-based password handling (`DB_PASSWORD`).

## Technologies
- Python 3
- Tkinter (`ttk`)
- PostgreSQL
- `psycopg2`

## How to Run
1. Install the PostgreSQL driver:
   ```bash
   pip install psycopg2-binary
