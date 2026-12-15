from fastapi import HTTPException
# ROLE: API steps for the three GET routes that read appointments.
# Calls the Display_Appointment controller and returns clean dictionaries.
from model.Appointment import Appointment
from controller.Display_Appointment import Display_Appointment# The controller that runs the SELECT queries.

# Helper: turns a list of database rows into a list of clean dictionaries
# (the model formats the time and date so they can be sent as JSON).
def _to_dicts(rows):
    return [Appointment.from_dict(row).to_dict() for row in rows]

# GET /appointments -> all appointments.
def display_appointments(db):
    return _to_dicts(Display_Appointment(db).get_all_appointments())

# GET /appointments/<id> -> one appointment.
def display_appointment(db, appointment_id):
    row = Display_Appointment(db).get_appointment(appointment_id)
    if not row:
        raise HTTPException(status_code=404, detail=f"Appointment ID {appointment_id} not found")
    return Appointment.from_dict(row).to_dict()

# GET /appointments/doctor/<doctor>/<date> -> that doctor's bookings for the day
# (an empty list when there are none).
def display_doctor_schedule(db, doctor, appointment_date):
    rows = Display_Appointment(db).get_by_doctor_and_date(doctor, appointment_date)
    return _to_dicts(rows)
