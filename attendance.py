import csv
import os
from datetime import datetime


class AttendanceSystem:

    def __init__(self, log_path):

        self.log_path = log_path

        # Only people recognized during THIS session
        self.attendance_set = set()

        # Make sure directory exists
        directory = os.path.dirname(log_path)

        if directory:
            os.makedirs(directory, exist_ok=True)

        # Create new CSV
        if not os.path.exists(log_path):

            with open(
                log_path,
                "w",
                newline="",
                encoding="utf-8"
            ) as f:

                writer = csv.writer(f)

                writer.writerow(
                    ["name", "timestamp"]
                )

    def mark_present(self, name):

        # Already marked in THIS session
        if name in self.attendance_set:
            return

        self.attendance_set.add(name)

        timestamp = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        with open(
            self.log_path,
            "a",
            newline="",
            encoding="utf-8"
        ) as f:

            writer = csv.writer(f)

            writer.writerow(
                [name, timestamp]
            )

        print(
            f"[PRESENT] {name} - {timestamp}"
        )