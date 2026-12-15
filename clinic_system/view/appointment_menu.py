import requests # requests: sends the HTTP calls to the FastAPI service.
# ROLE: VIEW for menu options 1 to 6 (book, show all, search, doctor schedule, update, delete).
# Each method asks the user for input, calls the API, and prints the reply.
from model.Appointment import Appointment
from view.menu_helpers import (
    BASE_URL, COMPACT_TABLE, SHORT_CHECKUP,
    ask_int, ask_appointment_details,
    print_appointment, print_result, print_table, safe_json,
)


class Appointment_Menu:

    # MENU 1: asks for the details and sends POST /appointments.
    def add_appointment(self):
        print("\n===BOOK APPOINTMENT===")
        model = ask_appointment_details()
        data = model.to_dict()
        data.pop('appointment_id', None)
        data.pop('date_created', None)
        response = requests.post(f"{BASE_URL}/appointments", json=data)
        print_result(safe_json(response))

    # MENU 2: GET /appointments, then show the results as a table sorted by ID.
    def display_all_appointments(self):
        print("\n===APPOINTMENT RECORDS===\n")
        response = requests.get(f"{BASE_URL}/appointments")
        data = safe_json(response)
        if isinstance(data, list):
            if not data:
                print("No records found.\n")
                return
            data = sorted(data, key=lambda r: r["appointment_id"])   # list in ID order
            headers = ["ID", "Patient", "Doctor", "Check-up", "Date", "Time", "Status"]
            aligns = ["r", "l", "l", "l", "c", "c", "c"]
            rows = []
            for row in data:
                a = Appointment.from_dict(row)
                patient = f"{a.first_name} {a.last_name}"
                doctor = a.doctor
                checkup = a.checkup_type
                if COMPACT_TABLE:
                    patient = f"{a.first_name[:1]}. {a.last_name}"
                    doctor = doctor.replace("Dr. ", "", 1)
                    checkup = SHORT_CHECKUP.get(checkup, checkup)
                rows.append([a.appointment_id, patient, doctor, checkup,
                             a.appointment_date, a.appointment_time, a.status])
            print_table(headers, rows, aligns)
            print(f"\nTotal: {len(rows)} appointment(s)\n")
        else:
            print_result(data)

    # MENU 3: asks for an ID and sends GET /appointments/<id>.
    def display_appointment(self):
        print("\n===SEARCHING RECORD===")
        appointment_id = ask_int("Enter appointment ID: ")
        response = requests.get(f"{BASE_URL}/appointments/{appointment_id}")
        data = safe_json(response)
        if "appointment_id" in data:
            print_appointment(Appointment.from_dict(data))
        else:
            print_result(data)

    # MENU 4: asks for a doctor
    # name and a date, then GET /appointments/doctor/<name>/<date>.
    def display_doctor_schedule(self):
        print("\n===DOCTOR SCHEDULE===")
        doctor = input("Enter doctor name: ").strip()
        date = input("Enter date (YYYY-MM-DD): ").strip()
        response = requests.get(f"{BASE_URL}/appointments/doctor/{doctor}/{date}")
        data = safe_json(response)
        if isinstance(data, list):
            if not data:
                print("\nNo appointments for that doctor on that date.\n")
                return
            for row in data:
                print_appointment(Appointment.from_dict(row))
        else:
            print_result(data)

    # MENU 5: asks for the ID and the new details, then sends PUT /appointments/<id>.
    def update_appointment(self):
        print("\n===UPDATE APPOINTMENT===")
        appointment_id = ask_int("Enter appointment ID: ")
        model = ask_appointment_details(appointment_id)
        data = model.to_dict()
        data.pop('date_created', None)
        response = requests.put(f"{BASE_URL}/appointments/{appointment_id}", json=data)
        print_result(safe_json(response))

    # MENU 6: asks for an ID and sends DELETE /appointments/<id>.
    def delete_appointment(self):
        print("\n===DELETE APPOINTMENT===")
        appointment_id = ask_int("Enter appointment ID: ")
        response = requests.delete(f"{BASE_URL}/appointments/{appointment_id}")
        print_result(safe_json(response))
