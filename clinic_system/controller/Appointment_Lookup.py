"""Small helpers shared by Add_ and Update_Appointment (patients / doctors tables)."""
# They convert a doctor's name into an ID and find / create / edit a patient record.

# Finds a doctor's ID from the doctor's name.
# The appointments table stores doctor_id (a number), so the typed name must be converted first.
def get_doctor_id(cursor, doctor_name):
    cursor.execute("SELECT doctor_id FROM doctors WHERE doctor_name = %s", (doctor_name,))
    row = cursor.fetchone()
    if row is None:
        raise LookupError(f"Doctor '{doctor_name}' is not registered in the clinic.")
    return row["doctor_id"]


def get_or_create_patient(cursor, appt):
    """A patient is identified by first name + last name + email.
    Existing patient -> reuse the ID (and refresh gender/age/contact number).
    New patient      -> insert and return the new ID."""
    cursor.execute(
        "SELECT patient_id FROM patients WHERE first_name = %s AND last_name = %s AND email = %s",
        (appt.get('first_name'), appt.get('last_name'), appt.get('email')),
    )
    row = cursor.fetchone()
    if row:
        cursor.execute(
            "UPDATE patients SET gender = %s, age = %s, contact_number = %s WHERE patient_id = %s",
            (appt.get('gender'), appt.get('age'), appt.get('contact_number'), row["patient_id"]),
        )
        return row["patient_id"]
    cursor.execute(
        "INSERT INTO patients (first_name, last_name, gender, age, email, contact_number) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (appt.get('first_name'), appt.get('last_name'), appt.get('gender'),
         appt.get('age'), appt.get('email'), appt.get('contact_number')),
    )
    return cursor.lastrowid


def update_patient(cursor, patient_id, appt):
    """Edit the patient that is already linked to the appointment.
    Fixing a typo in the name or email changes this one record instead of
    creating (or switching to) a different patient."""
    cursor.execute(
        "UPDATE patients SET first_name = %s, last_name = %s, gender = %s, age = %s, "
        "email = %s, contact_number = %s WHERE patient_id = %s",
        (appt.get('first_name'), appt.get('last_name'), appt.get('gender'),
         appt.get('age'), appt.get('email'), appt.get('contact_number'), patient_id),
    )
