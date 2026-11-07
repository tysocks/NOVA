from pathlib import Path
from datetime import datetime, timezone

from fastapi import HTTPException

from app.engine.file_index import run_ingest
from app.engine.polars_tabular import normalize_csv_polars, normalize_tabular_polars, preview_csv_table
from app.main import preview_file_v3
from app.models import FilePreviewRequest


def _patch_sessions_and_catalog(monkeypatch, tmp_path: Path) -> None:
    root = tmp_path / "sessions"
    catalog = tmp_path / "catalog.duckdb"

    def _ensure_root() -> Path:
        root.mkdir(parents=True, exist_ok=True)
        return root

    def _artifact_dir(aid: str) -> Path:
        d = root / aid
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _data_dir(aid: str) -> Path:
        d = root / aid / "data"
        d.mkdir(parents=True, exist_ok=True)
        return d

    monkeypatch.setattr("app.engine.session_store.SESSIONS_ROOT", root)
    monkeypatch.setattr("app.engine.session_store.ensure_sessions_root", _ensure_root)
    monkeypatch.setattr("app.engine.session_store.artifact_dir", _artifact_dir)
    monkeypatch.setattr("app.engine.session_store.data_dir", _data_dir)
    monkeypatch.setattr(
        "app.engine.session_store.manifest_path",
        lambda aid: root / aid / "manifest.json",
    )
    monkeypatch.setattr("app.engine.catalog_store.CATALOG_DB_PATH", catalog)


def test_normalize_csv_polars_units_and_time(tmp_path: Path):
    csv_path = tmp_path / "units.csv"
    csv_path.write_text(
        "time_s,THRUST (N),P[psi]\n0.0,1.0,10.0\n1.0,2.0,11.0\n",
        encoding="utf-8",
    )
    df, unit_map, time_col, t0_utc = normalize_csv_polars(str(csv_path), units_in_headers=True)
    assert time_col == "time_s"
    assert "__time__" in df.columns
    assert "THRUST" in df.columns
    assert unit_map["THRUST"] == "N"
    assert unit_map["P"] == "psi"
    assert df.height == 2
    assert t0_utc.tzinfo is not None
    # Relative time_s is anchored so first sample ≈ ingest wall clock.
    first = df["__time__"][0]
    first_dt = first if isinstance(first, datetime) else first.to_python()
    if getattr(first_dt, "tzinfo", None) is None:
        first_dt = first_dt.replace(tzinfo=timezone.utc)
    delta_s = abs((first_dt - t0_utc).total_seconds())
    assert delta_s < 2.0


def test_polars_csv_ingest_end_to_end(monkeypatch, tmp_path: Path):
    _patch_sessions_and_catalog(monkeypatch, tmp_path)
    csv_path = tmp_path / "rocket.csv"
    csv_path.write_text(
        "time_s,THRUST (N)\n0.0,1500.0\n0.1,1500.2\n0.2,1501.0\n",
        encoding="utf-8",
    )
    manifest = run_ingest("csv", str(csv_path), units_in_headers=True)
    assert manifest["status"] == "ready"
    assert len(manifest["channels"]) == 1
    assert manifest["channels"][0]["channel_name"] == "THRUST"
    assert manifest["channels"][0]["unit"] == "N"
    assert manifest["channels"][0]["point_count"] == 3
    assert manifest.get("t0_utc")

    import pyarrow.parquet as pq

    parquet = tmp_path / "sessions" / manifest["artifact_id"] / "data" / "THRUST.parquet"
    table = pq.read_table(parquet)
    assert "timestamp_utc" in table.column_names
    assert "x_ms" in table.column_names
    assert "y" in table.column_names
    xs = [float(v.as_py()) for v in table.column("x_ms")]
    # Anchored away from Unix epoch for relative time_s.
    assert xs[0] > 1e11
    assert len(set(round(x, 3) for x in xs)) == 3
    assert abs((max(xs) - min(xs)) - 200.0) < 1.0


def test_polars_parquet_ingest(monkeypatch, tmp_path: Path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    _patch_sessions_and_catalog(monkeypatch, tmp_path)
    schema = pa.schema(
        [
            pa.field("time_s", pa.float64()),
            pa.field("thrust_n", pa.float64(), metadata={b"unit": b"N"}),
        ]
    )
    table = pa.Table.from_arrays(
        [
            pa.array([0.0, 1.0, 2.0], type=pa.float64()),
            pa.array([1.0, 2.0, 3.0], type=pa.float64()),
        ],
        schema=schema,
    )
    parquet_path = tmp_path / "wide.parquet"
    pq.write_table(table, parquet_path)

    df, unit_map, time_col, t0_utc = normalize_tabular_polars(
        str(parquet_path),
        source_type="parquet",
        time_col="time_s",
    )
    assert time_col == "time_s"
    assert unit_map.get("thrust_n") == "N"
    assert df.height == 3
    assert t0_utc.tzinfo is not None

    manifest = run_ingest("parquet", str(parquet_path), time_index_channel="time_s")
    assert manifest["status"] == "ready"
    assert any(ch["channel_name"] == "thrust_n" for ch in manifest["channels"])


def test_parquet_subsecond_relative_time_stays_distinct(monkeypatch, tmp_path: Path):
    """Simulation dumps like 26 steps of 0.02 s must not collapse onto one timestamp."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    _patch_sessions_and_catalog(monkeypatch, tmp_path)
    n = 26
    times = [i * 0.02 for i in range(n)]
    values = [500000.0 + i for i in range(n)]
    schema = pa.schema(
        [
            pa.field("time", pa.float64(), metadata={b"units": b"s", b"kind": b"time"}),
            pa.field("measurement.pressure", pa.float64(), metadata={b"units": b"Pa"}),
        ]
    )
    table = pa.Table.from_arrays(
        [pa.array(times, type=pa.float64()), pa.array(values, type=pa.float64())],
        schema=schema,
    )
    parquet_path = tmp_path / "closed_loop.parquet"
    pq.write_table(table, parquet_path)

    df, _unit_map, time_col, t0_utc = normalize_tabular_polars(
        str(parquet_path),
        source_type="parquet",
    )
    assert time_col == "time"
    assert df.height == n
    assert df["__time__"].n_unique() == n
    first = df["__time__"][0]
    last = df["__time__"][-1]
    first_dt = first if isinstance(first, datetime) else first.to_python()
    last_dt = last if isinstance(last, datetime) else last.to_python()
    if getattr(first_dt, "tzinfo", None) is None:
        first_dt = first_dt.replace(tzinfo=timezone.utc)
    if getattr(last_dt, "tzinfo", None) is None:
        last_dt = last_dt.replace(tzinfo=timezone.utc)
    assert abs((last_dt - first_dt).total_seconds() - 0.50) < 1e-6
    assert abs((first_dt - t0_utc).total_seconds()) < 2.0

    manifest = run_ingest("parquet", str(parquet_path))
    assert manifest["status"] == "ready"
    ch = next(c for c in manifest["channels"] if c["channel_name"] == "measurement.pressure")
    assert ch["point_count"] == n

    out = tmp_path / "sessions" / manifest["artifact_id"] / "data" / "measurement.pressure.parquet"
    xs = [float(v.as_py()) for v in pq.read_table(out).column("x_ms")]
    assert len(xs) == n
    assert len(set(round(x, 3) for x in xs)) == n
    assert abs((max(xs) - min(xs)) - 500.0) < 1.0


def test_normalize_csv_polars_drops_trailing_empty_columns(tmp_path: Path):
    csv_path = tmp_path / "trailing.csv"
    csv_path.write_text(
        "Time(s),Time Cal (s),Load Cell 1(N),pTap 1(psi),, \n"
        "0.215,0,53.2587,13.4885,,\n"
        "0.225,0.01,53.2587,13.4885,,\n",
        encoding="utf-8",
    )
    df, _units, time_col, _t0 = normalize_csv_polars(str(csv_path))
    assert time_col == "Time(s)"
    assert "" not in df.columns
    assert "Load Cell 1(N)" in df.columns
    assert df.height == 2


def test_polars_csv_ingest_trailing_empty_columns(monkeypatch, tmp_path: Path):
    _patch_sessions_and_catalog(monkeypatch, tmp_path)
    csv_path = tmp_path / "zerox.csv"
    csv_path.write_text(
        "Time(s),Time Cal (s),Load Cell 1(N),Prop Loss (kg),Load Cell Calibrated (N),pTap 1(psi),, \n"
        "0.215,0,53.2587,0,53.2587,13.4885,,\n"
        "0.225,0.01,53.2587,0.0123,53.379363,13.4885,,\n",
        encoding="utf-8",
    )
    manifest = run_ingest("csv", str(csv_path))
    assert manifest["status"] == "ready"
    names = {c["channel_name"] for c in manifest["channels"]}
    assert "Time(s)" not in names
    assert "" not in names
    assert "Load Cell 1(N)" in names
    assert "pTap 1(psi)" in names


def test_normalize_csv_polars_infers_t_and_explicit_sample(tmp_path: Path):
    t_path = tmp_path / "t.csv"
    t_path.write_text("t,P\n0.0,1.0\n0.1,2.0\n", encoding="utf-8")
    df, _units, time_col, _t0 = normalize_csv_polars(str(t_path))
    assert time_col == "t"
    assert df.height == 2

    sample_path = tmp_path / "sample.csv"
    sample_path.write_text("time_s,sample,P\n0.0,10.0,1.0\n0.1,10.1,2.0\n", encoding="utf-8")
    df2, _units2, sample_col, _t02 = normalize_csv_polars(str(sample_path), time_col="sample")
    assert sample_col == "sample"
    assert "time_s" in df2.columns
    assert "P" in df2.columns


def test_gfssp_csv_units_in_row_ingest(monkeypatch, tmp_path: Path):
    _patch_sessions_and_catalog(monkeypatch, tmp_path)
    csv_path = tmp_path / "inputFN.CSV"
    csv_path.write_text(
        "TIME,P1        ,T1        \n"
        "SECONDS,kPa,DEG_C\n"
        "0.200000E-01,0.500000E+02,0.250000E+02\n"
        "0.400000E-01,0.500000E+02,0.240884E+02\n"
        "0.500000E+00,0.935425E+02,0.468283E+01\n",
        encoding="utf-8",
    )
    df, unit_map, time_col, t0_utc = normalize_csv_polars(str(csv_path), units_in_row=True)
    assert time_col == "TIME"
    assert df.height == 3
    assert df["__time__"].n_unique() == 3
    assert unit_map.get("P1") == "kPa"
    assert unit_map.get("T1") == "DEG_C"

    first = df["__time__"][0]
    last = df["__time__"][-1]
    first_dt = first if isinstance(first, datetime) else first.to_python()
    last_dt = last if isinstance(last, datetime) else last.to_python()
    assert abs((last_dt - first_dt).total_seconds() - 0.48) < 1e-6

    manifest = run_ingest("csv", str(csv_path), units_in_row=True)
    assert manifest["status"] == "ready"
    by_name = {c["channel_name"]: c for c in manifest["channels"]}
    assert "TIME" not in by_name
    assert by_name["P1"]["unit"] == "kPa"
    assert by_name["P1"]["point_count"] == 3


def test_preview_csv_header_units(tmp_path: Path):
    csv_path = tmp_path / "units.csv"
    csv_path.write_text(
        "time_s,THRUST (N),P[psi]\n0.0,1.0,10.0\n1.0,2.0,11.0\n",
        encoding="utf-8",
    )
    result = preview_csv_table(str(csv_path), units_in_headers=True)
    assert result["error"] is None
    by_name = {col["name"]: col for col in result["columns"]}
    assert by_name["THRUST"]["unit"] == "N"
    assert by_name["THRUST"]["role"] == "channel"
    assert by_name["THRUST"]["source_name"] == "THRUST"
    assert by_name["P"]["unit"] == "psi"
    assert "THRUST (N)" not in by_name
    thrust_idx = result["columns"].index(by_name["THRUST"])
    assert result["rows"][0][thrust_idx] == 1.0
    assert result["rows"][1][thrust_idx] == 2.0


def test_preview_csv_units_row(tmp_path: Path):
    csv_path = tmp_path / "inputFN.CSV"
    csv_path.write_text(
        "TIME,P1        ,T1        \n"
        "SECONDS,kPa,DEG_C\n"
        "0.200000E-01,0.500000E+02,0.250000E+02\n"
        "0.400000E-01,0.500000E+02,0.240884E+02\n"
        "0.500000E+00,0.935425E+02,0.468283E+01\n",
        encoding="utf-8",
    )
    result = preview_csv_table(str(csv_path), units_in_row=True)
    assert result["error"] is None
    assert result["sampled_rows"] == 3
    assert result["time_column"] == "TIME"
    by_name = {col["name"]: col for col in result["columns"]}
    assert by_name["P1"]["unit"] == "kPa"
    assert by_name["T1"]["unit"] == "DEG_C"
    p_idx = result["columns"].index(by_name["P1"])
    assert abs(result["rows"][0][p_idx] - 50.0) < 1e-6
    assert all("kPa" not in row and "SECONDS" not in row for row in result["rows"])


def test_preview_csv_include_and_rename(tmp_path: Path):
    csv_path = tmp_path / "select.csv"
    csv_path.write_text(
        "time_s,THRUST (N),P[psi]\n0.0,1.0,10.0\n1.0,2.0,11.0\n",
        encoding="utf-8",
    )
    result = preview_csv_table(
        str(csv_path),
        units_in_headers=True,
        channels={
            "mode": "include",
            "include": ["THRUST"],
            "exclude": [],
            "rename": {"THRUST": "EngineThrust"},
            "require": [],
        },
    )
    assert result["error"] is None
    assert [col["name"] for col in result["columns"]] == ["time_s", "EngineThrust"]
    assert result["columns"][1]["source_name"] == "THRUST"
    assert result["columns"][1]["unit"] == "N"
    assert result["rows"][0][1] == 1.0
    assert "P" not in {col["name"] for col in result["columns"]}


def test_preview_csv_empty_and_bad_time(tmp_path: Path):
    empty = tmp_path / "empty.csv"
    empty.write_text("time_s,THRUST\n", encoding="utf-8")
    empty_result = preview_csv_table(str(empty))
    assert empty_result["error"]
    assert "no data rows" in empty_result["error"].lower()
    assert empty_result["rows"] == []

    bad_time = tmp_path / "bad_time.csv"
    bad_time.write_text("time_s,THRUST\nabc,1\ndef,2\n", encoding="utf-8")
    bad_result = preview_csv_table(str(bad_time))
    assert bad_result["error"]
    assert "could not be parsed" in bad_result["error"]
    assert bad_result["rows"] == []


def test_preview_csv_row_cap(tmp_path: Path):
    csv_path = tmp_path / "long.csv"
    lines = ["time_s,value"] + [f"{i},{i * 10}" for i in range(60)]
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = preview_csv_table(str(csv_path), limit_rows=50)
    assert result["error"] is None
    assert result["truncated_rows"] is True
    assert result["sampled_rows"] == 50
    assert len(result["rows"]) == 50
    assert result["rows"][0][0] == 0
    assert result["rows"][49][0] == 49


def test_preview_csv_relative_time_values(tmp_path: Path):
    csv_path = tmp_path / "relative.csv"
    csv_path.write_text(
        "time_s,THRUST\n0.0,1500.0\n1.5,1501.0\n",
        encoding="utf-8",
    )
    result = preview_csv_table(str(csv_path))
    assert result["error"] is None
    assert result["time_kind"] == "relative"
    assert result["time_column"] == "time_s"
    assert result["columns"][0]["role"] == "time"
    assert result["rows"][0][0] == 0.0
    assert result["rows"][1][0] == 1.5
    assert not isinstance(result["rows"][0][0], str)

    _df, _units, time_col, t0_utc = normalize_csv_polars(str(csv_path))
    assert time_col == "time_s"
    assert t0_utc.tzinfo is not None


def test_preview_endpoint_csv_only_and_known_errors(tmp_path: Path):
    missing = tmp_path / "missing.csv"
    try:
        preview_file_v3(FilePreviewRequest(file_path=str(missing)))
        raise AssertionError("missing file should be HTTP 400")
    except HTTPException as exc:
        assert exc.status_code == 400

    empty = tmp_path / "empty.csv"
    empty.write_text("time_s,THRUST\n", encoding="utf-8")
    body = preview_file_v3(FilePreviewRequest(file_path=str(empty)))
    assert body.error
    assert "no data rows" in body.error.lower()

    other = tmp_path / "trace.parquet"
    other.write_text("not a csv", encoding="utf-8")
    try:
        preview_file_v3(FilePreviewRequest(file_path=str(other)))
        raise AssertionError("non-csv should be HTTP 400")
    except HTTPException as exc:
        assert exc.status_code == 400
        assert "CSV-only" in str(exc.detail)
