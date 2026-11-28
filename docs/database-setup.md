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

## 3. Local Database Setup

### Install backend dependencies

From the repository root, install the backend dependencies:

```bash
cd v2/backend
python -m pip install -r requirements.txt
```

### Initialize the database

```bash
python init_db.py
```

The initializer uses SQLAlchemy models and the configured
`DATABASE_PATH`.

By default, `DB_PATH=./database/smartpark.db` resolves to:

`v2/database/smartpark.db`

It creates missing `parking_decks`, `parking_spots`, and
`parking_sessions` tables and imports the CSV fixtures
with SQLite upserts.

Re-running it updates matching parking deck and spot rows.
It does not drop or recreate the database, but it may reset
existing occupancy values to the original CSV values.

For existing databases that already use the corrected
composite parking-spot primary key, follow the migration
instructions in Section 9 to add parking-session storage
without resetting existing parking data.

### Start the backend

```bash
python app.py
```

The backend runs at http://127.0.0.1:5000.

### Start the frontend

Open a separate terminal from the repository root.

```bash
cd v2
npm install
npm run dev
```

The React availability hooks request parking data through
the Flask API.

Flask CORS allows the Vite origins
`http://127.0.0.1:5173` and `http://localhost:5173`.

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

Each team member should copy `.env.example` to `.env`.

The default configuration is:

```dotenv
DB_PATH=./database/smartpark.db
```

Relative database paths are resolved from the `v2` folder.

The `.env` file is ignored by Git and must not be committed.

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

Run the migration:

```bash
python backend/migrate_sessions.py
```

Expected output:

```text
Parking sessions table is ready.
```

The migration uses the existing SQLAlchemy database
connection and creates only the `parking_sessions` table.

It does not reimport the CSV fixtures or overwrite existing
parking deck and spot records.

The script checks whether the table already exists before
attempting to create it.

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

### Fresh Database Installations

For fresh installations, the existing `init_db.py` script
creates all three tables through SQLAlchemy metadata.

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

### Implementation Scope

Issue #41 establishes persistent parking-session storage.

Backend API endpoints, availability verification, and
parking-session management are implemented under Issue #42
and documented in Section 10.

Prevention of conflicting active parking-space assignments
is addressed in Issue #43.

Frontend tap-in and tap-out integration and automated
integration testing remain separate implementation tasks.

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
Timestamps are stored in ISO 8601 format using UTC.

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

The current implementation checks for existing active
parking sessions before creating new sessions.

However, this application-level check does not provide
an atomic database-backed guarantee against simultaneous
parking requests.

Database-backed conflict prevention, transaction
handling, and overlapping-request testing remain
part of Issue #43.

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

Frontend integration of the new parking-session endpoints,
browser-level verification, and automated integration
testing remain separate implementation tasks.

The parking-session API is therefore implemented and
manually verified at the backend level, but complete
end-to-end frontend integration and concurrent assignment
protection have not yet been verified.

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