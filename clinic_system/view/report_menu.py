import os
import sys
# sys: detects the operating system so the right "open file" command is used.
import subprocess
import requests # requests: sends the HTTP call to the FastAPI service.
# ROLE: VIEW for menu option 7 (reports).
# View -> FastAPI -> Controller -> MySQL -> Model -> Controller -> View
from view.menu_helpers import BASE_URL, safe_json


class Report_Menu:

    # Asks the API for the report (GET /reports/appointments).
    # Returns the report data, or None after printing the error message.
    def _load_report(self):
        response = requests.get(f"{BASE_URL}/reports/appointments")
        data = safe_json(response)
        if not isinstance(data, dict) or not data.get("Success"):
            message = data.get("Error", data) if isinstance(data, dict) else data
            print("\n", message, "\n")
            return None
        return data

    def show_summary(self, report):
        print("\n===APPOINTMENT SUMMARY===")
        for label, value in report["summary"].items():
            print(f"{label}: {value}")
        print()

    # Opens a saved image or PDF in the computer's default program,
    # using the right command for Windows, Mac or Linux.
    def _open_figure(self, path):
        """Open the saved graph in the system's default image viewer."""
        try:
            if sys.platform.startswith("win"):
                os.startfile(os.path.abspath(path))
            elif sys.platform == "darwin":
                subprocess.run(["open", path], check=False)
            else:
                subprocess.run(["xdg-open", path], check=False)
        except Exception as e:
            print(f"(Could not open the image automatically: {e})")

    # Prints one graph's title, description, analysis and file path, then opens the PNG image.
    def show_chart(self, chart):
        print(f"\n==={chart['title'].upper()}===")
        print("Description:", chart["description"])
        print("Analysis:", chart.get("analysis", ""))
        print("Figure file:", chart["file"], "\n")
        self._open_figure(chart["file"])

    # Prints where the PDF was saved and opens it. If the API sent no PDF path it says so.
    def open_pdf(self, report):
        path = report.get("pdf")
        if not path:
            print("\nNo PDF was generated.\n")
            return
        print(f"\nPDF report saved: {os.path.abspath(path)}\n")
        self._open_figure(path)

    # MENU 7: loads the report once, then shows the report submenu.
    # The option numbers are calculated from the number of graphs:
    # 1 = summary, 2.. = the graphs, then 'Show All', the PDF option, and Back.
    def reports_menu(self):
        report = self._load_report()
        if report is None:
            return
        charts = report["charts"]
        show_all = len(charts) + 2   # option after the charts
        pdf_opt = len(charts) + 3
        back = len(charts) + 4
        while True:
            print("===APPOINTMENT REPORTS===")
            print("1] Summary (text)")
            for number, chart in enumerate(charts, start=2):
                print(f"{number}] {chart['title']}")
            print(f"{show_all}] Show All (summary + {len(charts)} graphs)")
            print(f"{pdf_opt}] Export / Open PDF Report (summary + graphs + full details)")
            print(f"{back}] Back")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                self.show_summary(report)
            elif choice.isdigit() and 2 <= int(choice) < show_all:
                self.show_chart(charts[int(choice) - 2])
            elif choice == str(show_all):
                self.show_summary(report)
                for chart in charts:
                    self.show_chart(chart)
            elif choice == str(pdf_opt):
                self.open_pdf(report)
            elif choice == str(back):
                return
            else:
                print("\n===INVALID INPUT===\n")
