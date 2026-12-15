from model.Appointment import Appointment
from controller.Display_Appointment import Display_Appointment# The Controller that reads the appointments from MySQL.
from controller.Report_Appointment import Report_Appointment# The Controller that does the NumPy / Pandas work and builds the PDF.
# ROLE: API step for GET /reports/appointments. It runs the whole READ REPORT flow.
# View -> FastAPI -> Controller -> MySQL -> Controller -> Model -> Controller (NumPy, Pandas,
# Matplotlib, Seaborn) -> View (summary, 6 graphs with description + analysis, figure files, PDF).

def generate_report(db):# Called by the GET /reports/appointments route. Returns the report as a dictionary (sent as JSON).
    # Controller -> MySQL (XAMPP)
    rows = Display_Appointment(db).get_all_appointments()
    # Step 1 (Controller -> MySQL): fetch every appointment as one flat joined row.
    # Model
    # Step 2 (Model): convert each row into a clean dictionary.
    records = [Appointment.from_dict(row).to_dict() for row in rows]
    # Controller (NumPy / Pandas / Matplotlib / Seaborn)
    # Step 3 (Controller): load the records into a Pandas DataFrame.
    report = Report_Appointment(records)
    if report.is_empty():
        return {"Success": False, "Error": "No appointment records available for a report."}
    summary = report.summary()
    charts = report.all_charts()         # 6 graphs, each with description + analysis + figure file
    pdf_file = report.export_pdf(summary, charts)   # summary + graphs + full detail in one PDF
    return {
        "Success": True,
        "summary": summary,
        "charts": charts,
        "pdf": pdf_file,
    }