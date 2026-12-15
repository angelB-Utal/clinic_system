# ROLE: VIEW helpers shared by the menu files: the settings, asking the user for input,
# and printing results. Nothing here talks to the API; it only reads input and prints.
from model.Appointment import Appointment
# Appointment is used to hold and print the data returned by the API.

BASE_URL = "http://127.0.0.1:8000"   # where main.py runs the FastAPI service

CHECKUP_TYPES = ["Annual Physical", "Blood Pressure Check", "Lab Work Review",
                 "Vaccination", "Follow-up"]  # keep in sync with CheckupType in api/app_api.py

# Show All Appointments table: True = narrow table (about 80 characters) that will not wrap
# in a small console; False = full names and full check-up types (about 100 characters).
COMPACT_TABLE = True
SHORT_CHECKUP = {"Annual Physical": "Physical", "Blood Pressure Check": "BP Check",
                 "Lab Work Review": "Lab Review"}


# ---------- showing data ----------

def print_appointment(model: Appointment):
    print(
        f"Appointment ID: {model.appointment_id}\n"
        f"Patient: {model.first_name} {model.last_name}\n"
        f"Gender: {model.gender}\n"
        f"Age: {model.age}\n"
        f"Email: {model.email}\n"
        f"Contact Number: {model.contact_number}\n"
        f"Doctor: {model.doctor}\n"
        f"Check-up Type: {model.checkup_type}\n"
        f"Date: {model.appointment_date}\n"
        f"Time: {model.appointment_time}\n"
        f"Reason: {model.reason}\n"
        f"Status: {model.status}\n"
        f"Date Created: {model.date_created}\n"
    )


# Converts the HTTP reply into Python data.
# If the reply is not valid JSON it returns an error dictionary instead of crashing.
def safe_json(response):
    try:
        return response.json()
    except ValueError:
        return {"error": f"HTTP {response.status_code}: {response.text or 'no body'}"}


def print_result(data):
    """Show an API reply: a readable error (404 / 409 / 422 ...) or the normal result."""
    if isinstance(data, dict) and ("detail" in data or "error" in data):
        detail = data.get("detail", data.get("error"))
        if isinstance(detail, list):          # FastAPI field-validation errors (HTTP 422)
            detail = "; ".join(
                f"{'.'.join(str(x) for x in d.get('loc', [])[1:])}: {d.get('msg')}"
                for d in detail)
        print(f"\nError: {detail}\n")
    else:
        print("\nResult:", data, "\n")


# Prints rows as a neat text table.
# aligns = 'l', 'c' or 'r' (left / center / right) for each column.
def print_table(headers, rows, aligns=None):
    """Print rows as a text table. aligns: one of 'l', 'c', 'r' per column."""
    aligns = aligns or ["l"] * len(headers)
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows))
              for i, h in enumerate(headers)]

    def fit(text, width, align):
        text = str(text)
        return text.rjust(width) if align == "r" else \
               text.center(width) if align == "c" else text.ljust(width)

    header = " " + " | ".join(str(h).center(w) for h, w in zip(headers, widths)) + " |"
    divider = "+".join("-" * (w + 2) for w in widths) + "+"
    print(header)
    print(divider)
    for r in rows:
        print(" " + " | ".join(fit(c, w, a) for c, w, a in zip(r, widths, aligns)) + " |")
    print(divider)


# ---------- asking the user ----------

# Keeps asking until the user types a whole number.
def ask_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")


# Shows the numbered check-up
# list and returns the chosen one; repeats until the number is valid.
def ask_checkup_type():
    print("Select check-up type:")
    for number, name in enumerate(CHECKUP_TYPES, start=1):
        print(f"  {number}] {name}")
    while True:
        choice = ask_int("Enter choice: ")
        if 1 <= choice <= len(CHECKUP_TYPES):
            return CHECKUP_TYPES[choice - 1]
        print("Please pick a number from the list.")


# Reads text, trims spaces and Capitalises
# Each Word ('male' -> 'Male') so it matches the allowed values.
def ask_title(prompt):
    return str(input(prompt)).strip().title()


# Asks for every field one by
# one and returns them as an Appointment object. Used by Book and Update.
def ask_appointment_details(appointment_id=None):
    return Appointment(
        appointment_id=appointment_id,
        first_name=input("Enter patient first name: "),
        last_name=input("Enter patient last name: "),
        gender=ask_title("Enter gender (Male, Female, Other): "),
        age=ask_int("Enter age: "),
        email=input("Enter email: "),
        contact_number=input("Enter contact number: "),
        doctor=input("Enter doctor name: "),
        checkup_type=ask_checkup_type(),
        appointment_date=input("Enter appointment date (YYYY-MM-DD): "),
        appointment_time=input("Enter appointment time (HH:MM, 24h): "),
        reason=input("Enter reason for visit: "),
        status=ask_title("Enter status (Scheduled, Completed, Cancelled): ") or "Scheduled",
    )
