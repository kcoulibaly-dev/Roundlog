"""Test the form, filters, and reopening the app."""
from pathlib import Path
from datetime import date
from streamlit.testing.v1 import AppTest
from database import WorkoutStore
from models import Workout

APP = Path(__file__).parents[1] / 'app.py'


def test_form_and_reopen(tmp_path, monkeypatch):
    path = tmp_path / 'app.db'
    monkeypatch.setenv('ROUNDLOG_DB', str(path))
    app = AppTest.from_file(str(APP)).run()
    assert not app.exception
    app.number_input(key='minutes').set_value(0)
    app.button[0].click().run()
    assert 'greater than zero' in app.error[0].value
    assert WorkoutStore(path).get_workouts() == []
    app.number_input(key='minutes').set_value(45)
    app.text_area(key='notes').set_value('Bag work')
    app.button[0].click().run()
    assert not app.exception
    assert app.success[0].value == 'Workout saved!'
    assert len(WorkoutStore(path).get_workouts()) == 1
    reopened = AppTest.from_file(str(APP)).run()
    assert not reopened.exception
    assert reopened.dataframe[0].value.iloc[0]['Minutes'] == 45
    reopened.selectbox(key='filter_type').select('Gym').run()
    assert not reopened.exception
    assert 'No workouts match' in reopened.info[0].value


def test_reversed_dates(tmp_path, monkeypatch):
    monkeypatch.setenv('ROUNDLOG_DB', str(tmp_path / 'app.db'))
    app = AppTest.from_file(str(APP)).run()
    app.date_input(key='filter_start').set_value(date(2026, 12, 4))
    app.date_input(key='filter_end').set_value(date(2026, 12, 1)).run()
    assert not app.exception
    assert 'before or equal' in app.warning[0].value
