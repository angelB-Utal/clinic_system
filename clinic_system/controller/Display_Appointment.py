from model.Mydatabase import Mydatabase

# Joins the 3 tables back into one flat row, so the API/model/report see the same fields as before.
BASE_SELECT = (
    "SELECT a.appointment_id, p.first_name, p.last_name, p.gender, p.age, p.email, "
    "p.contact_number, d.doctor_name AS doctor, a.checkup_type, a.appointment_date, "
    "a.appointment_time, a.reason, a.status, a.date_created "
    "FROM appointments a "
    "JOIN patients p ON a.patient_id = p.patient_id "
    "JOIN doctors d ON a.doctor_id = d.doctor_id "
)

class Display_Appointment:
    def __init__(self, db: Mydatabase = None):
        self.db = db or Mydatabase()
    # Returns EVERY appointment ordered by date, then time. Used by 'Show All' and by the report.
    def get_all_appointments(self):
        connection = self.db.connect()
        with connection.cursor() as cursor:
            cursor.execute(BASE_SELECT + "ORDER BY a.appointment_date, a.appointment_time")
            rows = cursor.fetchall()
        connection.commit()  # end the read transaction so later reads see fresh data
        return rows

    # Returns ONE appointment by its ID, or None if it does not exist.
    def get_appointment(self, appointment_id):
        connection = self.db.connect()
        with connection.cursor() as cursor:
            cursor.execute(BASE_SELECT + "WHERE a.appointment_id = %s", (appointment_id,))
            row = cursor.fetchone()
        connection.commit()
        return row

    # Returns one doctor's appointments on one date, ordered by time (the doctor's daily schedule).
    def get_by_doctor_and_date(self, doctor, appointment_date):
        connection = self.db.connect()
        with connection.cursor() as cursor:
            cursor.execute(
                BASE_SELECT + "WHERE d.doctor_name = %s AND a.appointment_date = %s "
                "ORDER BY a.appointment_time",
                (doctor, appointment_date),
            )
            rows = cursor.fetchall()
        connection.commit()
        return rows
