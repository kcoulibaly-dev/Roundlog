"""Check input rules, saved data, filters, and weekly totals."""
from datetime import date
import csv
import io
import pytest
from models import Workout
from database import WorkoutStore
from analytics import weekly_totals, workouts_to_csv


@pytest.mark.parametrize('minutes', [0, -5, 2.5, True, '30'])
def test_bad_minutes(minutes):
    with pytest.raises(ValueError):
        Workout(date(2026, 12, 1), 'Gym', minutes)


def test_other_bad_fields():
    with pytest.raises(ValueError):
        Workout('2026-12-01', 'Gym', 30)
    with pytest.raises(ValueError):
        Workout(date(2026, 12, 1), 'Unknown', 30)


def test_save_and_reopen(tmp_path):
    path = tmp_path / 'workouts.db'
    first = WorkoutStore(path)
    row_id = first.add_workout(Workout(date(2026, 12, 1), 'Kickboxing', 45, "  Bag work  "))
    saved = WorkoutStore(path).get_workouts()
    assert len(saved) == 1
    assert saved[0].workout_id == row_id
    assert saved[0].notes == 'Bag work'
    assert saved[0].date == date(2026, 12, 1)
    assert saved[0].minutes == 45


def test_filters_and_order(tmp_path):
    store = WorkoutStore(tmp_path / 'db.sqlite')
    for day, kind in [(1, 'Gym'), (2, 'Kickboxing'), (3, 'Gym')]:
        store.add_workout(Workout(date(2026, 12, day), kind, 30))
    assert [w.date.day for w in store.get_workouts()] == [3, 2, 1]
    assert [w.date.day for w in store.get_workouts('Gym')] == [3, 1]
    assert [w.date.day for w in store.get_workouts(start_date=date(2026, 12, 2),
                                                end_date=date(2026, 12, 3))] == [3, 2]
    assert store.get_workouts('Gym', date(2026, 12, 2), date(2026, 12, 2)) == []
    with pytest.raises(ValueError):
        store.get_workouts(start_date=date(2026, 12, 3), end_date=date(2026, 12, 1))


def test_week_boundary_and_empty_week():
    workouts = [Workout(date(2026, 12, 6), 'Gym', 20),
                Workout(date(2026, 12, 1), 'Gym', 40),
                Workout(date(2026, 12, 14), 'Kickboxing', 50)]
    assert weekly_totals(workouts) == [
        {'Week starting': '2026-11-30', 'Workouts': 2, 'Minutes': 60},
        {'Week starting': '2026-12-07', 'Workouts': 0, 'Minutes': 0},
        {'Week starting': '2026-12-14', 'Workouts': 1, 'Minutes': 50}]
    assert weekly_totals([]) == []


def test_year_boundary():
    rows = weekly_totals([Workout(date(2026, 12, 31), 'Gym', 30),
                          Workout(date(2027, 1, 1), 'Gym', 20)])
    assert rows == [{'Week starting': '2026-12-28', 'Workouts': 2, 'Minutes': 50}]


def test_csv():
    rows = list(csv.reader(io.StringIO(workouts_to_csv([
        Workout(date(2026, 12, 1), 'Gym', 30, 'Weights, then stretching'),
        Workout(date(2026, 12, 2), 'Gym', 20, '=1+1')]))))
    assert rows[1] == ['2026-12-01', 'Gym', '30', 'Weights, then stretching']
    assert rows[2][3] == "'=1+1"
