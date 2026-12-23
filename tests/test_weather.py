"""Tests for writing SWAT weather files. All fixtures are synthetic."""
import pandas as pd
import pytest

from spyswat.swat_base.Weather import Weather, format_rain


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (0.0, "000.0"),
        (12.34, "012.3"),
        (999.94, "999.9"),
        (999.96, "1000."),  # rounds up to six characters
        (1199.3, "1199."),
        (9999.4, "9999."),
    ],
)
def test_rain_takes_five_characters(value, text):
    assert format_rain(value) == text


def test_rain_that_cannot_fit_is_an_error():
    with pytest.raises(ValueError, match="five characters"):
        format_rain(9999.6)


def test_extreme_rain_does_not_shift_later_gauges(tmp_path):
    rain = {"p1": [5.0, 1.5], "p2": [1199.3, 0.0], "p3": [82.6, 7.0]}
    for name, values in rain.items():
        lines = ["20000101", *map(str, values)]
        (tmp_path / f"{name}.txt").write_text("\n".join(lines) + "\n")
    stations = pd.DataFrame(
        {"ID": [1, 2, 3], "NAME": list(rain), "LAT": 13.0, "LONG": 109.0, "ELEVATION": 5}
    )
    stations.to_csv(tmp_path / "pcp.txt", index=False)

    Weather(tmp_path / "pcp.txt").writePcp(tmp_path)

    row = (tmp_path / "pcp1.pcp").read_text().splitlines()[4]
    assert row[:7] == "2000001"
    # Read the columns as SWAT does (f5.1).
    assert [float(row[i : i + 5]) for i in range(7, len(row), 5)] == [5.0, 1199.0, 82.6]
