# Equilibria – Kadeem Backend Support

This project contains Kadeem's fullstack & quality management contributions
to the Equilibria (recovery‑focused fitness) prototype.

## Contents

- `main.py` – FastAPI backend with:
  - `/check-status`
  - `/profile` (create/update)
  - `/profile/{user_id}` (GET, PATCH)
  - `/recovery/evaluate`
  - `/insights/weekly/{user_id}`
- `recovery_engine.py` – recovery score + recommendation + recovery‑adjusted 1RM logic
- `admin_dashboard.html` – browser-based admin dashboard (used with FastAPI)
- `tests/test_api.py` – backend tests using Pytest
- `react_native/DailyRecoveryScreen.js` – React Native daily recovery screen
- `react_native/DailyRecoveryScreen.test.js` – UI test using React Native Testing Library

## Running the Backend

```bash
pip install fastapi uvicorn pydantic
uvicorn main:app --reload
```

Visit the dashboard (if served from repo root):

- `http://127.0.0.1:8000/admin_dashboard.html`

## Running Backend Tests

```bash
pip install pytest
pytest
```

## React Native Side

Place `react_native/DailyRecoveryScreen.js` and
`react_native/DailyRecoveryScreen.test.js` into your React Native / Expo app.

Install testing dependencies:

```bash
npm install --save-dev @testing-library/react-native @testing-library/jest-native jest
```

Then run:

```bash
npm test
```

This repo demonstrates Kadeem's role:

- Backend support (FastAPI endpoints)
- Admin dashboard development (HTML/JS)
- Testing (Pytest & RNTL)
