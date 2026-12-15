# ROLE: The FastAPI web service: defines the web addresses (routes) the menu calls.
# Each route validates the incoming data and hands the work to a small file in the api folder.
from fastapi import FastAPI# FastAPI: the framework that turns Python functions into web addresses (routes).
from pydantic import BaseModel, ConfigDict, Field# Pydantic: checks that incoming data has the right type and format before our code sees it.
from typing import Literal, Optional# Literal = only these exact values are allowed;  Optional = may be missing (None).
from model.Mydatabase import Mydatabase# The database connection object that is shared by all routes.

# One small file per operation lives in the api folder; the routes below call them.
from api.create_appointment import create_appointment
from api.read_appointments import (
    display_appointments,
    display_appointment,
    display_doctor_schedule,
)
from api.update_appointment import update_appointment
from api.delete_appointment import delete_appointment
from api.read_report import generate_report

# The only values accepted for these fields. Anything else is rejected automatically with HTTP 422.
# (Keep CheckupType in sync with CHECKUP_TYPES in view/menu.py.)
CheckupType = Literal["Annual Physical", "Blood Pressure Check", "Lab Work Review", "Vaccination", "Follow-up"]
Gender = Literal["Male", "Female", "Other"]
Status = Literal["Scheduled", "Completed", "Cancelled"]

DATE_PATTERN = r"^\d{4}-\d{2}-\d{2}$"        # YYYY-MM-DD
TIME_PATTERN = r"^([01]\d|2[0-3]):[0-5]\d$"  # HH:MM (24h)

app = FastAPI(title="General Check-up Clinic - Appointment System", version="1.0")
# The FastAPI application. main.py runs it with uvicorn; its interactive docs are at http://127.0.0.1:8000/docs.

class AppointmentInfo(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    # The shape of an appointment sent to the API (the 'request body'), with the rules for each field.
    appointment_id: Optional[int] = None # appointment_id: optional, because the database creates it.
    # Field(...) adds limits: min_length / max_length for text, gt / le for number range (age 1 to 120),
    # pattern for the date and time format.
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    gender: Gender
    age: int = Field(gt=0, le=120)
    email: str = Field(min_length=1, max_length=100)
    contact_number: str = Field(min_length=1, max_length=20)
    doctor: str = Field(min_length=1, max_length=100)
    checkup_type: CheckupType
    appointment_date: str = Field(pattern=DATE_PATTERN)
    appointment_time: str = Field(pattern=TIME_PATTERN)
    reason: str = Field(min_length=1, max_length=255)
    status: Status = "Scheduled"
    date_created: Optional[str] = None

# Groups all the routes. Creating the class (last line of the file) registers every route.
class AppointmentAPIController:
    def __init__(self):
        self.app = app
        self.db = Mydatabase()
        self._register_routes()

    # Each @self.app.<method>(path) decorator links a web address to the function right below it:
    # POST = create,  GET = read,  PUT = update,  DELETE = delete.
    def _register_routes(self):
        @self.app.post("/appointments")
        def create(appointment: AppointmentInfo):
            return create_appointment(self.db, appointment)

        @self.app.get("/appointments")
        def read_all():
            return display_appointments(self.db)

        @self.app.get("/appointments/doctor/{doctor}/{appointment_date}")
        def read_doctor_schedule(doctor: str, appointment_date: str):
            return display_doctor_schedule(self.db, doctor, appointment_date)

        @self.app.get("/appointments/{appointment_id}")
        def read_one(appointment_id: int):
            return display_appointment(self.db, appointment_id)

        @self.app.put("/appointments/{appointment_id}")
        def update(appointment_id: int, appointment: AppointmentInfo):
            return update_appointment(self.db, appointment_id, appointment)

        @self.app.delete("/appointments/{appointment_id}")
        def delete(appointment_id: int):
            return delete_appointment(self.db, appointment_id)

        @self.app.get("/reports/appointments")
        def report():
            return generate_report(self.db)


api_controller = AppointmentAPIController()