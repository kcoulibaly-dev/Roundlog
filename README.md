# RoundLog Workout Tracker

RoundLog is a local Python app for recording kickboxing and gym workouts.
It uses Streamlit for the screen and SQLite to save records on your computer.

## Start the app

You need Python 3.11 or newer and uv. Install uv using its official instructions:
https://docs.astral.sh/uv/getting-started/installation/

1. Unzip the project folder.
2. Open a terminal in the `roundlog` folder (the one with `app.py`).
3. Run these commands:

```bash
uv sync
uv run streamlit run app.py
```

Open the local browser address printed in the terminal, usually http://localhost:8501.
Keep the terminal open while using the app. Press Ctrl+C in the terminal to stop.
You do not need to upload the project to a website. Internet is needed for the first
package installation; the app can then run locally.

## Use RoundLog

- Enter the workout date, type, whole training minutes, and optional notes.
- Click **Save workout**. Minutes must be greater than zero.
- Choose a type and date range under **Find workouts**.
- The list and chart use these filters. Dates include both start and end.
- Compare weekly minutes or workout counts. Weeks start on Monday.
- Download the matching records using the CSV button.
- Top "This week" cards always include all workout types for the current week.

Workouts are saved in `data/roundlog.db`, created automatically.
Closing the app does not remove them. Back up that file after stopping the app.
Keep the app in the same folder to keep using the same records.
This version is for one person's local records; it has no login or cloud sync.
It does not include edit/delete controls or a weekly goal.

## Code structure

- `app.py`: form, filters, workout list, cards, and chart.
- `models.py`: `Workout` dataclass and input checks.
- `database.py`: `WorkoutStore` class and SQLite queries.
- `analytics.py`: weekly totals and CSV export.
- `tests/`: tests for records, filters, totals, and the app screen.
- `pyproject.toml`: dependencies and test settings.
- `uv.lock`: the tested package versions.

The app combines classes with small functions. `Workout` groups the fields for
one workout. `WorkoutStore` handles database work. Functions calculate totals.
SQL placeholders keep user input separate from SQL commands. Connections close
after each database operation.

```mermaid
flowchart TD
    A[User enters a workout] --> B[Streamlit app]
    B --> C[Workout validation]
    C --> D[SQLite storage]
    D --> E[Filters and weekly totals]
    E --> B
```

## Run tests

```bash
uv run pytest -q
```

Tests use temporary databases and do not change your saved workouts. They cover
invalid minutes, invalid fields, saving and reopening, combined filters, date
limits, Monday week boundaries, empty weeks, year changes, CSV, and form behavior.

## Build code documentation

```bash
uv run pdoc models.py database.py analytics.py -o html
```

Open `html/index.html` in a browser. The Python files have docstrings for pdoc.

## Main packages

- Streamlit: browser interface and chart.
- pandas: tables and chart data.
- pytest: automated tests (development).
- pdoc: code documentation (development).
- sqlite3, dataclasses, datetime, csv: included with Python.

## Helpful references

- https://docs.streamlit.io/
- https://docs.streamlit.io/develop/concepts/app-testing
- https://docs.python.org/3/library/sqlite3.html
- https://docs.pytest.org/
- https://pdoc.dev/

See `DEMO.md` for a seven-minute class demonstration outline and backup recording steps.
