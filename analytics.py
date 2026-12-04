"""Weekly totals and CSV export."""
import csv
import io
from datetime import timedelta


def weekly_totals(workouts):
    """Group workouts by Monday, including zero totals between recorded weeks."""
    totals = {}
    for workout in workouts:
        monday = workout.date - timedelta(days=workout.date.weekday())
        if monday not in totals:
            totals[monday] = {'Workouts': 0, 'Minutes': 0}
        totals[monday]['Workouts'] += 1
        totals[monday]['Minutes'] += workout.minutes
    if not totals:
        return []
    result = []
    week = min(totals)
    last_week = max(totals)
    while week <= last_week:
        result.append({'Week starting': week.isoformat(),
                       **totals.get(week, {'Workouts': 0, 'Minutes': 0})})
        week += timedelta(days=7)
    return result


def workouts_to_csv(workouts):
    """Create a CSV download from the selected workouts."""
    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['Date', 'Workout type', 'Minutes', 'Notes'])
    for workout in workouts:
        # Keep spreadsheet programs from treating notes as formulas.
        notes = workout.notes
        if notes.lstrip().startswith(('=', '+', '-', '@')):
            notes = "'" + notes
        writer.writerow([workout.date.isoformat(), workout.workout_type,
                         workout.minutes, notes])
    return output.getvalue()
