"""Workout records and input checks."""
from dataclasses import dataclass
from datetime import date

WORKOUT_TYPES = ('Kickboxing', 'Gym', 'Karate', 'Running', 'Other')


@dataclass
class Workout:
    """One workout. Minutes must be a positive whole number."""
    date: date
    workout_type: str
    minutes: int
    notes: str = ''
    workout_id: int | None = None

    def __post_init__(self):
        if type(self.date) is not date:
            raise ValueError('Choose a valid workout date.')
        if self.workout_type not in WORKOUT_TYPES:
            raise ValueError('Choose a workout type from the list.')
        if type(self.minutes) is not int or self.minutes <= 0:
            raise ValueError('Minutes must be a whole number greater than zero.')
        if not isinstance(self.notes, str):
            raise ValueError('Notes must be text.')
        self.notes = self.notes.strip()
