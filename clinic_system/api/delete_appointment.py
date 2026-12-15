from fastapi import HTTPException# HTTPException sends an error status (404) back to the caller.
# ROLE: API step for DELETE /appointments/<id> (delete an appointment).
# Calls the Delete_Appointment controller.
from controller.Delete_Appointment import Delete_Appointment
# The controller that deletes from MySQL.

# Called by the DELETE route with the appointment ID from the URL.
def delete_appointment(db, appointment_id):
    result = Delete_Appointment(db).delete_appointment(appointment_id)
    # The controller deletes the row and returns a result dictionary.

    if not result.get("Success"):# Nothing was deleted because the ID does not exist -> HTTP 404.
        raise HTTPException(status_code=404, detail=result["Error"])
    return result
