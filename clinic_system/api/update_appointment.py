import pymysql# pymysql is needed to recognise the database's IntegrityError.
from fastapi import HTTPException# HTTPException sends an error status (404, 409, 422) back to the caller.
# ROLE: API step for PUT /appointments/<id> (update an appointment).
# Calls the Update_Appointment controller and turns problems into HTTP errors.
from controller.Update_Appointment import Update_Appointment

# Called by the PUT route with the appointment ID (from the URL) and the validated new data.
def update_appointment(db, appointment_id, appointment):
    data = appointment.model_dump()
    data["appointment_id"] = appointment_id
    # Put the ID from the URL into the data so the controller knows which record to change.
    try:# Run the update; the except blocks convert failures into HTTP errors.
        result = Update_Appointment(db).update_appointment(data)
    except LookupError as e: # The doctor's name is not registered -> HTTP 422.
        raise HTTPException(status_code=422, detail=str(e))
    except pymysql.IntegrityError:
        raise HTTPException(
            status_code=409,# That doctor is already booked at that date and time -> HTTP 409.
            detail="That doctor is already booked at that date and time.",
        )
    if not result.get("Success"):
        raise HTTPException(status_code=404, detail=result["Error"])
    return result
# The controller said the ID does not exist -> HTTP 404.