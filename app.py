"""Run with: uv run streamlit run app.py."""
import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
import streamlit as st
from analytics import weekly_totals, workouts_to_csv
from database import WorkoutStore
from models import Workout, WORKOUT_TYPES

st.set_page_config(page_title='RoundLog', page_icon='🥊', layout='wide')
st.title('🥊 RoundLog')
st.caption('Your training, one round at a time.')

path = os.environ.get('ROUNDLOG_DB', str(Path(__file__).parent / 'data' / 'roundlog.db'))
try:
    store = WorkoutStore(path)
except (sqlite3.Error, OSError):
    st.error('The workout file could not be opened. Check the folder permissions.')
    st.stop()

with st.sidebar:
    st.header('Add a workout')
    with st.form('workout_form'):
        day = st.date_input('Workout date', value=date.today(), key='workout_date')
        kind = st.selectbox('Workout type', WORKOUT_TYPES, key='workout_type')
        minutes = st.number_input('Minutes trained', value=30, step=1, key='minutes')
        notes = st.text_area('Notes (optional)', key='notes')
        submitted = st.form_submit_button('Save workout')
    if submitted:
        try:
            workout = Workout(day, kind, minutes, notes)
            store.add_workout(workout)
        except ValueError as error:
            st.error(str(error))
        except sqlite3.Error:
            st.error('The workout could not be saved. Please try again.')
        else:
            st.success('Workout saved!')
    st.caption('Workouts are saved on this computer. The weekly view starts on Monday.')

try:
    all_workouts = store.get_workouts()
except sqlite3.Error:
    st.error('The saved workouts could not be loaded.')
    st.stop()

st.subheader('This week')
monday = date.today() - timedelta(days=date.today().weekday())
this_week = [w for w in all_workouts if monday <= w.date <= monday + timedelta(days=6)]
left, right = st.columns(2)
left.metric('Workouts this week', len(this_week))
right.metric('Minutes this week', sum(w.minutes for w in this_week))

st.subheader('Find workouts')
col1, col2, col3 = st.columns(3)
selected_type = col1.selectbox('Filter by type', ['All types', *WORKOUT_TYPES], key='filter_type')
earliest = min((w.date for w in all_workouts), default=date.today())
latest = max([date.today(), *(w.date for w in all_workouts)])
start = col2.date_input('From', value=earliest, key='filter_start')
end = col3.date_input('To', value=latest, key='filter_end')
if start > end:
    st.warning('From date must be before or equal to To date.')
    st.stop()
try:
    workouts = store.get_workouts(None if selected_type == 'All types' else selected_type, start, end)
except sqlite3.Error:
    st.error('The workouts could not be loaded. Please try again.')
    st.stop()

st.caption('The list and chart below use your filters. This week totals above use all workout types.')
a, b = st.columns(2)
a.metric('Matching workouts', len(workouts))
b.metric('Matching minutes', sum(w.minutes for w in workouts))
if workouts:
    rows = [{'Date': w.date.isoformat(), 'Type': w.workout_type,
             'Minutes': w.minutes, 'Notes': w.notes} for w in workouts]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.download_button('Download matching workouts as CSV', workouts_to_csv(workouts),
                       file_name='roundlog_workouts.csv', mime='text/csv')
    st.subheader('Weekly progress')
    summary = pd.DataFrame(weekly_totals(workouts)).set_index('Week starting')
    chart_value = st.radio('Compare weeks by', ['Minutes', 'Workouts'], horizontal=True)
    st.bar_chart(summary[[chart_value]])
    st.dataframe(summary, use_container_width=True)
else:
    st.info('No workouts match yet. Add a workout or change the filters.')
