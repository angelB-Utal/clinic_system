from model.Mydatabase import Mydatabase
# ROLE: CONTROLLER for deleting an appointment.
class Delete_Appointment:
    def __init__(self, db: Mydatabase = None):
        self.db = db or Mydatabase()
    # Deletes one appointment by its ID.
    def delete_appointment(self, appointment_id):
        connection = self.db.connect()
        try:
            # try / except lets us undo the delete if something goes wrong.
            with connection.cursor() as cursor:
                cursor.execute( # The %s placeholder is filled with the appointment ID safely.
                    "DELETE FROM appointments WHERE appointment_id = %s",
                    (appointment_id,),
                )
                rowcount = cursor.rowcount
            connection.commit()
        except Exception: # Something failed -> undo, then re-raise so the API can report it.
            connection.rollback()
            raise
        if rowcount == 0:
            return {"Success": False, "Error": f"Appointment ID {appointment_id} not found"}
        return {"Success": True, "Message": "Appointment deleted successfully"}
