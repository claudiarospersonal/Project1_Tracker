import matplotlib
import pytest

from pc import chart

matplotlib.use("Agg")  # no window


def test_free_space_loses_6_db_when_the_distance_doubles():
    assert chart.free_space(0.32) == -23.1
    assert chart.free_space(0.64) == pytest.approx(-29.1, abs=0.03)


def test_every_mean_is_between_the_lowest_and_the_highest():
    assert all(lowest <= mean <= highest for mean, lowest, highest in chart.REFERENCE.values())


def test_reference_chart_saves_a_png(tmp_path, monkeypatch):
    monkeypatch.setattr(chart, "CHART", tmp_path / "chart.png")
    chart.reference_chart()
    assert chart.CHART.read_bytes().startswith(b"\x89PNG")
