# Task Manager

A full-stack task manager built with Flask and vanilla JavaScript. Create tasks with urgency levels (`later`, `soon`, `now`), filter them by name and urgency, mark them as done, and delete them -- with a responsive, accessible interface and toast notifications for feedback.

## Screenshots

![Task Manager -- main interface](docs/screenshots/screen_1.png)
![Task Manager -- tasks in different states](docs/screenshots/screen_8.png)
> More screenshots: [docs/screenshots](docs/screenshots)

## Features

- **CRUD tasks** -- create, list, toggle done/undone, delete (with confirmation)
- **Urgency levels** -- `later`, `soon`, `now` (one per task; color-coded pills)
- **Filters** -- by name (case-insensitive substring) and by urgency (multi-select, OR logic)
- **Task states** -- active and done (done cards get a green background and `line-through`)
- **Explicit UI states** -- loading, empty, and error messages; a network failure shows an error, not "no tasks found"
- **Toast notifications** -- success / invalid / error feedback that auto-dismisses (pauses on hover)
- **Accessibility** -- semantic landmarks (`main`, `header`, `section`), `fieldset`/`legend` on checkbox groups, `aria-live` on the task list and toast container, `aria-label` on dynamic buttons, visible `:focus-visible` outlines, `prefers-reduced-motion` support
- **Responsive layout** -- CSS Grid with `auto-fill` and fluid typography via `clamp()`
- **Rotating file logs** -- separate logs for API and database
- **Automated backend tests** -- 23 pytest tests covering CRUD, validation, filters, and a simulated DB failure

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3 (custom properties, grid, `clamp()`), vanilla JavaScript (Fetch API, event delegation) |
| Backend | Python 3.10+, Flask, Flask-CORS |
| Database | SQLite |
| Tests | pytest |
| Icons | Font Awesome (via CDN) |

## Getting Started

### Prerequisites

- Python 3.10+
- A local static server for the frontend -- e.g. the VS Code **Live Server** extension, serving on port **5500**

> The backend CORS is restricted to `http://127.0.0.1:5500` and `http://localhost:5500`. If your frontend runs on a different port, update `CORS(app, origins=[...])` in `backend/app.py`.

### Installation

From the project root:

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt
```

## Running

### **Backend**

```bash
# Starts the API server at http://127.0.0.1:5000
python -m backend.app
```
On the first boot it creates `backend/tasks.db` and the `backend/logs/` directory.` 

### **Frontend**

Open `frontend/index.html` with Live Server (port 5500) and visit `http://127.0.0.1:5500` or `http://localhost:5500`

## Running Tests
Using the command 
```bash
pytest -v
``` 

You will get 23 automated tests covering several scenarios:

- `GET /tasks` with and without filters (name, urgency, both)
- `POST /tasks` validation (missing fields, wrong types, invalid date, invalid urgency values, oversized strings, wrong `done` type, empty urgencies list)
- `PATCH /tasks/<id>` toggle (valid and unknown ID)
- `DELETE /tasks/<id>` (valid and unknown ID)
- Simulated database error

> Tests use a temporary database per test (`tmp_path` + `monkeypatch`) -- your real `backend/tasks.db` is never touched.  

> click [here](tests) to see the tests file

## API Reference

Base URL: `http://127.0.0.1:5000`

| Method | Endpoint | Body / Query | Success | Error |
|---|---|---|---|---|
| `GET` | `/tasks` | `?name=<substring>&urgencies=<comma-separated>` | `200` -- list of tasks | `500` |
| `POST` | `/tasks` | JSON: `name` (required, ≤100 chars), `date` (required, `YYYY-MM-DD`),  `urgencies` (required, non-empty list of `later`/`soon`/`now`), `description` (≤300 chars), `done` (bool) | `201` -- created | `400`, `500` |
| `PATCH` | `/tasks/<id>` | -- (id in path; empty body) | `200` -- updated | `404`, `500` |
| `DELETE` | `/tasks/<id>` | -- (id in path; empty body) | `200` -- deleted | `404`, `500` |

## Task Object

```bash
{
  "id": 1,
  "name": "Buy groceries",
  "description": "Milk, eggs, bread",
  "date": "2026-12-25",
  "urgencies": ["soon"],
  "done": false
}
```

## Create a Task

```bash
# On Windows

curl.exe -X POST http://127.0.0.1:5000/tasks `
  -H "Content-Type: application/json" `
  -d '{"name": "Buy groceries", "date": "2026-12-25", "urgencies": ["soon"], "description": "Milk, eggs, bread"}'
```

```bash
# On Linux/macOS

curl -X POST http://127.0.0.1:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Buy groceries",
    "date": "2026-12-25",
    "urgencies": ["soon"],
    "description": "Milk, eggs, bread"
  }'
```

## Project Structure

```text
Personal_Tracker/
├── backend/
│   ├── services/
│   │   └── logger.py               # Logger factory with rotating file handler
│   ├── __init__.py                 # Python package initializer
│   ├── app.py                      # Flask routes, validation, error handling
│   ├── database.py                 # SQLite connection and CRUD operations
│   └── paths.py                    # Centralized filesystem paths
├── docs/
│   └── screenshots/
│       ├── screen_1.png
│       ├── screen_2.png
│       ├── screen_3.png
│       ├── screen_4.png
│       ├── screen_5.png
│       ├── screen_6.png
│       ├── screen_7.png
│       └── screen_8.png
│        
├── frontend/
│   ├── assets/
│   │   ├── css/
│   │   │   └── style.css           # Styling, layout, accessibility rules
│   │   └── js/
│   │       ├── api.js              # Fetch wrapper for the backend
│   │       ├── main.js             # UI state, DOM rendering, event handlers
│   │       └── notifications.js    # Toast notification system
│   └── index.html
├── tests/
│   ├── conftest.py                 # Pytest fixtures (temp DB, test client)
│   └── test_tasks.py               # Backend test suite
├── pytest.ini                      # Test configuration
├── requirements.txt                # Python dependencies
└── README.md
```

## Design Decisions

### Frontend

- Separation of concerns in JavaScript -- `api.js` handles network calls, `main.js` handles DOM and UI state, `notifications.js` handles toasts.  
Changing the backend contract doesn't require touching UI code, and vice versa

- `textContent` for all user-provided text -- task names and descriptions are rendered with textContent instead of innerHTML, prevents `XSS`

- Event delegation -- a single click listener on `.view-box` uses `closest()` to identify the clicked action. Dynamically created cards don't need listeners attached at creation time.

- Anti double-submit -- buttons are disabled during requests, with `try/finally` to guarantee re-enable even when the request fails.

- Explicit UI states -- `loading`, `empty`, and `error` states are distinct. A failed request shows an error message, never the "no tasks" message.

- Toast notifications -- feedback for mutations without replacing the task list. Auto-dismiss uses `animationend` (not `setTimeout`), so hovering pauses the animation and delays dismissal correctly.

- BEM-style modifier -- `.task-card` + `.task-card--done`: completed styling overlays the base without duplicating rules.

- Accessibility -- semantic landmarks, `fieldset`/`legend` on urgency groups, `aria-live` on the task list and toast container, `aria-label` on dynamic buttons (including the task name), visible `:focus-visible` outlines, and `prefers-reduced-motion` support.

### Backend

- Backend as a Python package -- run with `python -m backend.app` from the project root. Uses absolute imports (`from backend.database import` ...) so tests and scripts import cleanly from any working directory.

- Centralized paths (`paths.py`) -- `DB_PATH` and `LOGS_DIR` are resolved from `__file__`, so the app works regardless of where it is started from.

- Layered error handling -- the database layer catches `sqlite3.DatabaseError` and returns `False` (logged via `logger.exception`); the API layer maps `False` → `500` and `None` → `404`. Unexpected exceptions return `500` with a generic message; the stack trace stays in the log.

- Input validation -- each field is checked for type before value, and each check assumes the previous one passed (e.g. `isinstance(list)` before `not urgencies` before item type before item value).

- Parameterized queries -- all SQL uses `?` placeholders; no string interpolation into SQL.

- Urgencies stored as JSON -- a JSON string in a single column. Simple for an MVP; a normalized `task_urgencies` table would be the natural step at scale.

- Restricted CORS -- only the two local Live Server origins.

- Rotating logs -- `RotatingFileHandler` (100 KB × 4 files) prevents disk-fill under repeated errors.

### Testing

- `conftest.py` fixtures -- `client` builds a Flask test client and redirects `DB_PATH` to a `tmp_path` database via `monkeypatch`, so tests never touch the real DB. `valid_task_payload` provides a canonical task body for reuse.

- Coverage -- happy path, every validation branch, unknown ID handling, and a simulated database exception via `monkeypatch`.

## Limitations & Next Steps 

- No authentication -- the API is open. Authentication and per-user tasks would be the natural next feature.

- No frontend automated tests -- the backend has 23 tests; the JS layer is tested manually. Adding Jest or Vitest with jsdom is the next step.

- No deployment setup -- runs locally with Flask's dev server and Live Server. Moving to a WSGI server (gunicorn) plus a static host would be needed for a public demo.

- Urgencies stored as JSON -- fine for a fixed small set; a normalized table is recommended if urgencies become dynamic or need aggregate queries.

- Manual validation could move to Pydantic -- the current checks are explicit and easy to follow; Pydantic would reduce boilerplate if the API grows.