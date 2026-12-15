class Person:
    # ROLE: The parent (base) class. It describes a PERSON, which in this system is the PATIENT.
    def __init__(self, first_name=None, last_name=None, gender=None,
                 age=None, email=None, contact_number=None):
        self._first_name = first_name
        self._last_name = last_name
        self._gender = gender
        self._age = age
        self._email = email
        self._contact_number = contact_number

    @property
    def first_name(self):
        return self._first_name

    @first_name.setter
    def first_name(self, value):
        self._first_name = value

    @property
    def last_name(self):
        return self._last_name

    @last_name.setter
    def last_name(self, value):
        self._last_name = value

    @property
    def gender(self):
        return self._gender

    @gender.setter
    def gender(self, value):
        self._gender = value

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        self._age = value

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        self._email = value

    @property
    def contact_number(self):
        return self._contact_number

    @contact_number.setter
    def contact_number(self, value):
        self._contact_number = value
