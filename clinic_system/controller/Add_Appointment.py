from model.Mydatabase import Mydatabase
from controller.Appointment_Lookup import get_doctor_id, get_or_create_patient
# ROLE: CONTROLLER for booking (INSERT) a new appointment.
# Called by api/create_appointment.py. Talks to MySQL through Mydatabase.
class Add_Appointment:
    def __init__(self, db: Mydatabase = None):
        self.db = db or Mydatabase()

    def add_appointment(self, appt):
        connection = self.db.connect()
        try:# try / except lets the user undo everything if any step fails.
            with connection.cursor() as cursor:  # A cursor is the object that runs SQL commands; 'with' closes it automatically.
                doctor_id = get_doctor_id(cursor, appt.get('doctor'))
                # Step 1: convert the doctor's name into doctor_id (error if that doctor is not registered).
                patient_id = get_or_create_patient(cursor, appt)
                # Step 2: get the patient's ID (an existing patient is reused, a new one is inserted).# Step 3: insert the appointment row that links the patient and the doctor.
                # If that doctor is already booked at the same date and time, MySQL's unique key raises
                # IntegrityError, which the API reports as HTTP 409.

                cursor.execute(
                    "INSERT INTO appointments(patient_id, doctor_id, checkup_type, "
                    "appointment_date, appointment_time, reason, status) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (
                        patient_id,
                        doctor_id,
                        appt.get('checkup_type'),
                        appt.get('appointment_date'),
                        appt.get('appointment_time'),
                        appt.get('reason'),
                        appt.get('status') or 'Scheduled',
                    ),
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        return {"Success": True, "Message": "Appointment added"}
