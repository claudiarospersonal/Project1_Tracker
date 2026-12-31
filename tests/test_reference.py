import os

import pytest

from pc import reference


@pytest.mark.parametrize("name", ["report", "chart"])
def test_reference_rssi_runs_only_the_option_chosen(monkeypatch, name):
    ran = []
    options = {key: (key, lambda key=key: ran.append(key)) for key in reference.OPTIONS}
    monkeypatch.setattr(reference, "OPTIONS", options)
    monkeypatch.setattr(reference, "choose", lambda options: name)
    reference.reference_rssi()
    assert ran == [name]


def test_reference_rssi_runs_nothing_when_you_quit(monkeypatch):
    monkeypatch.setattr(reference, "choose", lambda options: None)
    reference.reference_rssi()


def test_open_report_opens_a_pdf_that_exists(monkeypatch):
    opened = []
    monkeypatch.setattr(os, "startfile", opened.append, raising=False)
    reference.open_report()
    assert opened[0].read_bytes().startswith(b"%PDF")
