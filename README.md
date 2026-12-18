# CostCrew

CostCrew is a project for planning group hangouts and keeping shared costs organized. The repository currently contains a browser based interface prototype and a Python backend foundation. The interface uses illustrative sample data, while the backend exposes a small API and implements core domain and equal split rules in memory.

## Project status at a glance

The frontend prototype is usable for exploring its screens and local profile/theme preferences. The backend has domain models and tested business logic for participant, hangout, expense, and equal share data. The frontend and backend are not connected.

**No database persistence, user authentication, live balance calculation, or settlement optimization is implemented.** The backend expense creation service returns Python objects; it does not store them.

## Implemented features

### Frontend

- Responsive CostCrew hub layout with desktop navigation and mobile navigation.
- Sample active hangouts, a Memories section, and illustrative hangout dashboard activity and totals.
- Create Hangout dialog with title, optional date, cover image selection, preview, and removal controls.
- Profile screen with editable display name and email.
- Profile details and light/dark theme preference saved in browser local storage.
- PWA manifest and a service worker that caches the application shell for offline access after it has been loaded.

The hangout cards and dashboard use sample data. Newly created hangouts are browser-session UI state, not backend records. Sample cover photos are loaded from Unsplash and require internet access.

### Backend

- Python dataclass domain models for participants, hangouts, hangout memberships, expenses, and expense shares.
- Validation for required values, UUIDs, UTC timestamps, and positive integer amounts in paise.
- Equal split calculation that assigns leftover paise in the supplied participant order.
- In-memory expense creation logic that checks active hangout membership and creates equal shares.
- FastAPI application with a health-style welcome response at `GET /`.
- Pytest unit tests covering the domain models and service logic.

## Technology stack

- **Frontend:** HTML, CSS, and plain JavaScript; browser local storage; web app manifest and service worker.
- **Backend:** Python, FastAPI, and standard-library dataclasses and UUIDs.
- **Tests:** pytest.
- **Development server:** Python's built-in HTTP server can serve the static frontend. Uvicorn can serve the FastAPI app.

There is currently no dependency manifest such as `requirements.txt` or `pyproject.toml`. Install FastAPI, Uvicorn, and pytest explicitly as shown below.

## Project structure

```text
.
+-- README.md
+-- .gitignore
+-- frontend/
|   +-- index.html
|   +-- styles.css
|   +-- script.js
|   +-- manifest.webmanifest
|   +-- sw.js
|   +-- README.md
|   +-- assets/
|       +-- costcrew-icon.svg
+-- backend/
    +-- app/
    |   +-- main.py
    |   +-- domain/
    |   |   +-- participant.py
    |   |   +-- hangout.py
    |   |   +-- hangout_participant.py
    |   |   +-- expense.py
    |   |   +-- expense_share.py
    |   +-- services/
    |       +-- equal_split.py
    |       +-- expense_creation.py
    +-- tests/
        +-- test_participant.py
        +-- test_hangout.py
        +-- test_hangout_participant.py
        +-- test_expense.py
        +-- test_expense_share.py
        +-- test_equal_split.py
        +-- test_expense_creation.py
```

## Setup

Use Python 3.10 or later. From the repository root, create and activate a virtual environment, then install the backend and test dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn pytest
```

If PowerShell blocks virtual environment activation, you can run the commands directly through the environment's interpreter instead, for example `.venv\Scripts\python.exe -m pip install fastapi uvicorn pytest`.

No Node.js installation or frontend package installation is required.

## Run the frontend

From the repository root, start Python's static file server with the frontend directory as its document root:

```powershell
python -m http.server 5500 --directory frontend
```

Open [http://localhost:5500](http://localhost:5500) in a browser. Stop the server with Ctrl+C. The VS Code Live Server extension can also serve `frontend/index.html`. Serving over localhost or HTTPS is required for service worker features; opening the HTML file directly is suitable only for a basic preview.

## Start the FastAPI backend

With the virtual environment active, run this command from the repository root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

The API is available at [http://127.0.0.1:8000](http://127.0.0.1:8000). The current `GET /` route returns a welcome message. FastAPI's interactive API documentation is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). Stop the server with Ctrl+C.

## Run the complete test suite

From the repository root with the virtual environment active:

```powershell
python -m pytest
```

The tests are under `backend/tests/`; pytest discovers and runs the full suite from the repository root.

## Development progress

The project has a visual frontend prototype and a backend foundation. The backend's current API surface is only a welcome route; domain models and service functions are exercised directly by unit tests, not exposed as API endpoints. The frontend currently operates independently using its own sample data and browser state.

## Planned roadmap

These are future directions and are **not implemented yet**:

1. Add persistent storage and data access for participants, hangouts, memberships, expenses, and shares.
2. Expose backend API routes for creating and viewing hangouts, managing members, and recording expenses.
3. Connect the frontend to the backend and replace illustrative dashboard data with saved records.
4. Add account authentication and authorization.
5. Calculate participant balances from saved expenses and shares.
6. Design and implement settlement recommendations and settlement tracking.
7. Add integration coverage for API routes and persistence, plus deployment and operational configuration.
