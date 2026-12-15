import sys
# sys: provides sys.exit() to close the program.
# ROLE: VIEW entry point. Shows the main menu and hands each option to the file that handles it:
#   options 1-6 -> view/appointment_menu.py      option 7 -> view/report_menu.py
# (shared input/print helpers live in view/menu_helpers.py)
from view.appointment_menu import Appointment_Menu
from view.report_menu import Report_Menu


class Menu:
    def __init__(self):
        self.appointments = Appointment_Menu()
        self.reports = Report_Menu()

    # ---------- menu loop ----------
    def show_menu(self):
        while True:
            print("===GENERAL CHECK-UP CLINIC===")
            print("1] Book Appointment")
            print("2] Show All Appointments")
            print("3] Search Appointment by ID")
            print("4] View Doctor's Schedule")
            print("5] Update Appointment")
            print("6] Delete Appointment")
            print("7] Reports")
            print("8] Exit")
            choice = input("Enter your choice: ")

            if choice == "1":
                self.appointments.add_appointment()
            elif choice == "2":
                self.appointments.display_all_appointments()
            elif choice == "3":
                self.appointments.display_appointment()
            elif choice == "4":
                self.appointments.display_doctor_schedule()
            elif choice == "5":
                self.appointments.update_appointment()
            elif choice == "6":
                self.appointments.delete_appointment()
            elif choice == "7":
                self.reports.reports_menu()
            elif choice == "8":
                print("\nThank you for using the system!")
                sys.exit()
            else:
                print("\n===INVALID INPUT===\n")
