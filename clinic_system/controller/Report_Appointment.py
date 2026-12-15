import os
import numpy as np
import pandas as pd
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Image, KeepTogether)

# ROLE: CONTROLLER for the report: prepares the data with Pandas, calculates the summary with NumPy,
# and builds the PDF (summary + 6 graphs with description and analysis + full detail table).
from controller.Chart_Appointment import Chart_Appointment


class Report_Appointment:
    """Turns the appointment records into a DataFrame, then the summary and the PDF report.
    The graphs live in Chart_Appointment."""

    def __init__(self, records, output_dir="reports"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.records = list(records)          # raw rows, used for the PDF detail table
        self.df = pd.DataFrame(records)

        if not self.df.empty:
            self.df["appointment_date"] = pd.to_datetime(
                self.df["appointment_date"], errors="coerce"
            )
            self.df["hour"] = pd.to_numeric(
                self.df["appointment_time"].str[:2], errors="coerce"
            )

        self.charts = Chart_Appointment(self.df, self.output_dir)

    def is_empty(self):
        return self.df.empty

    # ---------- summary ----------
    def summary(self):
        df = self.df
        total = len(df)
        cancelled = int((df["status"] == "Cancelled").sum())
        return {
            "Total appointments": total,
            "Scheduled": int((df["status"] == "Scheduled").sum()),
            "Completed": int((df["status"] == "Completed").sum()),
            "Cancelled": cancelled,
            "Cancellation rate": f"{cancelled / total * 100:.1f}%",
            "Busiest doctor": df["doctor"].value_counts().idxmax(),
            "Most common check-up": df["checkup_type"].value_counts().idxmax(),
            "Busiest hour": f"{int(df['hour'].mode()[0]):02d}:00",
            "Average patient age": round(float(np.mean(df["age"])), 1),
            "Median patient age": float(np.median(df["age"])),
        }

    # ---------- charts (drawn by Chart_Appointment) ----------
    def all_charts(self, show=False):
        return self.charts.all_charts(show)

    # ---------- PDF report ----------
    def export_pdf(self, summary, charts, filename="Appointment_Report.pdf"):
        """Write ONE pdf: summary -> each graph with description + analysis -> full detail table."""
        path = os.path.join(self.output_dir, filename)
        navy = colors.HexColor("#1F4E79")
        light = colors.HexColor("#FDE8F0")      # light pink rows
        pink = colors.HexColor("#F8B6CF")       # pink table header
        ss = getSampleStyleSheet()
        h1 = ParagraphStyle("h1", parent=ss["Heading1"], textColor=colors.black, fontSize=17, spaceAfter=6)
        h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=colors.black, fontSize=12, spaceAfter=3)
        body = ParagraphStyle("body", parent=ss["BodyText"], fontSize=10, leading=14, spaceAfter=6)
        title = ParagraphStyle("title", parent=ss["Title"], textColor=colors.black, fontSize=26, leading=30)
        cell = ParagraphStyle("cell", parent=ss["BodyText"], fontSize=7, leading=8.5)
        cellh = ParagraphStyle("cellh", parent=cell, textColor=colors.black, fontName="Helvetica-Bold")

        def footer(canvas, doc):
            canvas.saveState()
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(colors.black)
            canvas.drawString(12 * mm, 8 * mm, "General Check-up Clinic - Appointment Report")
            canvas.drawRightString(landscape(A4)[0] - 12 * mm, 8 * mm, f"Page {doc.page}")
            canvas.restoreState()

        def grid(data, widths, header_style=cellh, font=None):
            t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), pink),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light]),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E8A0BC")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]))
            return t

        story = []
        # --- cover + summary ---
        story += [Spacer(1, 25 * mm), Paragraph("General Check-up Clinic", title),
                  Paragraph("Appointment Report", title), Spacer(1, 6 * mm),
                  Paragraph(f"Generated {datetime.now():%d %B %Y, %H:%M} - "
                            f"{len(self.records)} appointment records",
                            ParagraphStyle("sub", parent=body, alignment=1, textColor=colors.black)),
                  Spacer(1, 10 * mm), Paragraph("1. Summary", h1)]
        rows = [[Paragraph("Measure", cellh), Paragraph("Value", cellh)]]
        rows += [[Paragraph(str(k), ParagraphStyle("c9", parent=cell, fontSize=10, leading=13)),
                  Paragraph(str(v), ParagraphStyle("c9", parent=cell, fontSize=10, leading=13))]
                 for k, v in summary.items()]
        story += [grid(rows, [90, 90]), PageBreak()]

        # --- one page per objective: graph + description + analysis ---
        story.append(Paragraph("2. Graphs, Descriptions and Analysis", h1))
        for i, c in enumerate(charts, start=1):
            block = [Paragraph(f"Objective {i}: {c['title']}", h2),
                     Image(c["file"], width=140 * mm, height=87.5 * mm),
                     Spacer(1, 2 * mm),
                     Paragraph("<b>Description.</b> " + c["description"], body),
                     Paragraph("<b>Analysis.</b> " + c["analysis"], body)]
            story.append(KeepTogether(block))
            story.append(PageBreak())

        # --- full detail table ---
        story.append(Paragraph(f"3. Full Detail - all {len(self.records)} appointments", h1))
        heads = ["ID", "Patient", "Sex", "Age", "Email", "Contact", "Doctor", "Check-up",
                 "Date", "Time", "Reason", "Status"]
        widths = [10, 32, 15, 10, 41, 24, 30, 28, 20, 12, 30, 18]
        data = [[Paragraph(h, cellh) for h in heads]]
        for r in sorted(self.records, key=lambda r: (r.get("appointment_id") or 0)):
            vals = [r.get("appointment_id"), f"{r.get('first_name')} {r.get('last_name')}",
                    r.get("gender"), r.get("age"), r.get("email"), r.get("contact_number"),
                    r.get("doctor"), r.get("checkup_type"), r.get("appointment_date"),
                    r.get("appointment_time"), r.get("reason"), r.get("status")]
            data.append([Paragraph("" if v is None else str(v), cell) for v in vals])
        story.append(grid(data, widths))

        doc = SimpleDocTemplate(path, pagesize=landscape(A4), leftMargin=12 * mm,
                                rightMargin=12 * mm, topMargin=12 * mm, bottomMargin=14 * mm,
                                title="Appointment Report", author="Clinic Appointment System")
        doc.build(story, onFirstPage=footer, onLaterPages=footer)
        return path
