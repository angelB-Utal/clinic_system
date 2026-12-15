import pymysql
from fastapi import HTTPException
# ROLE: API step for POST /appointments (book an appointment).
# Calls the Add_Appointment controller and turns database errors into proper HTTP errors.
from model.Appointment import Appointment
from controller.Add_Appointment import Add_Appointment

# Called by the POST /appointments route. 'appointment' is the validated AppointmentInfo.
def create_appointment(db, appointment):
    model = Appointment.from_dict(appointment.model_dump())
    try: # Run the insert; the except blocks below convert failures into HTTP errors.
        # Hand the data (as a dictionary) to the controller, which inserts it into MySQL.
        Add_Appointment(db).add_appointment(model.to_dict())
    except LookupError as e:# The doctor's name is not registered -> HTTP 422 (Unprocessable).
        raise HTTPException(status_code=422, detail=str(e))
    except pymysql.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="That doctor is already booked at that date and time.",
        )
    except pymysql.err.DataError as e:
        raise HTTPException(status_code=422, detail=f"Invalid date/time value: {e}")
    return {"Success": True, "Message": "Appointment added"}
