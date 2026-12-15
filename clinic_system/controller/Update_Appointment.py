from model.Mydatabase import Mydatabase
from controller.Appointment_Lookup import get_doctor_id, update_patient
# ROLE: CONTROLLER for updating an existing appointment (and the patient linked to it).
class Update_Appointment:
    def __init__(self, db: Mydatabase = None):
        self.db = db or Mydatabase()

    # 'appt' holds the new values plus the appointment_id of the record to change.
    def update_appointment(self, appt):
        appointment_id = appt.get('appointment_id')
        connection = self.db.connect()
        # Get the open MySQL connection.
        try:  # The cursor runs the SQL commands.
            with connection.cursor() as cursor:
                cursor.execute( # Step 1: make sure the appointment exists and find which patient it belongs to.
                    "SELECT patient_id FROM appointments WHERE appointment_id = %s",
                    (appointment_id,),
                )
                current = cursor.fetchone()
                if current is None: # No such appointment -> release the transaction and report 'not found'.
                # The API layer turns this result into HTTP 404.
                    connection.rollback()
                    return {"Success": False, "Error": f"Appointment ID {appointment_id} not found"}

                doctor_id = get_doctor_id(cursor, appt.get('doctor'))
                # Edit the patient this appointment already belongs to (no new patient row).
                update_patient(cursor, current["patient_id"], appt)
                cursor.execute(
                    "UPDATE appointments SET doctor_id = %s, checkup_type = %s, "
                    "appointment_date = %s, appointment_time = %s, reason = %s, status = %s "
                    "WHERE appointment_id = %s",
                    (
                        doctor_id,
                        appt.get('checkup_type'),
                        appt.get('appointment_date'),
                        appt.get('appointment_time'),
                        appt.get('reason'),
                        appt.get('status'),
                        appointment_id,
                    ),
                )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        return {"Success": True, "Message": "Appointment updated successfully"}
