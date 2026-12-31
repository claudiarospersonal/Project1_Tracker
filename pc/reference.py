"""Show the reference RSSI values: the PDF report or the chart. It does not use the boards."""

import os
from pathlib import Path

from pc.chart import reference_chart
from pc.menu import choose

REPORT = Path(__file__).parent.parent / "docs" / "lora_link_test_report.pdf"


def open_report():
    print("Opening", REPORT)
    os.startfile(REPORT)  # opens the PDF in its default program (Windows only)


# Name: (description, function to run)
OPTIONS = {
    "report": ("Open the test report (PDF)", open_report),
    "chart": ("Plot the values against distance (image)", reference_chart),
}


def reference_rssi():
    name = choose({name: description for name, (description, _) in OPTIONS.items()})
    if name is not None:
        OPTIONS[name][1]()
