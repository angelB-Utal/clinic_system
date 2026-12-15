from datetime import timedelta
from model.Person import Person
#ROLE: The MODEL: one Appointment = the patient (inherited from Person) + the booking details

def _format_time(value):
    """MySQL TIME comes back from pymysql as a timedelta; normalise to HH:MM."""
    if value is None:
        return None
    if isinstance(value, timedelta):
        total = int(value.total_seconds())
        return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"
    return str(value)[:5]

# 'Appointment(Person)' = inherits Person, so it automatically has first_name, last_name,
# gender, age, email and contact_number. The fields added here describe the booking.
class Appointment(Person):
    """The Person part is the patient; the rest describes the booking."""

    # Constructor: every field defaults to None, so the same class works for adding, updating and displaying.
    # super().__init__(...) hands the patient fields up to Person; the rest are saved below.
    def __init__(self, appointment_id=None, first_name=None, last_name=None,
                 gender=None, age=None, email=None, contact_number=None,
                 doctor=None, checkup_type=None, appointment_date=None,
                 appointment_time=None, reason=None, status=None,
                 date_created=None):
        super().__init__(first_name, last_name, gender, age, email, contact_number)
        self._appointment_id = appointment_id
        self._doctor = doctor
        self._checkup_type = checkup_type
        self._appointment_date = appointment_date
        self._appointment_time = appointment_time
        self._reason = reason
        self._status = status
        self._date_created = date_created

    @property
    def appointment_id(self):
        return self._appointment_id

    @appointment_id.setter
    def appointment_id(self, value):
        self._appointment_id = value

    @property
    def doctor(self):
        return self._doctor

    @doctor.setter
    def doctor(self, value):
        self._doctor = value

    @property
    def checkup_type(self):
        return self._checkup_type

    @checkup_type.setter
    def checkup_type(self, value):
        self._checkup_type = value

    @property
    def appointment_date(self):
        return self._appointment_date

    @appointment_date.setter
    def appointment_date(self, value):
        self._appointment_date = value

    @property
    def appointment_time(self):
        return self._appointment_time

    @appointment_time.setter
    def appointment_time(self, value):
        self._appointment_time = value

    @property
    def reason(self):
        return self._reason

    @reason.setter
    def reason(self, value):
        self._reason = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        self._status = value

    @property
    def date_created(self):
        return self._date_created

    @date_created.setter
    def date_created(self, value):
        self._date_created = value

    # Converts the object into a plain dictionary so it can be sent as JSON through the API,
    # or loaded into a Pandas DataFrame for the report. Dates become text and the time becomes HH:MM.
    def to_dict(self):
        return {
            'appointment_id': self.appointment_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'gender': self.gender,
            'age': self.age,
            'email': self.email,
            'contact_number': self.contact_number,
            'doctor': self.doctor,
            'checkup_type': self.checkup_type,
            'appointment_date': str(self.appointment_date) if self.appointment_date else None,
            'appointment_time': _format_time(self.appointment_time),
            'reason': self.reason,
            'status': self.status,
            'date_created': str(self.date_created) if self.date_created else None,
        }

    # Does the reverse: builds an Appointment from a dictionary (a database row or JSON data).
    # @staticmethod = it is called on the class itself, Appointment.from_dict(data); no object needed.
    # data.get('key') returns None when the key is missing instead of crashing.
    @staticmethod
    def from_dict(data):
        return Appointment(
            appointment_id=data.get('appointment_id'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            gender=data.get('gender'),
            age=data.get('age'),
            email=data.get('email'),
            contact_number=data.get('contact_number'),
            doctor=data.get('doctor'),
            checkup_type=data.get('checkup_type'),
            appointment_date=data.get('appointment_date'),
            appointment_time=data.get('appointment_time'),
            reason=data.get('reason'),
            status=data.get('status'),
            date_created=data.get('date_created'),
        )
