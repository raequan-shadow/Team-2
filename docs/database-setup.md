# SmartPark - Database Setup

## 1. Database Selection

Our team selected SQLite as the development database for
SmartPark because it is lightweight, easy to configure,
and does not require a separate database server.

Each team member maintains a local SQLite database using
the same database initialization script.

## 2. Technology Stack

- Frontend: React
- Backend: Python Flask
- Database: SQLite
- ORM and database access: SQLAlchemy 2.1

## 3. Local Database Setup and Sprint 3 Database Upgrade

### Important Instructions

This section provides consolidated database setup and
upgrade instructions for instructors, teaching assistants,
and team members.

These instructions support:

- Existing databases configured during Sprint 2.
- Databases that have received some Sprint 3 updates.
- Databases that have received all Sprint 3 updates.
- Fresh installations of SmartPark.

Anyone who previously completed the Sprint 2 database
setup can follow this section to upgrade directly to
the latest Sprint 3 database structure.

The previously distributed individual database update
guides are not required when following these consolidated
instructions.

### 3.1 Database Changes Introduced During Sprint 3

| Implementation | Description |
|---|---|
| Parking spot identity correction | Corrected the parking spot primary key to prevent records from different decks overwriting each other |
| Issue #41 | Implemented persistent SQLite storage for parking sessions |
| Issue #42 | Implemented Flask parking-session endpoints and backend availability verification |
| Issue #43 | Implemented database-backed protection against conflicting active parking-space assignments |

#### Parking Spot Identity Correction

The original Sprint 2 database used `spot_id` as the
primary key of the `parking_spots` table.

However, parking spot identifiers are repeated across
different parking decks.

For example, parking spot `1A-02` exists in multiple
parking decks.

Although these represent different physical parking
spaces, the original database treated them as the
same record.

During database initialization, the SQLite upsert
operation overwrote existing records with matching
parking spot identifiers.

As a result, only 16 parking spot records were stored
instead of the intended 96 records.

The parking spot model was corrected to use a composite
primary key consisting of:

- `spot_id`
- `deck_id`

The database initialization logic was also updated to
use both identifiers during SQLite upserts.

This ensures that parking spots belonging to different
parking decks are stored independently.

The corrected database contains six parking decks and
96 sample parking spot records.

The correction was implemented in:

- `v2/backend/models.py`
- `v2/backend/init_db.py`

GitHub implementation reference:

- Commit: `8ed084a`
- Commit message: Fix parking spot identity and prevent cross-deck data overwrites
- Pull Request: #49

#### Persistent Parking Session Storage — Issue #41

A new `parking_sessions` table was introduced to
persistently store parking-session information.

Each parking session references a valid parking space
using the combination of `spot_id` and `deck_id`.

A separate migration script was introduced to create
the new table without resetting existing parking data.

The implementation, engineering decisions, and testing
results are documented in Section 9.

#### Backend Parking Session Verification — Issue #42

Flask endpoints were introduced to validate parking
availability and create, retrieve, and end persistent
parking sessions.

The existing parking spot availability endpoint was
also updated to consider active parking sessions.

Issue #42 does not introduce an additional database
schema change.

The implementation, engineering decisions, acceptance
criteria, and testing results are documented in
Section 10.

#### Conflicting Parking Assignment Prevention — Issue #43

A partial unique index was introduced to prevent
multiple active parking sessions from referencing
the same parking space.

The migration script was extended to create the new
index in existing databases without deleting or
overwriting existing records.

Backend transaction handling was also updated to
reject conflicting assignments with a controlled
HTTP 409 Conflict response.

The implementation, engineering decisions, acceptance
criteria, and testing results are documented in
Section 11.

### 3.2 Why Existing Databases Require an Update

Each team member maintains a local SQLite database.

Pulling updated source code from GitHub does not
automatically update an existing local SQLite database.

SQLAlchemy models describe the expected database
structure, but updating these models does not
automatically modify existing table definitions.

The initializer uses SQLAlchemy models and the configured
`DATABASE_PATH`.

By default, `DB_PATH=./database/smartpark.db` resolves to:

`v2/database/smartpark.db`

The initializer creates missing `parking_decks`,
`parking_spots`, and `parking_sessions` tables and
imports the CSV fixtures with SQLite upserts.

Re-running it updates matching parking deck and spot rows.

It does not drop or recreate the database, but it may
reset existing occupancy values to the original CSV
values.

It also does not automatically replace an existing
primary key or create missing indexes on an existing
table.

Therefore:

- Original Sprint 2 databases require a backup and
  rebuild using the corrected schema.
- Existing databases with the corrected composite
  primary key require only the updated migration script.
- Fresh installations can use the updated initializer.

### 3.3 Prepare the Repository and Environment

#### Step 1 — Stop the application

Stop the following services if they are running:

- Flask backend.
- React frontend.
- Occupancy simulator.

Use Ctrl+C in their respective terminals.

This prevents database modifications during backup
and migration.

#### Step 2 — Open the repository

Open the original Team-2 repository in VS Code.

Open a terminal from the repository root.

#### Step 3 — Check Git status

```bash
git status
```

If unfinished changes exist, preserve them by committing
or safely stashing the relevant changes before proceeding.

Do not commit local database files, database backups,
environment files, or generated dependencies.

#### Step 4 — Switch to the shared branch

```bash
git switch feature/live-parking-availability
```

#### Step 5 — Pull the latest Sprint 3 implementation

```bash
git pull --ff-only origin feature/live-parking-availability
```

These instructions assume that the shared branch contains
the parking spot identity correction and the completed
implementations of Issues #41, #42, and #43.

If Git reports conflicting local changes or divergent
branch history, resolve those issues before continuing.

Team members working on individual feature branches
should incorporate the latest shared branch changes
into their feature branches.

#### Step 6 — Verify environment configuration

The application uses the `.env` file located in the
repository root.

If the `.env` file does not already exist, create it
using the provided configuration template.

From the repository root:

```bash
cp -n .env.example .env
```

The default database configuration is:

```dotenv
DB_PATH=./database/smartpark.db
```

Do not overwrite an existing `.env` file containing
a valid custom configuration.

The `.env` file must remain local and must not be
committed to GitHub.

Additional environment configuration details are
provided in Section 7.

#### Step 7 — Enter the v2 directory

```bash
cd v2
```

Unless otherwise specified, the remaining database
commands in Section 3 are executed from this directory.

#### Step 8 — Activate the Python virtual environment

Activate the existing Python virtual environment
previously used to run SmartPark during Sprint 2.

For macOS or Linux, if the virtual environment is
located in `v2/.venv`:

```bash
source .venv/bin/activate
```

If the virtual environment is located in the
repository root instead:

```bash
source ../.venv/bin/activate
```

Use only the activation command corresponding to the
actual location of the existing virtual environment.

For a fresh installation, create a virtual environment
if one does not already exist.

Python 3.12 was used during development and testing.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

For Windows PowerShell, activate a virtual environment
located in the current directory using:

```powershell
.\.venv\Scripts\Activate.ps1
```

Use the actual location of the virtual environment
if it is stored elsewhere.

#### Step 9 — Install backend dependencies

With the virtual environment activated, install or
update the backend dependencies.

```bash
python -m pip install -r backend/requirements.txt
```

#### Step 10 — Verify the configured database location

```bash
python -c "import sys; sys.path.insert(0, 'backend'); from config import DATABASE_PATH; print(DATABASE_PATH)"
```

The default database location should end with:

```text
Team-2/v2/database/smartpark.db
```

Verify that the SQLite command-line utility is available:

```bash
sqlite3 --version
```

The remaining database commands assume the default
database location and use macOS/Linux shell syntax.

If using a custom `DB_PATH`, substitute the actual
database location in the backup and verification
commands.

An exported `DB_PATH` environment variable may override
the configuration stored in `.env`.

Ensure that the database being inspected, backed up,
and migrated is the same database used by Flask.

### 3.4 Identify the Current Database Version

Check whether an existing database is present:

```bash
ls -lh database/
```

If no database exists at the configured location,
proceed directly to Path C in Section 3.7.

If an existing database is present, inspect its tables:

```bash
sqlite3 -readonly database/smartpark.db ".tables"
```

Inspect the parking spot primary key:

```bash
sqlite3 -readonly database/smartpark.db "PRAGMA table_info(parking_spots);"
```

The final column of the output represents the primary
key position.

For the original Sprint 2 database:

- `spot_id` has primary key position 1.
- `deck_id` has primary key position 0.

For the corrected Sprint 3 database:

- `spot_id` has primary key position 1.
- `deck_id` has primary key position 2.

Check the number of existing parking spot records:

```bash
sqlite3 -readonly database/smartpark.db "SELECT COUNT(*) FROM parking_spots;"
```

The original Sprint 2 database may contain only
16 parking spot records.

The corrected database should contain all 96 parking
spot records from the supplied CSV fixtures.

The primary key structure, rather than the record
count alone, determines the required upgrade procedure.

Inspect the parking session table and its indexes:

```bash
sqlite3 -readonly database/smartpark.db ".schema parking_sessions"
```

Select the appropriate procedure below.

| Current Database Condition | Required Procedure |
|---|---|
| Original Sprint 2 database with the old primary key | Path A — Section 3.5 |
| Composite primary key correction completed, but no parking session table | Path B — Section 3.6 |
| Issue #41 completed, but Issue #43 index is missing | Path B — Section 3.6 |
| Issues #41 and #42 completed, but Issue #43 index is missing | Path B — Section 3.6 |
| All Sprint 3 database updates already completed | Proceed to Section 3.8 for verification |
| No existing database | Path C — Section 3.7 |

If an unexpected database structure is encountered,
investigate it before proceeding.

Only one of the following upgrade paths is required.

### 3.5 Path A — Upgrade Directly from Sprint 2

This procedure is intended for instructors, teaching
assistants, and team members who previously completed
the Sprint 2 database setup but have not applied the
Sprint 3 parking spot identity correction.

This procedure applies all Sprint 3 database schema
updates at once.

The original parking spot primary key cannot be
corrected simply by running the initialization script
against the existing database.

Therefore, the original database must be preserved
before initializing a replacement database with
the corrected schema.

#### Step A1 — Back up the original database

Ensure that the Flask backend and occupancy simulator
are stopped.

From the `v2` directory:

```bash
sqlite3 database/smartpark.db ".backup 'database/smartpark.before-sprint3.db'"
```

If the backup filename already exists, choose a
different filename before running the command.

Verify the backup:

```bash
sqlite3 -readonly database/smartpark.before-sprint3.db "PRAGMA integrity_check;"
```

Expected output:

```text
ok
```

Do not proceed if the backup fails.

#### Step A2 — Move the original database

```bash
mv -n database/smartpark.db database/smartpark.legacy-sprint2.db
```

Verify the database directory:

```bash
ls -lh database/
```

Confirm that:

- `smartpark.before-sprint3.db` exists.
- `smartpark.legacy-sprint2.db` exists.
- `smartpark.db` is no longer present.

If the destination filename already exists, choose
a different filename before proceeding.

If SQLite `-wal`, `-shm`, or `-journal` files remain
at the original database location, investigate them
before initializing a replacement database.

#### Step A3 — Initialize the corrected database

```bash
python backend/init_db.py
```

Expected output includes:

```text
SmartPark database initialized successfully!
Parking decks imported: 6
Parking spots imported: 96
```

The updated initializer creates:

- The `parking_decks` table.
- The corrected `parking_spots` table.
- The `parking_sessions` table.
- The composite parking spot primary key.
- The composite parking session foreign key.
- The partial unique index preventing conflicting
  active parking sessions.

The initializer imports the parking deck and parking
spot CSV fixtures.

A separate execution of `migrate_sessions.py` is
not required because the updated SQLAlchemy models
create the complete Sprint 3 schema during fresh
database initialization.

#### Step A4 — Continue to verification

Proceed directly to Section 3.8.

Do not repeat Path B or Path C.

#### Important Notes

This procedure is a backup-and-rebuild process rather
than an in-place migration of historical records.

The original Sprint 2 database remains preserved
in the backup files.

The replacement database is populated using the
original CSV fixtures.

Therefore:

- Existing simulated occupancy values are reset
  to the original CSV values.
- All 96 intended parking spot records are created.
- The new parking session table initially contains
  zero records.
- Any previous custom records remain in the backup
  and are not automatically transferred into the
  replacement database.

The original database is not permanently deleted.

### 3.6 Path B — Upgrade an Existing Corrected Database

This procedure is intended for team members who have
already completed the parking spot identity correction.

It applies to databases that:

- Have the corrected composite primary key but
  do not yet contain the parking session table.
- Already contain the parking session table
  introduced in Issue #41.
- Have completed Issues #41 and #42 but have not
  applied the Issue #43 database index.

Unlike Path A, this procedure preserves existing
parking deck, parking spot, and parking session records
in the working database.

#### Step B1 — Back up the existing database

Ensure that the backend and occupancy simulator
are stopped.

```bash
sqlite3 database/smartpark.db ".backup 'database/smartpark.before-session-index.db'"
```

If the backup filename already exists, choose a
different filename before running the command.

Verify the backup:

```bash
sqlite3 -readonly database/smartpark.before-session-index.db "PRAGMA integrity_check;"
```

Expected output:

```text
ok
```

Do not proceed if the backup fails.

#### Step B2 — Check for conflicting active sessions

Check whether the parking session table exists:

```bash
sqlite3 -readonly database/smartpark.db ".tables"
```

If `parking_sessions` does not exist, skip the following
query and proceed directly to Step B3.

If the table exists, run:

```bash
sqlite3 -readonly -header -column database/smartpark.db "
SELECT spot_id, deck_id, COUNT(*) AS active_sessions
FROM parking_sessions
WHERE ended_at IS NULL
GROUP BY spot_id, deck_id
HAVING COUNT(*) > 1;
"
```

Expected result: No output.

An empty result indicates that no parking space
currently has multiple active parking sessions.

If conflicting active sessions exist, investigate
the records before proceeding.

Do not automatically delete or end existing parking
sessions merely to force the migration to succeed.

The unique index cannot be created while conflicting
active records exist.

#### Step B3 — Run the updated migration script

```bash
python backend/migrate_sessions.py
```

Expected output:

```text
Parking sessions table and indexes are ready.
```

The updated migration script:

- Creates the `parking_sessions` table if it does
  not already exist.
- Creates the required indexes if they do not
  already exist.
- Preserves existing parking deck records.
- Preserves existing parking spot records.
- Preserves existing parking session records.
- Does not reimport the CSV fixtures.
- Does not reset existing occupancy values.

The migration can be repeated on a database with
the expected corrected schema.

The migration does not repair the original Sprint 2
parking spot primary key.

Do not run `init_db.py` solely to apply the parking
session migration or Issue #43 index to an existing
corrected database.

Doing so may reset existing occupancy values and
may not create missing indexes on existing tables.

#### Step B4 — Continue to verification

Proceed directly to Section 3.8.

Do not repeat Path A or Path C.

### 3.7 Path C — Fresh Database Installation

Use this procedure if no existing SQLite database
is present at the configured database location.

From the `v2` directory, with the Python virtual
environment activated:

```bash
python backend/init_db.py
```

Expected output includes:

```text
SmartPark database initialized successfully!
Parking decks imported: 6
Parking spots imported: 96
```

The initializer uses SQLAlchemy models and the
configured `DATABASE_PATH`.

It creates the complete Sprint 3 database structure
and imports the CSV fixtures using SQLite upserts.

The resulting database includes:

- Parking deck storage.
- Corrected parking spot storage.
- Persistent parking session storage.
- Composite primary and foreign keys.
- The partial unique index preventing conflicting
  active parking sessions.

A separate parking session migration is not required
when initializing a fresh database using the
updated models.

Proceed to Section 3.8.

### 3.8 Verify the Final Sprint 3 Database

The following verification steps apply to all
installation and upgrade paths.

#### Step 1 — Verify the database tables

```bash
sqlite3 -readonly database/smartpark.db ".tables"
```

Expected output:

```text
parking_decks  parking_sessions  parking_spots
```

#### Step 2 — Verify the corrected parking spot primary key

```bash
sqlite3 -readonly database/smartpark.db "PRAGMA table_info(parking_spots);"
```

Confirm that:

- `spot_id` has primary key position 1.
- `deck_id` has primary key position 2.

#### Step 3 — Verify the parking session schema

```bash
sqlite3 -readonly database/smartpark.db ".schema parking_sessions"
```

The expected schema includes:

```sql
CREATE TABLE parking_sessions (
    session_id INTEGER NOT NULL,
    spot_id TEXT NOT NULL,
    deck_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    PRIMARY KEY (session_id),
    FOREIGN KEY(spot_id, deck_id)
        REFERENCES parking_spots (spot_id, deck_id)
);
```

#### Step 4 — Verify the Issue #43 unique index

The output from the previous command should also
contain the following index:

```sql
CREATE UNIQUE INDEX uq_active_parking_session
ON parking_sessions (spot_id, deck_id)
WHERE ended_at IS NULL;
```

SQLite may display the index on a single line.

This index confirms that database-level protection
against conflicting active parking assignments
has been installed.

#### Step 5 — Verify the number of records

```bash
sqlite3 -readonly database/smartpark.db "
SELECT COUNT(*) FROM parking_decks;
SELECT COUNT(*) FROM parking_spots;
SELECT COUNT(*) FROM parking_sessions;
"
```

For a fresh or rebuilt database, the expected
output is:

```text
6
96
0
```

This confirms:

- Six parking deck records.
- All 96 sample parking spot records.
- A new, empty parking session table.

For an existing database upgraded using Path B,
the parking session count may be greater than zero.

Existing parking session records should remain
unchanged during migration.

#### Step 6 — Verify database integrity

```bash
sqlite3 -readonly database/smartpark.db "
PRAGMA integrity_check;
PRAGMA foreign_key_check;
"
```

Expected output:

```text
ok
```

No foreign key violations should be returned.

#### Step 7 — Verify that no conflicting active sessions exist

```bash
sqlite3 -readonly database/smartpark.db "
SELECT spot_id, deck_id, COUNT(*) AS active_sessions
FROM parking_sessions
WHERE ended_at IS NULL
GROUP BY spot_id, deck_id
HAVING COUNT(*) > 1;
"
```

Expected result: No output.

This confirms that no parking space contains multiple
active parking sessions.

#### Optional — Verify existing parking data preservation

For databases upgraded using Path B, the original
parking deck and parking spot records can be compared
against the pre-migration backup.

```bash
diff \
<(sqlite3 -readonly database/smartpark.before-session-index.db ".dump parking_decks parking_spots") \
<(sqlite3 -readonly database/smartpark.db ".dump parking_decks parking_spots")
```

Expected result: No output.

If the backup already contained the `parking_sessions`
table, existing session records can also be compared:

```bash
diff \
<(sqlite3 -readonly database/smartpark.before-session-index.db ".dump parking_decks parking_spots parking_sessions" | grep -v '^CREATE UNIQUE INDEX uq_active_parking_session') \
<(sqlite3 -readonly database/smartpark.db ".dump parking_decks parking_spots parking_sessions" | grep -v '^CREATE UNIQUE INDEX uq_active_parking_session')
```

Expected result: No output.

These comparisons should be performed while the backend
and occupancy simulator remain stopped.

Use the actual backup filename if a different filename
was selected during the backup procedure.

If any verification fails, investigate the database
and preserved backup before starting the application.

### 3.9 Start and Verify the Application

#### Start the backend

From the `v2` directory, with the Python virtual
environment activated:

```bash
python backend/app.py
```

The backend runs at http://127.0.0.1:5000.

Keep this terminal running.

If port 5000 is already in use, identify whether
another SmartPark backend instance is running.

Do not terminate unrelated operating system processes.

#### Verify backend connectivity

Open a separate terminal.

```bash
curl -i http://127.0.0.1:5000/api/health
```

Expected HTTP status:

```text
200 OK
```

Expected JSON response:

```json
{
  "database": "connected",
  "message": "SmartPark API is running!",
  "status": "healthy"
}
```

#### Verify parking deck records

```bash
curl -i http://127.0.0.1:5000/api/decks
```

The endpoint should return six parking deck records.

#### Verify parking spot records

```bash
curl -i http://127.0.0.1:5000/api/spots
```

The endpoint should return all 96 sample parking
spot records.

The health endpoint alone does not independently
verify the parking session table.

Therefore, the schema verification and parking spot
endpoint checks are also required.

#### Start the frontend

Open a separate terminal from the repository root.

```bash
cd v2
npm install
npm run dev
```

Open the URL displayed by Vite, normally:

```text
http://localhost:5173
```

The React availability hooks request parking data through
the Flask API.

Flask CORS allows the Vite origins
`http://127.0.0.1:5173` and `http://localhost:5173`.

Verify that the application loads and displays
parking deck and individual parking spot availability.

Browser-level tap-in and tap-out verification requires
the corresponding frontend integration to be present
in the checked-out source code.

The backend parking session endpoints can be
independently tested using the instructions in
Sections 10 and 11.

The occupancy simulator may be restarted after
database verification if required.

From the `v2` directory, with the Python virtual
environment activated:

```bash
python backend/simulate_occupancy.py --loop --interval 30 --spots
```

This runs the simulated occupancy updates every
30 seconds, including individual parking spot updates.

The occupancy simulator is optional for database
initialization and schema verification.

### 3.10 Database Upgrade Completion

After completing the appropriate upgrade path and
verification steps, the database contains all required
Sprint 3 database improvements.

| Verification | Expected Final State |
|---|---|
| Parking deck records | 6 |
| Parking spot records | 96 |
| Parking spot identity | Composite primary key using spot_id and deck_id |
| Persistent parking sessions | parking_sessions table exists |
| Parking session relationship | Composite foreign key exists |
| Conflicting assignment prevention | uq_active_parking_session partial unique index exists |
| Database integrity | No integrity or foreign key violations |
| Database connectivity | Flask API health check successful |

The original Sprint 2 database setup and all intermediate
Sprint 3 database updates are covered by these instructions.

Local SQLite databases, database backups, and `.env`
files must not be committed to GitHub.

## 4. Database Connectivity Verification

The following API endpoints can be used to verify
backend and database connectivity:

| Endpoint | Purpose |
|---|---|
| /api/health | Verify backend status |
| /api/decks | Retrieve parking deck records |
| /api/spots | Retrieve individual parking spot records |

`GET /api/decks` queries `ParkingDeck` rows through
SQLAlchemy, ordered by `id`, and returns JSON used by
the React availability hook.

The hook maps the response fields into the existing
deck view model.

`GET /api/spots` separately queries individual spaces
and combines existing occupancy information with active
parking sessions, as documented in Section 10.

The database is initially seeded from demo CSV data.

During Sprint 3, occupancy simulation was centralized
in the backend. The frontend retrieves parking deck
and individual parking spot availability through Flask
API requests and periodically refreshes the displayed data.

The occupancy data remains simulated and does not
represent a live physical parking sensor feed.

## 5. Team Database Verification

| Team Member | Connection Test | Result |
|---|---|---|
| jayasmitadatta | Flask backend startup and API health check | Pass |
| jayasmitadatta | Retrieve parking deck records | Pass |
| jayasmitadatta | Retrieve parking spot records | Pass |
| jayasmitadatta | Verify .env is ignored and untracked | Pass |
| raequan-shadow | Local database verification | Pass |
| ChinnyIgwuilo | Local database verification | Pending confirmation |
| sanskritithapak5-code | Local database verification | Pending confirmation |
| KrishKPs | Local database verification | Pass |

These results reflect the previously documented
individual database verification activities.

They do not independently confirm that every team
member has completed the latest Sprint 3 database
migration.

## 6. Database Security Verification

### Security Measures Implemented

- Updated the root `.gitignore` to protect environment
  files, private keys, and local SQLite database files.
- Added ignore rules for Python virtual environments,
  generated files, and frontend dependencies.
- Maintained a local `.env` file for database configuration.
- Updated `.env.example` with a safe SQLite database
  configuration template.
- Kept database initialization scripts available so each
  team member can reproduce the database locally.

### Security Verification Results

| Verification Command | Result |
|---|---|
| `git status` | Repository status inspected |
| `git check-ignore -v .env` | Successfully ignored |
| `git ls-files .env` | No output — file is not tracked |
| `git check-ignore -v .env.local .env.development test.pem test.key` | Security rules successfully verified |
| `git diff --cached --name-only` | Only intended files staged |
| `git show 1459d42` | Security commit inspected |

### Database Credential Protection

SmartPark uses Flask and SQLite. SQLite does not require
a database username or password for our local
implementation.

The database path is configured through the `DB_PATH`
environment variable.

The `.env.example` file is shared with the team, while
the actual `.env` file remains local.

### GitHub Commit

- Commit ID: `1459d42`
- Commit message: Strengthen database security and protect sensitive configuration files
- Status: Successfully pushed to GitHub

## 7. Environment Configuration

The application uses python-dotenv to load database
configuration from the `.env` file in the repository root.

The shared `backend/config.py` module provides a consistent
database path for `app.py`, `init_db.py`, and the
parking-session migration script.

Each team member should copy `.env.example` to `.env`
if a local configuration file does not already exist.

The default configuration is:

```dotenv
DB_PATH=./database/smartpark.db
```

Relative database paths are resolved from the `v2` folder.

The `.env` file is ignored by Git and must not be committed.

### Temporary Database Configuration for Testing

The database path can be temporarily overridden using
the `DB_PATH` environment variable.

For example, from the `v2` directory:

```bash
DB_PATH=/tmp/smartpark_test.db python backend/app.py
```

This allows independent testing against a separate
SQLite database without modifying the existing `.env`
configuration.

The temporary database must already exist and contain
the required schema before starting the Flask backend.

This configuration approach was used during the
independent testing of Issues #42 and #43.

## 8. Related Configuration Files

- [.gitignore](../.gitignore)
- [.env.example](../.env.example)

## 9. Parking Session Database Migration (Sprint 3)

Related GitHub Issue: #41 — Implement persistent SQLite
storage for parking sessions.

### Purpose

The `parking_sessions` table provides persistent storage
for parking-session information, supporting the development
of backend parking-session verification.

Previously, tap-in and tap-out information was maintained
in local React state rather than persistent database storage.

### Database Schema

The new `ParkingSession` model is defined in
`v2/backend/models.py`.

| Column | Data Type | Purpose |
|---|---|---|
| session_id | INTEGER | Primary key identifying each session |
| spot_id | TEXT | Selected parking spot identifier |
| deck_id | TEXT | Selected parking deck identifier |
| started_at | TEXT | Parking session start time |
| ended_at | TEXT | Parking session end time; nullable |

The combination of `spot_id` and `deck_id` forms a
composite foreign key referencing the `parking_spots` table.

This ensures that each parking session references a valid
parking spot within the correct deck when foreign key
enforcement is enabled.

An active session is represented by a NULL `ended_at` value.
A completed session contains an end timestamp.

### Update an Existing Database

Before running the migration, ensure that the existing
database uses the corrected composite primary key
(`spot_id`, `deck_id`) in the `parking_spots` table.

The migration does not repair older parking-spot schemas.

For an original Sprint 2 database that has not received
the parking spot identity correction, follow Path A
in Section 3.5.

For an existing database with the corrected composite
primary key, follow Path B in Section 3.6.

Stop the backend and any running occupancy simulator
before performing the database backup and migration.

From the repository root:

```bash
cd v2
```

For the default database location, create a backup:

```bash
sqlite3 database/smartpark.db ".backup 'database/smartpark.before-sessions.db'"
```

If using a custom `DB_PATH`, back up the configured
database instead. Use a different backup filename if
a previous backup already exists.

The backup and existing active-session conflict checks
documented in Section 3.6 should be completed before
running the migration.

Run the migration:

```bash
python backend/migrate_sessions.py
```

When Issue #41 was originally implemented, the
migration returned:

```text
Parking sessions table is ready.
```

During Issue #43, the migration script was extended
to create missing parking session indexes.

The current expected output is:

```text
Parking sessions table and indexes are ready.
```

The original migration used the existing SQLAlchemy
database connection and created only the
`parking_sessions` table.

The updated migration creates the table and required
indexes if they do not already exist.

It does not reimport the CSV fixtures or overwrite existing
parking deck, parking spot, or parking session records.

The script checks whether the table and indexes already
exist before attempting to create them.

### Verify the Migration

For the default database location, run:

```bash
sqlite3 database/smartpark.db ".tables"
```

Expected tables:

```text
parking_decks  parking_sessions  parking_spots
```

To inspect the session table structure:

```bash
sqlite3 database/smartpark.db ".schema parking_sessions"
```

The final Sprint 3 schema should contain the composite
foreign key and the partial unique index introduced
in Issue #43.

The complete verification procedure is documented
in Section 3.8.

### Fresh Database Installations

For fresh installations, the existing `init_db.py` script
creates all three tables through SQLAlchemy metadata.

The updated models also create the partial unique
index introduced in Issue #43.

A separate session migration is not required when
initializing a new database using the updated models.

### Manual Testing Results

| Test | Expected Result | Result |
|---|---|---|
| Session table creation | New table exists in SQLite | Pass |
| Existing deck preservation | All 6 deck records retained | Pass |
| Existing spot preservation | All 96 spot records retained | Pass |
| Before-and-after data comparison | Existing parking tables remain identical | Pass |
| Session storage | Valid session successfully inserted | Pass |
| Session retrieval | Stored session successfully retrieved | Pass |
| Foreign key validation | Invalid parking spot rejected | Pass |

Session insertion, retrieval, and foreign key validation
were performed using a separate temporary test database
to avoid introducing test records into the working database.

### Engineering Decision

A separate migration script was introduced because the
existing initialization script performs CSV upserts that
may reset current occupancy values.

Creating only the new session table preserves existing
parking data while extending the database schema.

Issue #43 extends this approach by creating the required
partial unique index without reseeding existing
parking data.

### Implementation Scope

Issue #41 establishes persistent parking-session storage.

Backend API endpoints, availability verification, and
parking-session management are implemented under Issue #42
and documented in Section 10.

Prevention of conflicting active parking-space assignments
is addressed in Issue #43 and documented in Section 11.

Frontend tap-in and tap-out integration and automated
integration testing are separate implementation tasks.

### GitHub Implementation Reference

- Issue: #41
- Commit: `771e634`
- Commit message: Implement persistent parking session storage (#41)
- Pull Request: #51

### AI Assistance

ChatGPT was used to assist with database schema design,
composite foreign key implementation, migration planning,
manual testing procedures, and documentation.

The implementation was reviewed and manually validated
against the existing SmartPark database.

## 10. Parking Session API and Availability Verification (Sprint 3)

Related GitHub Issue: #42 — Implement Flask endpoints to validate
parking-space availability and create/retrieve persistent sessions.

### Purpose

Building on the persistent storage introduced in Issue #41,
the Flask backend now provides endpoints to create, retrieve,
and end parking sessions.

Previously, the frontend maintained parking-session information
through local React state. This meant that session information
was not persistently managed or independently verified by
the backend.

The new implementation moves parking-session validation and
storage into the backend, reducing reliance on frontend-only
availability checks.

### Implementation File

The parking-session endpoints and updated parking-spot
availability logic are implemented in:

`v2/backend/app.py`

The implementation uses the existing SQLAlchemy database
connection and the `ParkingSession` model introduced in
Issue #41.

No additional database tables or schema changes were
required for Issue #42.

### API Endpoints

| Method | Endpoint | Purpose | Success Response |
|---|---|---|---|
| POST | `/api/sessions` | Validate availability and create a parking session | 201 Created |
| GET | `/api/sessions/<session_id>` | Retrieve an existing parking session | 200 OK |
| PATCH | `/api/sessions/<session_id>/end` | End an active parking session | 200 OK |
| GET | `/api/spots` | Retrieve session-aware parking spot availability | 200 OK |

### Parking Session Creation

The `POST /api/sessions` endpoint accepts a JSON request
containing the selected parking spot and parking deck.

Example request body:

```json
{
  "spot_id": "1A-02",
  "deck_id": "D01"
}
```

Before creating a parking session, the backend:

1. Verifies that the request contains a valid JSON object.
2. Validates that `spot_id` and `deck_id` are non-empty strings.
3. Checks whether the selected parking spot exists within
   the specified parking deck.
4. Checks whether the parking spot is already occupied.
5. Checks whether an active parking session already exists
   for the selected spot and deck.
6. Creates a parking-session record if all validation
   checks pass.
7. Commits the new record to SQLite.
8. Returns the stored session information with HTTP
   status 201 Created.

Both `spot_id` and `deck_id` are required because parking
spot labels can repeat across different parking decks.

The backend generates the session ID and start timestamp.
Timestamps generated by the API are stored in ISO 8601
format using UTC.

A newly created session contains a NULL `ended_at` value,
indicating that the session is active.

Example successful response:

```json
{
  "session_id": 1,
  "spot_id": "1A-02",
  "deck_id": "D01",
  "started_at": "2026-11-28T21:10:47.471677+00:00",
  "ended_at": null
}
```

Issue #43 subsequently extended the database insertion
and commit logic to handle conflicting active parking
assignments.

### Parking Session Retrieval

The `GET /api/sessions/<session_id>` endpoint retrieves
a previously stored parking session using its integer
session ID.

The endpoint returns the session ID, parking spot ID,
parking deck ID, start timestamp, and end timestamp.

If the requested session exists, the backend returns
HTTP status 200 OK.

If the requested numeric session ID does not exist,
the backend returns HTTP status 404 Not Found with
a controlled JSON error response.

The retrieval endpoint does not modify the stored record.

### Parking Session Ending

The `PATCH /api/sessions/<session_id>/end` endpoint
supports the existing simulated tap-out workflow.

Although session ending is not explicitly listed in the
acceptance criteria for Issue #42, it was implemented
to support the complete parking-session lifecycle.

The endpoint does not require a request body.

Before ending a session, the backend verifies that:

- The requested parking session exists.
- The parking session has not already ended.

If both conditions are satisfied, the backend generates
an ending timestamp and commits the updated record
to SQLite.

A successful request returns HTTP status 200 OK
and the updated parking-session information.

Repeated requests to end an already completed session
return HTTP status 409 Conflict.

Completed sessions are retained in the database rather
than deleted. This preserves parking-session history
and allows a parking spot to be assigned again when
it is available.

### Request Validation and Controlled HTTP Responses

| HTTP Status | Condition |
|---|---|
| 200 OK | Session successfully retrieved or ended |
| 201 Created | New parking session successfully created |
| 400 Bad Request | Invalid JSON body, missing required fields, blank identifiers, or incorrect field types |
| 404 Not Found | Parking spot or requested numeric parking session does not exist |
| 409 Conflict | Parking spot is occupied, an active session already exists, or the requested session has already ended |
| 503 Service Unavailable | SQLAlchemy database error handled by the existing API error handler |

The existing SQLAlchemy error handler remains in place
to provide controlled responses when database operations
fail.

A database failure was not deliberately induced during
the Issue #42 manual testing.

Issue #43 subsequently introduced controlled HTTP 409
handling for the relevant database uniqueness violation.

### Session-Aware Parking Spot Availability

During manual integration testing, an availability
inconsistency was identified between the new parking-session
functionality and the existing parking-spot endpoint.

The original `GET /api/spots` endpoint only considered
the `occupied` value stored in the `parking_spots` table.

As a result, a parking spot could have an active parking
session while the availability endpoint continued to
report that spot as available.

This could cause the frontend to display a spot as
available even though the session creation endpoint
would reject another parking request.

The `get_spots()` function was updated to consider both:

- Existing parking-spot occupancy information.
- Active parking sessions stored in `parking_sessions`.

A parking spot is reported as occupied if either condition
indicates that the spot is unavailable.

| Existing Occupancy | Active Session | API Occupied Value |
|---|---|---|
| 0 | No | 0 |
| 1 | No | 1 |
| 0 | Yes | 1 |
| 1 | Yes | 1 |

Active sessions are identified using the combination
of `spot_id` and `deck_id`.

This prevents a parking session in one deck from
incorrectly affecting a parking spot with the same
identifier in another deck.

The updated implementation preserves the existing
integer occupancy response format.

It does not overwrite the original occupancy values
or modify the occupancy simulator.

When a parking session ends, the spot becomes available
again only if the underlying parking occupancy data
also indicates that the spot is unoccupied.

Deck-level occupancy totals are not recalculated by
the session creation or ending endpoints.

### Independent Manual Testing Environment

Manual testing was performed on November 28, 2026,
using a separate temporary SQLite database.

The purpose of using a temporary database was to
avoid introducing test parking sessions into the
working SmartPark database.

Before testing, the existing database was copied
using the SQLite backup command.

From the repository root, with the Python virtual
environment activated and the normal backend stopped:

```bash
cd v2
sqlite3 database/smartpark.db ".backup '/tmp/smartpark_issue42_test.db'"
```

The temporary database was verified to contain:

```text
parking_decks
parking_sessions
parking_spots
```

The backend was then started using the temporary
database path:

```bash
DB_PATH=/tmp/smartpark_issue42_test.db python backend/app.py
```

The database configuration override was verified before
starting the test backend.

This approach allowed the backend to use the temporary
database without modifying the existing `.env` file.

All manual API requests were executed from a separate
terminal while the Flask backend was running.

When repeating these tests, use a fresh temporary
database filename and ensure that the source database
already contains the migrated parking-session table.

For testing against the final Sprint 3 implementation,
the temporary database must also contain the partial
unique index introduced in Issue #43.

### Manual API Testing Commands

The following commands demonstrate how the parking-session
endpoints can be independently tested.

Select an unoccupied parking spot that does not already
have an active session before running the creation test.

Replace the example session ID with the actual ID returned
by the creation endpoint when necessary.

#### Create a parking session

```bash
curl -i -X POST http://127.0.0.1:5000/api/sessions \
  -H "Content-Type: application/json" \
  -d '{"spot_id":"1A-02","deck_id":"D01"}'
```

#### Retrieve a parking session

```bash
curl -i http://127.0.0.1:5000/api/sessions/1
```

#### End a parking session

```bash
curl -i -X PATCH http://127.0.0.1:5000/api/sessions/1/end
```

#### Retrieve parking spot availability

```bash
curl -i "http://127.0.0.1:5000/api/spots?deckId=D01"
```

#### Verify persistent parking-session records

```bash
sqlite3 -header -column /tmp/smartpark_issue42_test.db "SELECT * FROM parking_sessions;"
```

#### Verify backend health

```bash
curl -i http://127.0.0.1:5000/api/health
```

After completing temporary database testing, stop the
test backend using Ctrl+C before restarting the normal
backend with its usual database configuration.

### Manual Testing Results

| Test | Observed Result | Status |
|---|---|---|
| Create valid parking session | Session 1 created and stored in SQLite | Pass |
| Repeat creation for a spot with an active session | 409 Conflict | Pass |
| Request nonexistent parking spot | 404 Not Found | Pass |
| Request occupied parking spot | 409 Conflict | Pass |
| Submit request with missing deck_id | 400 Bad Request | Pass |
| Submit numeric spot_id | 400 Bad Request | Pass |
| Submit malformed JSON | 400 Bad Request | Pass |
| Verify database after rejected requests | Only the original valid session remained | Pass |
| Retrieve existing parking session | 200 OK with matching stored information | Pass |
| Retrieve nonexistent parking session | 404 Not Found | Pass |
| End active parking session | 200 OK with ending timestamp | Pass |
| Repeat session ending request | 409 Conflict | Pass |
| End nonexistent parking session | 404 Not Found | Pass |
| Verify ending timestamp persistence | Original ending timestamp preserved in SQLite | Pass |
| Reassign released parking spot | 201 Created with new session ID 2 | Pass |
| Verify parking-session history | Completed session 1 and active session 2 retained | Pass |
| Verify availability before integration fix | Active parking spot incorrectly returned occupied: 0 | Integration gap identified |
| Verify availability after integration fix | Active parking spot returned occupied: 1 | Pass |
| Verify availability after tap-out | Released unoccupied spot returned occupied: 0 | Pass |
| Verify existing occupied parking spot | Existing occupied spot continued to return occupied: 1 | Pass |
| Verify existing deck endpoint | Six parking decks returned | Pass |
| Verify existing parking spot endpoint | All 96 parking spots returned | Pass |
| Verify backend health | 200 OK with database connected | Pass |
| Final Python syntax verification | No syntax errors detected | Pass |

### Parking Session Lifecycle Verification

Parking spot `1A-02` in deck `D01` was used to verify
session creation, retrieval, ending, and reassignment.

The first parking session was successfully created
and stored in SQLite.

After ending the first session, the same parking spot
was successfully assigned again using a new session ID.

Both records remained in the database, confirming
that completed parking sessions are preserved.

The availability endpoint was also verified to report
the selected parking spot as occupied while an active
session existed and available again after the session
ended, provided the underlying occupancy value was zero.

Parking spot `1A-01` in deck `D01` was used to verify
that existing occupied parking spots continued to be
reported as occupied.

### Regression Testing

Regression testing was performed to ensure that the
new parking-session implementation did not disrupt
existing backend functionality.

The following results were verified:

- All six parking deck records remained accessible.
- All 96 parking spot records remained accessible.
- Existing occupied parking spots continued to be
  reported as occupied.
- The Main Deck retained its expected capacity and
  occupancy information.
- The existing backend health endpoint returned
  HTTP status 200 OK.
- The database connection remained operational.

The Main Deck returned the following values:

| Field | Observed Value |
|---|---|
| Deck ID | D01 |
| Total Capacity | 300 |
| Occupied Spaces | 45 |
| Available Spaces | 255 |
| Occupancy | 15% |

After removing unused code, the final implementation
was checked using:

```bash
python -m py_compile v2/backend/app.py
```

The command completed without errors.

The runtime regression checks were performed before
the final removal of inactive code. The syntax check
was performed after that cleanup.

These results represent independent manual API and
SQLite testing. They do not represent automated
integration test-suite results.

### Engineering Decisions

#### Backend Availability Validation

Parking availability is independently verified by
the Flask backend rather than relying exclusively
on frontend state.

This ensures that ordinary invalid requests and
requests for unavailable parking spaces are rejected
before a new parking-session record is created.

#### Composite Parking Spot Identification

Both `spot_id` and `deck_id` are used when validating
parking spots and checking active parking sessions.

This preserves the corrected parking-spot identification
structure and prevents cross-deck identification errors.

#### Persistent Parking Session History

Completed parking sessions are retained in SQLite
instead of being deleted during tap-out.

This preserves historical parking-session information
and supports future session retrieval.

#### Session Ending Endpoint

A PATCH endpoint was introduced to support the
existing simulated tap-out functionality.

This allows parking sessions to transition from active
to completed while preserving their original records.

#### Session-Aware Availability

The availability endpoint combines existing occupancy
information with active parking-session information.

This approach was selected instead of directly
overwriting parking-spot occupancy values because
the existing occupancy simulator independently
manages those values.

Separating session state from simulated occupancy
reduces interference between the two backend features.

#### Temporary Database Testing

A separate SQLite database was used to independently
verify the new endpoints without adding test records
to the working SmartPark database.

### Acceptance Criteria Verification

| Issue #42 Acceptance Criterion | Implementation and Verification |
|---|---|
| Implement session creation and retrieval endpoints | POST and GET endpoints implemented and manually tested |
| Validate required request fields and spot identifiers | Required fields, field types, malformed JSON, and nonexistent identifiers checked |
| Reject nonexistent or unavailable spots | Controlled 404 and 409 responses verified |
| Persist valid sessions and return controlled HTTP responses | Session records and timestamps verified directly in SQLite |
| Independently test implemented endpoints | Manual API and database tests performed using a temporary SQLite database |

The implementation also includes session ending and
session-aware parking-spot availability to support
the existing parking workflow.

### Implementation Scope and Remaining Limitations

Issue #42 implements and manually verifies:

- Parking-session creation.
- Parking-session retrieval.
- Backend request validation.
- Parking-spot availability verification.
- Persistent parking-session storage.
- Controlled HTTP error responses.
- Parking-session ending.
- Session-aware parking-spot availability.
- Existing backend functionality regression checks.

At the completion of Issue #42, the implementation
checked for existing active parking sessions before
creating new sessions.

However, this application-level check alone did not
provide an atomic database-backed guarantee against
simultaneous parking requests.

Database-backed conflict prevention, transaction
handling, and overlapping-request testing were
subsequently implemented under Issue #43.

The implementation and verification of this safeguard
are documented in Section 11.

The current prototype does not authenticate users
or verify ownership of individual parking sessions.
Session retrieval and ending use numeric session IDs.

The creation endpoint validates individual parking-spot
occupancy and active sessions. It does not independently
validate deck-level sensor freshness or availability flags.

Deck-level aggregate occupancy totals are not
recalculated from the sampled individual parking spots.

The existing health endpoint verifies access to the
parking deck and parking spot tables. It does not
independently verify the parking-session table.

Existing databases must contain the `parking_sessions`
table before using the updated parking-spot and
parking-session endpoints.

For the final Sprint 3 implementation, existing databases
must also contain the partial unique index introduced
in Issue #43.

Follow Section 3 for the required database updates.

Frontend integration of the new parking-session endpoints,
browser-level verification, and automated integration
testing are separate implementation tasks.

The parking-session API is implemented and manually
verified at the backend level.

Concurrent active assignment protection was subsequently
implemented and independently verified under Issue #43.

Complete end-to-end frontend integration is not
established by these backend testing results.

### GitHub Implementation Reference

- Issue: #42
- Commit: `7ffc1e4`
- Commit message: Implement parking session API and availability validation (#42)
- Pull Request: #52

### AI Assistance

ChatGPT was used to assist with Flask endpoint design,
request validation, HTTP response handling, parking-session
lifecycle management, availability integration, manual
testing procedures, interpretation of test results,
and documentation.

The implementation was reviewed and manually tested
against a separate SmartPark SQLite database.

Documented testing results reflect observed manual
test outcomes. Remaining limitations and pending
implementation tasks are identified separately.

## 11. Prevention of Conflicting Parking-Space Assignments (Sprint 3)

Related GitHub Issue: #43 — Prevent conflicting
parking-space assignments.

### Purpose

Issue #43 introduces database-backed protection against
conflicting parking-space assignments.

The objective is to prevent multiple users from
simultaneously creating active parking sessions for
the same physical parking space.

### Identified Security and Data Integrity Risk

Issue #42 introduced backend availability validation
before creating parking sessions.

The backend checks whether:

- The requested parking spot exists.
- The parking spot is already occupied.
- An active parking session already exists.

However, the availability check and database insertion
are separate operations.

If two requests arrive at approximately the same time,
both requests could potentially pass the availability
check before either request commits its parking session.

Without an additional database-level safeguard, both
requests could create active sessions for the same
parking space.

This is a race condition.

Potential consequences include:

- Multiple users receiving the same parking space.
- Inconsistent parking-session records.
- Incorrect parking availability information.
- Reduced reliability of the parking assignment workflow.

The primary security property affected by this risk
is data integrity.

The risk occurs during application processing and
database storage.

The mitigation introduces a technical safeguard at
the database level, supported by backend transaction
handling and controlled API responses.

### Implementation Files

The following files were updated for Issue #43:

- `v2/backend/models.py`
- `v2/backend/migrate_sessions.py`
- `v2/backend/app.py`
- `docs/database-setup.md`

### Database-Level Conflict Prevention

The `ParkingSession` model was updated to include a
partial unique index named:

`uq_active_parking_session`

The index is defined using the combination of:

- `spot_id`
- `deck_id`

The uniqueness requirement applies only when
`ended_at` is NULL.

The resulting SQLite index is:

```sql
CREATE UNIQUE INDEX uq_active_parking_session
ON parking_sessions (spot_id, deck_id)
WHERE ended_at IS NULL;
```

This index enforces the following database rule:

A parking space can have at most one active parking
session at any given time.

Completed parking sessions are excluded from the
uniqueness requirement.

### Expected Database Behavior

| Scenario | Database Behavior |
|---|---|
| First active session for a parking space | Allowed |
| Second active session for the same parking space | Rejected |
| New session after the previous session ends | Allowed |
| Same spot identifier in a different parking deck | Allowed |
| Multiple completed sessions for the same parking space | Allowed |

The partial unique index preserves historical
parking-session records because completed sessions
are excluded from the uniqueness requirement.

The composite index also preserves the original
parking spot identity correction by distinguishing
parking spaces belonging to different decks.

### Updated Database Migration

The original migration script introduced in Issue #41
created the `parking_sessions` table if it did not
already exist.

However, it did not create newly declared indexes
on an existing table.

Therefore, the migration script was extended during
Issue #43.

The updated migration uses the following operations:

```python
with engine.begin() as connection:
    ParkingSession.__table__.create(
        bind=connection,
        checkfirst=True,
    )

    for index in ParkingSession.__table__.indexes:
        index.create(
            bind=connection,
            checkfirst=True,
        )
```

The updated migration:

- Preserves the original parking session table
  creation behavior.
- Creates missing parking session indexes.
- Uses the existing configured SQLAlchemy database
  connection.
- Uses `checkfirst=True` to avoid recreating
  existing tables and indexes.
- Does not reimport the CSV fixtures.
- Preserves existing parking deck records.
- Preserves existing parking spot records.
- Preserves existing parking session records.

The expected migration output is:

```text
Parking sessions table and indexes are ready.
```

The migration must be applied to existing corrected
databases before the database-level conflict protection
can be enforced.

Databases using the original Sprint 2 primary key
must first be rebuilt using the corrected schema.

The consolidated database update instructions are
provided in Section 3.

### Backend Transaction Handling

The Flask backend retains the existing application-level
availability validation introduced in Issue #42.

The session creation operation was extended to handle
a conflicting database insertion.

SQLAlchemy's `IntegrityError` exception is imported
alongside the existing `SQLAlchemyError` exception.

The session insertion and commit operation is handled
as follows:

```python
try:
    session.add(parking_session)
    session.commit()

except IntegrityError as error:
    session.rollback()

    if (
        "UNIQUE constraint failed: "
        "parking_sessions.spot_id, parking_sessions.deck_id"
        in str(error.orig)
    ):
        return jsonify({
            "error": "Parking spot has an active session"
        }), 409

    raise
```

If two overlapping requests attempt to create an
active parking session for the same parking space,
SQLite enforces the partial unique index during
the database write.

If a conflicting insertion is attempted:

1. SQLite rejects the conflicting record.
2. SQLAlchemy raises an `IntegrityError`.
3. The failed transaction is rolled back.
4. The relevant uniqueness violation is translated
   into a controlled HTTP 409 response.

Unrelated integrity errors are re-raised to the
existing SQLAlchemy database error handler rather
than incorrectly reported as parking assignment
conflicts.

This preserves the existing controlled handling of
other database failures.

### Controlled Conflict Response

The API returns:

```json
{
  "error": "Parking spot has an active session"
}
```

HTTP status:

```text
409 Conflict
```

This preserves the existing API contract introduced
in Issue #42.

The endpoint paths, request fields, successful
response structure, and existing conflict response
format remain unchanged.

Consequently, Issue #43 does not require a new
frontend API contract.

### Independent Testing Environment

Testing was performed on November 30, 2026, using
a separate temporary SQLite database.

The temporary database was created to avoid modifying
the working SmartPark database during duplicate
insertion and concurrency testing.

The working database was backed up before testing.

The temporary database used for testing was:

```text
/tmp/smartpark_issue43_test.db
```

The database configuration was temporarily overridden
using `DB_PATH`.

This allowed migration and backend testing without
changing the existing `.env` file.

### Migration Testing

Before applying the migration, the existing database
was checked for conflicting active sessions.

The following query was used:

```sql
SELECT spot_id, deck_id, COUNT(*) AS active_sessions
FROM parking_sessions
WHERE ended_at IS NULL
GROUP BY spot_id, deck_id
HAVING COUNT(*) > 1;
```

The query returned no conflicting records.

The existing working database was backed up using
the SQLite backup command.

A separate temporary database was then created
from the existing database.

The migration was executed against the temporary
database.

From the repository root:

```bash
DB_PATH=/tmp/smartpark_issue43_test.db python v2/backend/migrate_sessions.py
```

The following output was observed:

```text
Parking sessions table and indexes are ready.
```

The SQLite schema was inspected using:

```bash
sqlite3 -readonly /tmp/smartpark_issue43_test.db ".schema parking_sessions"
```

The output confirmed the presence of the partial
unique index:

```sql
CREATE UNIQUE INDEX uq_active_parking_session
ON parking_sessions (spot_id, deck_id)
WHERE ended_at IS NULL;
```

The original and migrated database contents were
compared, excluding the newly created index.

The comparison returned no differences.

This verified that the migration preserved the
existing database records and table definitions.

### Direct Database Constraint Testing

The new database safeguard was independently tested
using SQLite before testing the updated Flask API.

#### Valid Active Session Creation

An active parking session was inserted for:

- Spot ID: `1A-02`
- Deck ID: `D01`

The insertion succeeded.

The test verified that the new constraint does not
prevent valid parking sessions.

#### Duplicate Active Session Rejection

A second active parking session was attempted for
the same parking spot and deck.

SQLite rejected the insertion with:

```text
UNIQUE constraint failed: parking_sessions.spot_id, parking_sessions.deck_id
```

The database was queried after the rejected insertion.

Exactly one active parking session remained.

This verified that the database itself prevents
duplicate active assignments independently of the
Flask application-level availability check.

#### Parking Spot Reassignment

The first active session was ended by setting its
`ended_at` value.

A new active session was then created for the same
parking spot.

Both records were retained:

- The original completed session.
- The newly created active session.

This verified that the partial unique index preserves
parking-session history and permits future assignments
after an existing session ends.

#### Cross-Deck Independence

An active session existed for parking spot `1A-02`
in deck `D01`.

Another active session was created for parking spot
`1A-02` in deck `D04`.

Both sessions were successfully stored.

This verified that the index distinguishes parking
spaces across different decks.

### Overlapping HTTP Request Testing

The updated Flask backend was started using the
temporary database.

Two concurrent HTTP POST requests were sent for
the same available parking spot:

- Spot ID: `1A-04`
- Deck ID: `D01`

One request returned:

```text
201 Created
```

The other request returned:

```text
409 Conflict
```

The conflict response contained:

```json
{
  "error": "Parking spot has an active session"
}
```

The database was subsequently queried.

Exactly one active parking session existed for the
selected parking space.

This verified that overlapping HTTP requests did not
result in duplicate active assignments.

However, launching two HTTP requests concurrently
does not guarantee that both requests pass the
initial availability check before either reaches
the database write.

Therefore, a separate forced race condition test
was performed.

### Forced Race Condition Testing

A temporary Python test script was created outside
the repository to independently verify the database
conflict-handling behavior.

The test script was located at:

```text
/tmp/test_issue43_race.py
```

The test synchronized two requests at the database
write stage so that both requests reached that stage
before either completed its insertion.

Both requests attempted to create an active parking
session for:

- Spot ID: `1B-01`
- Deck ID: `D01`

The test was executed from the repository root using:

```bash
DB_PATH=/tmp/smartpark_issue43_test.db python /tmp/test_issue43_race.py
```

The observed results were:

```text
Request reached database write.
Request reached database write.
```

One request returned HTTP 201 Created.

The other request returned HTTP 409 Conflict.

The test reported:

```text
Forced race condition test PASSED.
```

The database was subsequently queried.

Exactly one active parking session existed for the
selected parking space.

This verified that the database constraint and
backend transaction error handling work together
when both requests have reached the database write
stage.

The temporary test script was executed independently
outside the repository.

These results do not represent a committed automated
integration test suite.

### Overall Database Integrity Verification

After the direct database tests, overlapping HTTP
tests, and forced race condition test, the following
query was executed:

```sql
SELECT spot_id, deck_id, COUNT(*) AS active_sessions
FROM parking_sessions
WHERE ended_at IS NULL
GROUP BY spot_id, deck_id
HAVING COUNT(*) > 1;
```

The query returned no rows.

This confirmed that no parking space in the temporary
test database contained multiple active parking
sessions.

### Migration Repeatability Testing

The updated migration script was executed again
against the already migrated temporary database.

The migration completed successfully.

The following output was observed:

```text
Parking sessions table and indexes are ready.
```

This verified that the migration can be repeated
on the expected updated database without attempting
to recreate existing indexes.

### Regression Testing

Regression testing was performed to ensure that
the Issue #43 implementation did not disrupt
existing backend functionality.

The following functionality was verified:

- Flask backend connectivity.
- Parking deck availability retrieval.
- Parking spot availability retrieval.
- Parking session retrieval.
- Parking session ending.
- Parking spot reassignment.
- Repeated assignment rejection.
- Session-aware parking availability.
- Parking availability after a session ends.

All six parking deck records and 96 parking spot
records remained accessible.

The Main Deck retained its expected capacity and
occupancy information.

| Field | Observed Value |
|---|---|
| Deck ID | D01 |
| Total Capacity | 300 |
| Occupied Spaces | 45 |
| Available Spaces | 255 |
| Occupancy | 15% |

The existing parking session endpoints continued
to function.

The availability endpoint correctly returned an
occupied value of 1 while an active parking session
existed.

After the session ended, the endpoint returned an
occupied value of 0 when the underlying parking
occupancy value was also zero.

### Working Database Migration

After completing the independent testing, the
temporary Flask backend was stopped.

The existing working database had already been
backed up.

The updated migration script was applied to the
working SmartPark database.

From the repository root:

```bash
DB_PATH="$PWD/v2/database/smartpark.db" python v2/backend/migrate_sessions.py
```

The following output was observed:

```text
Parking sessions table and indexes are ready.
```

The working database schema was inspected:

```bash
sqlite3 -readonly v2/database/smartpark.db ".schema parking_sessions"
```

The observed schema was:

```sql
CREATE TABLE parking_sessions (
    session_id INTEGER NOT NULL,
    spot_id TEXT NOT NULL,
    deck_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    PRIMARY KEY (session_id),
    FOREIGN KEY(spot_id, deck_id)
        REFERENCES parking_spots (spot_id, deck_id)
);

CREATE UNIQUE INDEX uq_active_parking_session
ON parking_sessions (spot_id, deck_id)
WHERE ended_at IS NULL;
```

The working database contents were compared against
the pre-migration backup, excluding the newly
created unique index.

The comparison returned no differences.

This verified that the actual database was successfully
migrated without modifying or deleting existing
parking records.

### Reproducing Independent Concurrency Testing

The following commands can be used to independently
reproduce overlapping-request testing.

Use a separate temporary database rather than
introducing test parking sessions into the working
database.

Stop the normal backend and occupancy simulator
before creating the test database.

From the `v2` directory:

```bash
sqlite3 database/smartpark.db ".backup '/tmp/smartpark_issue43_retest.db'"
```

Use a new temporary filename if this file already
exists.

Apply the migration:

```bash
DB_PATH=/tmp/smartpark_issue43_retest.db python backend/migrate_sessions.py
```

Start the test backend:

```bash
DB_PATH=/tmp/smartpark_issue43_retest.db python backend/app.py
```

Open a separate terminal.

Select an available parking spot that does not
already have an active session.

The following query can be used to identify
available parking spots in the temporary database:

```bash
sqlite3 -readonly -header -column /tmp/smartpark_issue43_retest.db "
SELECT p.spot_id, p.deck_id
FROM parking_spots AS p
WHERE p.occupied = 0
AND NOT EXISTS (
    SELECT 1
    FROM parking_sessions AS s
    WHERE s.spot_id = p.spot_id
    AND s.deck_id = p.deck_id
    AND s.ended_at IS NULL
);
"
```

If parking spot `1A-04` in deck `D01` is available,
run:

```bash
for i in 1 2; do
    curl -s -w "\nHTTP Status: %{http_code}\n" \
    -X POST http://127.0.0.1:5000/api/sessions \
    -H "Content-Type: application/json" \
    -d '{"spot_id":"1A-04","deck_id":"D01"}' &
done
wait
```

If the example parking spot is unavailable, replace
the spot and deck identifiers with an available
parking space returned by the query.

Expected result under the tested conditions:

- One HTTP 201 response.
- One HTTP 409 response.

Verify database integrity:

```bash
sqlite3 -readonly -header -column /tmp/smartpark_issue43_retest.db "
SELECT spot_id, deck_id, COUNT(*) AS active_sessions
FROM parking_sessions
WHERE spot_id = '1A-04'
AND deck_id = 'D01'
AND ended_at IS NULL
GROUP BY spot_id, deck_id;
"
```

Replace the identifiers in the verification query
if a different parking space was selected.

Expected result for the example:

```text
spot_id  deck_id  active_sessions
-------  -------  ---------------
1A-04    D01      1
```

The overlapping HTTP test alone does not guarantee
that both requests reached the insertion stage
simultaneously.

The separate synchronized forced race condition
test described above was used to verify that
behavior.

The forced race test script was temporary and is
not included as a repository test file.

Stop the temporary test backend after completing
the test.

### Observed Testing Results

| Test | Observed Result | Status |
|---|---|---|
| Database backup | Backup successfully created | Pass |
| Existing conflict check | No conflicting active sessions | Pass |
| Migration on temporary database | Partial unique index successfully created | Pass |
| Migration data preservation | No differences in existing records | Pass |
| Valid active session insertion | Session successfully stored | Pass |
| Duplicate active session insertion | SQLite UNIQUE constraint violation | Pass |
| Database integrity after rejection | Exactly one active session remained | Pass |
| Parking spot reassignment | Completed and new active sessions retained | Pass |
| Cross-deck independence | Identical spot labels in different decks allowed | Pass |
| Repeated API assignment | Active-session conflict returned | Pass |
| Overlapping HTTP requests | One HTTP 201 and one HTTP 409 | Pass |
| Database verification after overlapping requests | Exactly one active session | Pass |
| Forced race condition | Both requests reached database write stage | Pass |
| Forced race response verification | One HTTP 201 and one HTTP 409 | Pass |
| Database verification after forced race | Exactly one active session | Pass |
| Overall database integrity | No conflicting active sessions | Pass |
| Migration repeatability | Migration completed successfully again | Pass |
| Backend health | HTTP 200 with healthy database connection | Pass |
| Parking deck retrieval | Six parking decks returned | Pass |
| Parking spot retrieval | All 96 parking spots returned | Pass |
| Session retrieval | Existing session successfully retrieved | Pass |
| Session ending | Session ending timestamp returned | Pass |
| Parking spot reassignment | New session ID 6 returned | Pass |
| Repeated assignment rejection | Expected active-session conflict returned | Pass |
| Active session availability | Occupied value returned as 1 | Pass |
| Session release | HTTP 200 with ending timestamp | Pass |
| Availability after session release | Occupied value returned as 0 | Pass |
| Working database migration | Partial unique index successfully installed | Pass |
| Working database data preservation | No differences in compared existing records | Pass |

### Engineering Decisions

#### Database-Level Enforcement

Application-level validation alone cannot guarantee
that simultaneous requests will not create conflicting
assignments.

The database-level unique index was introduced because
SQLite must enforce the uniqueness requirement when
records are written.

This protects database integrity even when multiple
requests pass the initial application checks.

#### Partial Unique Index

A standard unique constraint on `spot_id` and
`deck_id` would prevent multiple historical sessions
for the same parking space.

The partial unique index was selected because
uniqueness is required only for active sessions.

This preserves historical parking records while
preventing simultaneous conflicting assignments.

#### Composite Parking Spot Identity

Both `spot_id` and `deck_id` are included in the
unique index.

Using only `spot_id` would incorrectly prevent
independent parking sessions in different decks
that contain identical parking spot labels.

#### Transaction Rollback

When a conflicting database insertion fails, the
SQLAlchemy transaction is rolled back.

This prevents the failed operation from leaving
the transaction in an invalid state.

The backend returns a controlled conflict response
instead of exposing the raw database exception
to the client.

#### Migration Without Reseeding

The existing migration script was extended instead
of requiring team members to recreate corrected
databases.

This preserves existing occupancy information and
parking-session history.

Databases using the original Sprint 2 primary key
require the backup-and-rebuild procedure because
the initializer does not automatically alter an
existing primary key.

#### API Compatibility

The existing API endpoints and response formats
were preserved.

This allows frontend integration and backend
conflict protection to be developed independently
while maintaining a consistent API contract.

#### Independent Concurrency Testing

Ordinary sequential testing is insufficient to
verify a race condition.

Overlapping HTTP requests and a synchronized forced
race test were therefore performed.

The forced race test specifically verified that
two requests reaching the database write stage
cannot create conflicting active sessions.

#### Consolidated Database Upgrade Documentation

Multiple database changes were introduced during
Sprint 3.

Different team members may have applied different
portions of these changes.

Instructors and teaching assistants may also have
an existing database configured using the original
Sprint 2 instructions.

The database setup documentation was therefore
expanded to provide a single upgrade procedure
with separate paths based on the existing
database structure.

This avoids requiring readers to reconstruct
the database upgrade process from multiple
intermediate migration guides.

The documentation also distinguishes between:

- Rebuilding an original Sprint 2 database.
- Migrating an existing corrected database.
- Initializing a fresh database.
- Verifying a fully updated database.

### Acceptance Criteria Verification

| Issue #43 Acceptance Criterion | Implementation and Verification |
|---|---|
| Implement database constraints and atomic transaction handling | Partial unique index introduced and failed conflicting transactions rolled back |
| Reject conflicting assignments with controlled responses | HTTP 409 conflict responses verified |
| Test repeated and overlapping requests | Direct SQLite duplicate insertion, repeated API requests, concurrent HTTP requests, and forced race testing completed |
| Document mitigation, testing results, and remaining limitations | Consolidated database upgrade instructions and Issue #43 implementation documentation provided |

### Implementation Scope and Remaining Limitations

Issue #43 implements and independently verifies:

- Database-level prevention of multiple active
  parking sessions for the same parking space.
- Composite parking spot identification within
  the uniqueness constraint.
- Preservation of completed parking sessions.
- Parking spot reassignment after session ending.
- Controlled HTTP 409 conflict responses.
- Transaction rollback after conflicting insertions.
- Migration without reseeding existing parking data.
- Repeated and overlapping request testing.
- Forced race condition testing.
- Existing backend functionality regression checks.
- Working database migration and data preservation.

The partial unique index guarantees that at most
one active parking session can exist for the same
parking spot and deck in a correctly migrated database.

However, the following limitations remain:

- The simulated occupancy read and parking session
  insertion are not implemented as one indivisible
  operation with the occupancy simulator.
- SQLite can experience database write-lock contention
  under concurrent workloads.
- Other SQLAlchemy database errors continue to use
  the existing controlled HTTP 503 error handler.
- High-load database contention was not independently
  stress-tested.
- Simultaneous requests to end the same parking
  session were not independently verified.
- The prototype does not authenticate users or verify
  parking-session ownership.
- The creation endpoint does not independently
  validate deck-level sensor freshness or availability
  flags.
- Deck-level aggregate occupancy totals are not
  recalculated from the sampled individual parking
  spots.
- Parking availability remains based on simulated
  data rather than physical parking sensors.
- Final browser-level integration testing requires
  the corresponding frontend implementation.
- Team-level automated integration testing remains
  separate from the manual and temporary-script
  testing documented here.

These limitations do not invalidate the verified
database-level protection against multiple active
parking sessions for the same parking space.

### AI Assistance

ChatGPT was used to assist with:

- Identification and explanation of the race condition.
- Partial unique index design.
- Database migration planning.
- SQLAlchemy transaction error handling.
- Independent database testing procedures.
- Overlapping HTTP request testing.
- Forced race condition test design.
- Interpretation of observed testing results.
- Consolidation of database upgrade instructions.
- Technical documentation.

The implementation was reviewed and manually
validated in the local SmartPark development
environment.

Documented testing results reflect observed
database and API behavior.

The consolidated Sprint 2 to Sprint 3 upgrade
guide combines the previously documented database
correction and migration procedures with the
verified Issue #43 migration.

A separate end-to-end execution of the complete
consolidated guide against an untouched Sprint 2
checkout has not yet been performed.

Remaining limitations and separate integration
testing requirements are identified explicitly
rather than presented as completed verification.