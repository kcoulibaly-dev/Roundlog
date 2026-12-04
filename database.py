"""Save and find workouts in a local SQLite database."""
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from models import Workout


class WorkoutStore:
    """Store workouts in a file that stays after the app closes."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as connection:
            connection.execute('''CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY,
                date TEXT NOT NULL,
                workout_type TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK (minutes > 0),
                notes TEXT NOT NULL DEFAULT ''
            )''')
            connection.commit()

    def add_workout(self, workout):
        """Save a workout and return its database ID."""
        with closing(sqlite3.connect(self.path)) as connection:
            cursor = connection.execute(
                'INSERT INTO workouts (date, workout_type, minutes, notes) VALUES (?, ?, ?, ?)',
                (workout.date.isoformat(), workout.workout_type, workout.minutes, workout.notes),
            )
            connection.commit()
            return cursor.lastrowid

    def get_workouts(self, workout_type=None, start_date=None, end_date=None):
        """Return matching workouts, newest first. Date limits are inclusive."""
        if start_date and end_date and start_date > end_date:
            raise ValueError('Start date must be before or equal to end date.')
        query = 'SELECT id, date, workout_type, minutes, notes FROM workouts WHERE 1=1'
        values = []
        for clause, value in (
            ('workout_type = ?', workout_type),
            ('date >= ?', start_date.isoformat() if start_date else None),
            ('date <= ?', end_date.isoformat() if end_date else None),
        ):
            if value is not None:
                query += ' AND ' + clause
                values.append(value)
        query += ' ORDER BY date DESC, id DESC'
        with closing(sqlite3.connect(self.path)) as connection:
            rows = connection.execute(query, values).fetchall()
        return [Workout(date.fromisoformat(day), kind, minutes, notes, row_id)
                for row_id, day, kind, minutes, notes in rows]
