from pathlib import Path

import h5py
import pytest
from fastapi import HTTPException

from app.main import file_tests_api
from app.services.file_sources import file_channels, file_tests, file_timeseries, infer_time_column


def test_file_tests_accepts_time_s_column(tmp_path: Path):
    csv_path = tmp_path / "sample.csv"
    csv_path.write_text("time_s,value\n0.0,1\n1.0,2\n", encoding="utf-8")

    rows = file_tests("csv", str(csv_path))

    assert len(rows) == 1
    assert rows[0].run_code == "sample"
    assert rows[0].duration_s == pytest.approx(1.0)


def test_file_tests_raises_for_unreadable_csv(tmp_path: Path):
    missing_path = tmp_path / "missing.csv"

    with pytest.raises(ValueError) as exc_info:
        file_tests("csv", str(missing_path))
    assert "Unable to read CSV contents:" in str(exc_info.value)


def test_file_api_returns_parser_error_detail_for_user(tmp_path: Path):
    csv_path = tmp_path / "missing_time.csv"
    csv_path.write_text("name,label\nalpha,one\nbeta,two\n", encoding="utf-8")

    with pytest.raises(HTTPException) as exc_info:
        file_tests_api(source_type="csv", file_path=str(csv_path))
    assert exc_info.value.status_code == 400
    assert "CSV requires a time column" in str(exc_info.value.detail)


def test_h5_file_source_uses_telemetry_time_and_loads_channels(tmp_path: Path):
    h5_path = tmp_path / "sample.h5"
    with h5py.File(h5_path, "w") as h5:
        telem = h5.create_group("telemetry")
        telem.create_dataset("TIME", data=[0.0, 0.5, 1.0])
        telem.create_dataset("THRUST", data=[10.0, 11.0, 12.0])
        states = h5.create_group("states")
        states.create_dataset("chamber.P", data=[100.0, 101.0, 102.0])

    tests = file_tests("h5", str(h5_path))
    assert len(tests) == 1
    assert tests[0].duration_s == pytest.approx(1.0)

    channels = file_channels("h5", str(h5_path))
    names = {c.channel_name for c in channels}
    assert "telemetry/THRUST" in names
    assert "states/chamber.P" in names
    assert "telemetry/TIME" not in names

    rows = file_timeseries("h5", str(h5_path), ["telemetry/THRUST"])
    assert [r.value for r in rows] == [10.0, 11.0, 12.0]


def test_csv_units_in_headers_parses_channel_units(tmp_path: Path):
    csv_path = tmp_path / "units.csv"
    csv_path.write_text(
        "time_s,THRUST (N),P[psi]\n0.0,1.0,10.0\n1.0,2.0,11.0\n",
        encoding="utf-8",
    )

    channels = file_channels("csv", str(csv_path), units_in_headers=True)
    by_name = {c.channel_name: c for c in channels}
    assert by_name["THRUST"].unit == "N"
    assert by_name["P"].unit == "psi"

    rows = file_timeseries("csv", str(csv_path), ["THRUST", "P"], units_in_headers=True)
    assert {r.channel_name for r in rows} == {"THRUST", "P"}
    assert {r.unit for r in rows if r.channel_name == "THRUST"} == {"N"}
    assert {r.unit for r in rows if r.channel_name == "P"} == {"psi"}


def test_csv_units_in_row_gfssp_layout(tmp_path: Path):
    csv_path = tmp_path / "inputFN.CSV"
    csv_path.write_text(
        "TIME,P1        ,P2        \n"
        "SECONDS,kPa,kPa\n"
        "0.200000E-01,0.500000E+02,0.118733E+03\n"
        "0.400000E-01,0.500000E+02,0.117487E+03\n",
        encoding="utf-8",
    )
    channels = file_channels("csv", str(csv_path), units_in_row=True)
    names = {c.channel_name: c for c in channels}
    assert "TIME" not in names
    assert names["P1"].unit == "kPa"
    assert names["P2"].unit == "kPa"
    assert len(channels) == 2


def test_csv_seconds_header_is_time_index(tmp_path: Path):
    csv_path = tmp_path / "seconds.csv"
    csv_path.write_text("SECONDS,P1\n0.0,1.0\n0.1,2.0\n", encoding="utf-8")
    channels = file_channels("csv", str(csv_path))
    assert [c.channel_name for c in channels] == ["P1"]


def test_infer_time_column_name_variants():
    assert infer_time_column(["t", "P"]) == "t"
    assert infer_time_column(["Time (s)", "P"]) == "Time (s)"
    assert infer_time_column(["elapsed", "P"]) == "elapsed"
    assert infer_time_column(["sample", "P"], explicit="sample") == "sample"
    assert infer_time_column(["time_s", "sample", "P"], explicit="sample") == "sample"
    assert infer_time_column(["time_s", "P"], explicit="missing") is None


def test_infer_time_column_from_samples():
    assert infer_time_column(
        ["when", "P"],
        {"when": ["2024-01-01T00:00:00Z", "2024-01-01T00:00:01Z"], "P": [1.0, 2.0]},
    ) == "when"
    assert infer_time_column(
        ["cycle", "P"],
        {"cycle": [0.0, 0.1, 0.2], "P": [10.0, 9.0, 11.0]},
    ) == "cycle"
    assert infer_time_column(
        ["name", "label"],
        {"name": ["alpha", "beta"], "label": ["one", "two"]},
    ) is None


def test_csv_t_header_is_time_index(tmp_path: Path):
    csv_path = tmp_path / "t.csv"
    csv_path.write_text("t,P\n0.0,1.0\n0.1,2.0\n", encoding="utf-8")
    channels = file_channels("csv", str(csv_path))
    assert [c.channel_name for c in channels] == ["P"]


def test_csv_time_with_units_header_is_time_index(tmp_path: Path):
    csv_path = tmp_path / "time_units.csv"
    csv_path.write_text("Time (s),P\n0.0,1.0\n0.1,2.0\n", encoding="utf-8")
    channels = file_channels("csv", str(csv_path))
    assert [c.channel_name for c in channels] == ["P"]


def test_csv_elapsed_header_is_time_index(tmp_path: Path):
    csv_path = tmp_path / "elapsed.csv"
    csv_path.write_text("elapsed,P\n0.0,1.0\n0.1,2.0\n", encoding="utf-8")
    channels = file_channels("csv", str(csv_path))
    assert [c.channel_name for c in channels] == ["P"]


def test_csv_first_monotonic_numeric_is_time_index(tmp_path: Path):
    csv_path = tmp_path / "cycle.csv"
    csv_path.write_text("cycle,P\n0.0,10.0\n0.1,9.0\n0.2,11.0\n", encoding="utf-8")
    channels = file_channels("csv", str(csv_path))
    assert [c.channel_name for c in channels] == ["P"]


def test_csv_explicit_sample_column_is_time_index(tmp_path: Path):
    csv_path = tmp_path / "sample.csv"
    csv_path.write_text("time_s,sample,P\n0.0,10.0,1.0\n0.1,10.1,2.0\n", encoding="utf-8")
    channels = file_channels("csv", str(csv_path), time_index_channel="sample")
    names = [c.channel_name for c in channels]
    assert "sample" not in names
    assert "time_s" in names
    assert "P" in names


def test_csv_explicit_unparseable_time_does_not_fallback(tmp_path: Path):
    csv_path = tmp_path / "no_fallback.csv"
    csv_path.write_text("time_s,label,P\n0.0,alpha,1.0\n0.1,beta,2.0\n", encoding="utf-8")
    with pytest.raises(ValueError, match="could not be parsed"):
        file_channels("csv", str(csv_path), time_index_channel="label")


def test_h5_file_source_errors_without_telemetry_time(tmp_path: Path):
    h5_path = tmp_path / "missing_time.h5"
    with h5py.File(h5_path, "w") as h5:
        telem = h5.create_group("telemetry")
        telem.create_dataset("THRUST", data=[10.0, 11.0, 12.0])

    with pytest.raises(ValueError) as exc_info:
        file_tests("h5", str(h5_path))
    assert "telemetry/TIME" in str(exc_info.value)


# Jan 1 2010 00:00:00 UTC in unix seconds
_EPOCH_2010_S = 1262304000.0


def test_h5_epoch_seconds_with_zero_padding(tmp_path: Path):
    """Padded TIME buffers (zeros + epoch seconds) must not span ~40 years."""
    import numpy as np

    h5_path = tmp_path / "padded_epoch.h5"
    n_pad = 50
    n_data = 600
    time_vals = np.zeros(n_pad + n_data)
    time_vals[n_pad:] = np.linspace(_EPOCH_2010_S, _EPOCH_2010_S + 60.0, n_data)
    thrust = np.linspace(10.0, 20.0, n_pad + n_data)

    with h5py.File(h5_path, "w") as h5:
        telem = h5.create_group("telemetry")
        telem.create_dataset("TIME", data=time_vals)
        telem.create_dataset("THRUST", data=thrust)

    tests = file_tests("h5", str(h5_path))
    assert len(tests) == 1
    assert tests[0].duration_s == pytest.approx(60.0, abs=0.5)
    assert tests[0].t0_utc.year == 2010
    span_years = (tests[0].end_time - tests[0].start_time).days / 365.25
    assert span_years < 1.0


def test_h5_milliseconds_since_epoch(tmp_path: Path):
    import numpy as np

    h5_path = tmp_path / "epoch_ms.h5"
    time_ms = np.linspace(_EPOCH_2010_S * 1000, (_EPOCH_2010_S + 60) * 1000, 100)

    with h5py.File(h5_path, "w") as h5:
        telem = h5.create_group("telemetry")
        ds = telem.create_dataset("TIME", data=time_ms)
        ds.attrs["units"] = "ms"
        telem.create_dataset("THRUST", data=np.linspace(1.0, 2.0, 100))

    tests = file_tests("h5", str(h5_path))
    assert tests[0].duration_s == pytest.approx(60.0, abs=0.5)
    assert tests[0].t0_utc.year == 2010


def test_csv_epoch_seconds_with_zero_padding(tmp_path: Path):
    """Padded TIME buffers must not span decades when ingested."""
    import numpy as np

    csv_path = tmp_path / "padded.csv"
    n_pad = 40
    n_data = 600
    time_vals = np.zeros(n_pad + n_data)
    time_vals[n_pad:] = np.linspace(_EPOCH_2010_S, _EPOCH_2010_S + 60.0, n_data)
    thrust = np.linspace(1.0, 2.0, n_pad + n_data)
    lines = ["TIME,THRUST"]
    for t, y in zip(time_vals, thrust):
        lines.append(f"{t},{y}")
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    tests = file_tests("csv", str(csv_path))
    assert tests[0].duration_s == pytest.approx(60.0, abs=0.5)
    assert tests[0].t0_utc.year == 2010
    span_years = (tests[0].end_time - tests[0].start_time).days / 365.25
    assert span_years < 1.0


def test_h5_elapsed_seconds_with_start_time_attr(tmp_path: Path):
    import numpy as np

    h5_path = tmp_path / "elapsed_start.h5"
    time_s = np.linspace(0.0, 60.0, 100)

    with h5py.File(h5_path, "w") as h5:
        telem = h5.create_group("telemetry")
        telem.attrs["StartTime"] = _EPOCH_2010_S
        telem.create_dataset("TIME", data=time_s)
        telem.create_dataset("THRUST", data=np.linspace(1.0, 2.0, 100))

    tests = file_tests("h5", str(h5_path))
    assert tests[0].duration_s == pytest.approx(60.0, abs=0.5)
    assert tests[0].t0_utc.year == 2010
