import os
import threading
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                      # no GUI window; only save figure files
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
# ROLE: CONTROLLER that draws the 6 graphs and writes each graph's description and analysis.
# Used by controller/Report_Appointment.py (all_charts). Images are saved in the 'reports' folder.
sns.set_theme(style="whitegrid")

STATUS_COLORS = {"Scheduled": "#4C78A8", "Completed": "#54A24B", "Cancelled": "#E45756"}

# pyplot is not thread-safe and the API runs in a uvicorn thread
_plot_lock = threading.Lock()


class Chart_Appointment:
    """Draws the 6 appointment graphs and writes each one's description and analysis.
    Needs the prepared DataFrame from Report_Appointment (with 'hour' and a datetime 'appointment_date').
    as_of = the date the report is "as of" (default: today). Months before it are complete; the
    current month and later ones still hold upcoming bookings, so they are kept out of the trend."""

    def __init__(self, df, output_dir="reports", as_of=None):
        self.df = df
        self.output_dir = output_dir
        self.as_of = pd.Timestamp(as_of) if as_of is not None else pd.Timestamp.today()
        os.makedirs(self.output_dir, exist_ok=True)

    # ---------- helpers ----------
    def _save(self, filename, title, show):
        axis = plt.gca().xaxis if getattr(self, "_count_on_x", False) else plt.gca().yaxis
        axis.set_major_locator(MaxNLocator(integer=True))  # counts are whole numbers
        plt.title(title, fontsize=13, fontweight="bold")
        plt.tight_layout()
        path = os.path.join(self.output_dir, filename)
        plt.savefig(path, dpi=150)
        if show:
            plt.show()
        plt.close()
        return path

    def _bar(self, column, title, filename, show, horizontal=True, top=None,
             palette="viridis"):
        counts = self.df[column].value_counts()
        if top:
            counts = counts.head(top)
        counts = counts.rename_axis(column).reset_index(name="count")

        plt.figure(figsize=(8, 5))
        self._count_on_x = horizontal
        if horizontal:
            ax = sns.barplot(data=counts, x="count", y=column, hue=column,
                             palette=palette, legend=False)
            plt.xlabel("Number of appointments")
            plt.ylabel("")
        else:
            ax = sns.barplot(data=counts, x=column, y="count", hue=column,
                             palette=palette, legend=False)
            plt.ylabel("Number of appointments")
            plt.xlabel("")
        for container in ax.containers:
            ax.bar_label(container, padding=3)
        return self._save(filename, title, show)

    # ---------- descriptions ----------
    def _desc_checkup(self):
        counts = self.df["checkup_type"].value_counts()
        share = counts.iloc[0] / len(self.df) * 100
        return (f"{counts.index[0]} is the most requested check-up with "
                f"{int(counts.iloc[0])} of {len(self.df)} appointments ({share:.1f}%). "
                f"{len(counts)} check-up type(s) were booked; the least requested is "
                f"{counts.index[-1]} ({int(counts.iloc[-1])}).")

    def _desc_status(self):
        counts = self.df["status"].value_counts()
        total = len(self.df)
        parts = ", ".join(f"{s}: {int(n)} ({n / total * 100:.1f}%)" for s, n in counts.items())
        return f"Status breakdown of {total} appointments - {parts}."

    def _desc_doctor(self):
        counts = self.df["doctor"].value_counts().head(10)
        avg = float(np.mean(counts.values))
        return (f"{counts.index[0]} has the most appointments ({int(counts.iloc[0])}). "
                f"Across {len(counts)} doctor(s) shown, the average load is "
                f"{avg:.1f} appointments per doctor.")


    # ---------- chart notes: which chart was used and WHY (added to the end of each description) ----------
    def _note_checkup(self):
        n = self.df["checkup_type"].nunique()
        return (f"Chart used: horizontal bar chart with one bar per check-up type ({n} types), sorted from the "
                f"most to the least requested. Why: the check-up types are separate categories, so bar length "
                f"is the easiest way to compare how many appointments each one has; horizontal bars keep the "
                f"long names readable and the sorting shows the ranking at a glance.")

    def _note_status(self):
        return ("Chart used: bar chart with one bar per status, coloured green for Completed, blue for Scheduled "
                "and red for Cancelled. Why: there are only a few categories and the goal is to compare exact "
                "counts, which bar heights show more accurately than the slices of a pie chart; the colours "
                "match the meaning of each status.")

    def _note_doctor(self):
        n = min(self.df["doctor"].nunique(), 10)
        return (f"Chart used: horizontal bar chart of the {n} doctors, ranked from the busiest to the quietest. "
                f"Why: each doctor is a separate category, so bar length shows the workload of each doctor and "
                f"the gap between them clearly; horizontal bars keep the doctors' names readable.")

    def _note_hour(self):
        return ("Chart used: column chart (vertical bars) with one bar per booked hour, in time order. "
                "Why: each hour is a separate time slot, so the height of each bar shows how busy that hour is "
                "and the peak and quiet hours stand out in the order of the day.")

    def _note_age(self):
        return ("Chart used: column chart with one bar per age group (0-17, 18-29, 30-44, 45-59, 60+), from "
                "youngest to oldest. Why: patient ages are grouped into bands because showing every single age "
                "would create many tiny bars; keeping the groups in age order shows which age range visits most.")

    def _note_month(self):
        counts, past, upcoming = self._split_months()
        note = ("Chart used: line chart with one point per month. Why: months follow each other in time, and a "
                "line joins the points so the direction of change (rising, falling or steady) is easy to see, "
                "which separate bars would not show as clearly.")
        if len(upcoming):
            note += (" Complete months are drawn as a solid line; the current and upcoming months are dashed "
                     "with hollow markers because their bookings are still coming in.")
        return note

    # ---------- analysis (interpretation of each chart) ----------
    def _analysis_checkup(self):
        counts = self.df["checkup_type"].value_counts()
        share = counts.iloc[0] / len(self.df) * 100
        if share >= 40:
            view = (f"Demand is concentrated: {counts.index[0]} alone takes {share:.1f}% of bookings, "
                    f"so its time slots and supplies deserve priority planning.")
        else:
            view = (f"Demand is fairly spread out: the top check-up takes only {share:.1f}% of bookings, "
                    f"so no single service dominates the clinic.")
        if len(counts) > 1:
            view += (f" {counts.index[-1]} is the least used ({int(counts.iloc[-1])} bookings) "
                     f"and may be under-promoted or simply less needed.")
        return view

    def _analysis_status(self):
        total = len(self.df)
        n = lambda s: int((self.df["status"] == s).sum())
        done, canc, sched = n("Completed"), n("Cancelled"), n("Scheduled")
        canc_rate = canc / total * 100
        if canc_rate >= 15:
            view = (f"The cancellation rate of {canc_rate:.1f}% is high; reminder messages or a "
                    f"cancellation/rebooking policy could recover lost slots.")
        else:
            view = (f"The cancellation rate of {canc_rate:.1f}% is low, which suggests patients "
                    f"generally keep their bookings.")
        return (f"{done / total * 100:.1f}% of appointments are completed and {sched / total * 100:.1f}% "
                f"are still upcoming. {view}")

    def _analysis_doctor(self):
        counts = self.df["doctor"].value_counts()
        avg = float(np.mean(counts.values))
        if len(counts) < 2:
            return "Only one doctor appears in the data, so no workload comparison is possible."
        gap = int(counts.iloc[0] - counts.iloc[-1])
        if counts.iloc[0] > 1.5 * avg:
            view = (f"The workload is uneven: {counts.index[0]} carries {counts.iloc[0] / avg:.1f}x the "
                    f"average load. Redirecting new bookings to {counts.index[-1]} would balance the team.")
        else:
            view = ("The workload is reasonably balanced across doctors, with no one far above the "
                    "average.")
        return f"The gap between the busiest and quietest doctor is {gap} appointments. {view}"

    def _analysis_hour(self):
        counts = self._hour_counts()
        total = counts.sum()
        morning = counts[counts.index < 12].sum() / total * 100
        top3 = counts.sort_values(ascending=False).head(3)
        hours = ", ".join(f"{int(h):02d}:00" for h in top3.index)
        part = "morning" if morning >= 50 else "afternoon"
        return (f"The three most popular hours are {hours}, together {top3.sum() / total * 100:.1f}% of "
                f"bookings. {morning:.1f}% of visits are before noon, so the clinic is mainly a {part} "
                f"operation; staffing should peak at those hours.")

    def _analysis_age(self):
        counts = self._age_group_counts()
        total = int(counts.sum())
        ordered = counts.sort_values(ascending=False)
        senior = counts["60+"] / total * 100
        child = counts["0-17"] / total * 100
        return (f"{ordered.index[0]} is the leading group, followed by {ordered.index[1]}. "
                f"Seniors (60+) make up {senior:.1f}% and minors (0-17) {child:.1f}% of visits. "
                f"The mix shows which age groups the clinic serves most and where services such as "
                f"vaccination or blood-pressure screening could be targeted.")

    def _analysis_month(self):
        """Objective 6. The trend uses COMPLETE months only (before the current month). The current and
        upcoming months hold future bookings, so comparing them would show a false 'falling' trend."""
        counts, past, upcoming = self._split_months()
        if len(past) < 2:
            return "Fewer than two completed months of data are available, so no trend can be assessed yet."

        first, last = int(past.iloc[0]), int(past.iloc[-1])
        if first > 0:
            change = (last - first) / first * 100
            trend = "rising" if change > 5 else "falling" if change < -5 else "stable"
            parts = [f"Across the completed months, volume moved from {first} appointments in "
                     f"{past.index[0]} to {last} in {past.index[-1]} ({change:+.1f}%), a {trend} trend."]
        else:
            trend = "rising" if last > 0 else "stable"
            parts = [f"Across the completed months, volume moved from {first} appointments in "
                     f"{past.index[0]} to {last} in {past.index[-1]}, a {trend} trend."]

        prev = int(past.iloc[-2])
        if prev > 0:
            parts.append(f"The latest completed month changed by {(last - prev) / prev * 100:+.1f}% "
                         f"compared with the month before it ({prev}).")

        low = int(past.min())
        ties = int((past == low).sum())
        if ties > 1:
            parts.append(f"The lowest monthly volume is {low} appointments, shared by {ties} months.")
        else:
            parts.append(f"The quietest completed month is {past.idxmin()} ({low}).")

        if len(upcoming):
            names = ", ".join(str(p) for p in upcoming.index)
            parts.append(f"The current and upcoming months ({names}) hold {int(upcoming.sum())} appointments, "
                         f"including scheduled bookings. They are drawn dashed and kept out of the trend "
                         f"because those months are not complete yet.")

        if trend == "rising":
            parts.append("Demand is growing, so staffing and appointment slots may need to increase.")
        elif trend == "falling":
            parts.append("Demand is shrinking, so reminders or promotion of services may help.")
        else:
            parts.append("Demand is steady, so current staffing looks adequate.")
        return " ".join(parts)

    # ---------- charts (each returns title + figure file + description) ----------
    def by_checkup_type(self, show=False):
        with _plot_lock:
            path = self._bar("checkup_type", "Appointments per Check-up Type",
                             "appointments_by_checkup_type.png", show)
        return {"title": "Appointments per Check-up Type", "file": path,
                "description": self._desc_checkup() + " " + self._note_checkup(),
                "analysis": self._analysis_checkup()}

    def by_status(self, show=False):
        with _plot_lock:
            path = self._bar("status", "Appointments by Status",
                             "appointments_by_status.png", show,
                             horizontal=False, palette=STATUS_COLORS)
        return {"title": "Appointments by Status", "file": path,
                "description": self._desc_status() + " " + self._note_status(),
                "analysis": self._analysis_status()}

    def by_doctor(self, show=False):
        with _plot_lock:
            path = self._bar("doctor", "Appointments per Doctor (Top 10)",
                             "appointments_by_doctor.png", show, top=10, palette="mako")
        return {"title": "Appointments per Doctor (Top 10)", "file": path,
                "description": self._desc_doctor() + " " + self._note_doctor(),
                "analysis": self._analysis_doctor()}

    # ---------- extra charts ----------
    def _column_chart(self, labels, values, title, filename, xlabel, show, palette="rocket"):
        """Vertical bar chart for ordered categories (hours, age groups)."""
        data = pd.DataFrame({"label": [str(l) for l in labels], "count": list(values)})
        plt.figure(figsize=(8, 5))
        self._count_on_x = False
        ax = sns.barplot(data=data, x="label", y="count", hue="label",
                         palette=palette, legend=False)
        plt.xlabel(xlabel)
        plt.ylabel("Number of appointments")
        if len(data) > 6:
            plt.xticks(rotation=45, ha="right")
        for container in ax.containers:
            ax.bar_label(container, padding=3)
        return self._save(filename, title, show)

    def _hour_counts(self):
        return self.df["hour"].dropna().astype(int).value_counts().sort_index()

    def _age_group_counts(self):
        bins = [0, 17, 29, 44, 59, 200]
        labels = ["0-17", "18-29", "30-44", "45-59", "60+"]
        groups = pd.cut(self.df["age"], bins=bins, labels=labels)
        return groups.value_counts().reindex(labels, fill_value=0)

    def _month_counts(self):
        """Appointments per month; months with no bookings are shown as 0."""
        months = self.df["appointment_date"].dropna().dt.to_period("M")
        counts = months.value_counts().sort_index()
        full = pd.period_range(counts.index.min(), counts.index.max(), freq="M")
        return counts.reindex(full, fill_value=0)

    def _split_months(self):
        """Returns (all months, complete months before the current month, current + upcoming months)."""
        counts = self._month_counts()
        current = self.as_of.to_period("M")
        return counts, counts[counts.index < current], counts[counts.index >= current]

    def _desc_hour(self):
        counts = self._hour_counts()
        peak = int(counts.idxmax())
        share = counts.max() / counts.sum() * 100
        return (f"The busiest hour is {peak:02d}:00 with {int(counts.max())} appointments "
                f"({share:.1f}%). Appointments are spread across {len(counts)} hour slot(s); "
                f"the quietest booked hour is {int(counts.idxmin()):02d}:00 "
                f"({int(counts.min())}).")

    def _desc_age(self):
        counts = self._age_group_counts()
        total = int(counts.sum())
        top = counts.idxmax()
        share = counts.max() / total * 100
        return (f"The {top} age group books the most appointments "
                f"({int(counts.max())} of {total}, {share:.1f}%). "
                f"Median patient age is {float(np.median(self.df['age'])):.1f}.")

    def _desc_month(self):
        counts, past, upcoming = self._split_months()
        peak = counts.idxmax()
        note = " (includes upcoming bookings)" if peak in upcoming.index else ""
        return (f"{peak} is the busiest month with {int(counts.max())} "
                f"appointments{note}. Data covers {len(counts)} month(s), averaging "
                f"{float(np.mean(counts.values)):.1f} appointments per month.")

    def by_hour(self, show=False):
        counts = self._hour_counts()
        with _plot_lock:
            path = self._column_chart([f"{h:02d}:00" for h in counts.index], counts.values,
                                      "Appointments by Hour of Day",
                                      "appointments_by_hour.png", "Hour (24h)", show,
                                      palette="flare")
        return {"title": "Appointments by Hour of Day", "file": path,
                "description": self._desc_hour() + " " + self._note_hour(),
                "analysis": self._analysis_hour()}

    def by_age_group(self, show=False):
        counts = self._age_group_counts()
        with _plot_lock:
            path = self._column_chart(counts.index, counts.values,
                                      "Appointments by Patient Age Group",
                                      "appointments_by_age_group.png", "Age group", show,
                                      palette="crest")
        return {"title": "Appointments by Patient Age Group", "file": path,
                "description": self._desc_age() + " " + self._note_age(),
                "analysis": self._analysis_age()}

    def by_month(self, show=False):
        """Line chart (a trend over time). Complete months are solid; the current and upcoming
        months are dashed with hollow markers because they are not finished yet."""
        counts, past, upcoming = self._split_months()
        labels = [str(p) for p in counts.index]
        x, y = list(range(len(labels))), [int(v) for v in counts.values]
        n_past = len(past)
        solid, dashed = "#4C78A8", "#E8943A"
        with _plot_lock:
            plt.figure(figsize=(8, 5))
            self._count_on_x = False
            ax = plt.gca()
            if n_past:
                ax.plot(x[:n_past], y[:n_past], color=solid, marker="o", linewidth=2)
            if n_past < len(x):
                start = max(n_past - 1, 0)      # join the dashed part to the last complete month
                ax.plot(x[start:], y[start:], color=dashed, linestyle="--", linewidth=2)
                ax.plot(x[n_past:], y[n_past:], color=dashed, linestyle="none", marker="o",
                        markerfacecolor="white", markeredgewidth=2)
            for xi, yi in zip(x, y):
                ax.annotate(str(yi), (xi, yi), textcoords="offset points", xytext=(0, 8), ha="center")
            ax.set_xticks(x)
            ax.set_xticklabels(labels, rotation=45, ha="right")
            ax.set_ylim(0, max(y) * 1.15 if max(y) else 1)
            plt.xlabel("Month")
            plt.ylabel("Number of appointments")
            handles = [Line2D([0], [0], color=solid, marker="o", linewidth=2, label="Completed months")]
            if n_past < len(x):
                handles.append(Line2D([0], [0], color=dashed, linestyle="--", marker="o",
                                      markerfacecolor="white", markeredgewidth=2,
                                      label="Current / upcoming (not complete)"))
            ax.legend(handles=handles, loc="upper left")
            path = self._save("appointments_by_month.png", "Appointments per Month", show)
        return {"title": "Appointments per Month", "file": path,
                "description": self._desc_month() + " " + self._note_month(),
                "analysis": self._analysis_month()}

    def all_charts(self, show=False):
        return [self.by_checkup_type(show), self.by_status(show), self.by_doctor(show),
                self.by_hour(show), self.by_age_group(show), self.by_month(show)]