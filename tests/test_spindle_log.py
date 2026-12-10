import os

from logwatch.spindle_log import parse_spindle_log, _speed_label

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "Spindle.LOG")


def test_speed_label_mapping():
    assert _speed_label("Tool6000") == "6000"
    assert _speed_label("tool11000") == "11000"
    assert _speed_label("Tool_Unknown") == "Unknown"
    assert _speed_label("tool_unknown") == "Unknown"
    assert _speed_label("Total") is None  # kein Tool-Schlüssel


def test_parse_missing_file_returns_empty():
    assert parse_spindle_log("/nicht/vorhanden/Spindle.LOG") == []
    assert parse_spindle_log("") == []


def test_parse_reference_fixture():
    spindles = parse_spindle_log(FIXTURE)
    assert len(spindles) == 1
    s = spindles[0]
    assert s["spindle_no"] == 1
    # Total=836:17:40 -> 836*3600 + 17*60 + 40 = 3010660
    assert s["total_runtime_s"] == 3010660

    speeds = {sp["label"]: sp["runtime_s"] for sp in s["speeds"]}
    # Drehzahl 6000: 542:43:39 -> 542*3600 + 43*60 + 39 = 1953819
    assert speeds["6000"] == 1953819
    # Tool_Unknown=00:15:09 -> 909
    assert speeds["Unknown"] == 909
    # mehrere Drehzahlen vorhanden
    assert len(s["speeds"]) >= 3
    assert "11000" in speeds

    # Keine Exceptions, korrekte Typen
    for sp in s["speeds"]:
        assert isinstance(sp["label"], str)
        assert isinstance(sp["runtime_s"], int)


def test_parse_hours_over_24(tmp_path):
    p = tmp_path / "Spindle.LOG"
    p.write_text(
        "[WorkTime_Spindle_1]\r\n"
        "Total=100:00:01\r\n"
        "Tool6000=27:10:22\r\n"
        "Tool_Unknown=00:00:05\r\n",
        encoding="latin-1",
    )
    spindles = parse_spindle_log(str(p))
    assert len(spindles) == 1
    s = spindles[0]
    assert s["total_runtime_s"] == 360001  # 100h + 1s
    speeds = {sp["label"]: sp["runtime_s"] for sp in s["speeds"]}
    assert speeds["6000"] == 97822  # 27:10:22
    assert speeds["Unknown"] == 5


def test_parse_multiple_spindles_and_missing_values(tmp_path):
    p = tmp_path / "Spindle.LOG"
    p.write_text(
        "[WorkTime_Spindle_1]\r\n"
        "Total=01:00:00\r\n"
        "Tool6000=00:30:00\r\n"
        "Tool8000=\r\n"            # leerer Wert -> übersprungen
        "[WorkTime_Spindle_2]\r\n"
        "Total=\r\n"               # leeres Total -> None
        "Tool12000=02:00:00\r\n",
        encoding="latin-1",
    )
    spindles = parse_spindle_log(str(p))
    assert [s["spindle_no"] for s in spindles] == [1, 2]
    s1 = spindles[0]
    labels1 = {sp["label"] for sp in s1["speeds"]}
    assert labels1 == {"6000"}  # leerer Tool8000 wurde übersprungen
    assert s1["total_runtime_s"] == 3600
    s2 = spindles[1]
    assert s2["total_runtime_s"] is None
    assert s2["speeds"][0]["label"] == "12000"


def test_parse_section_without_suffix_defaults_to_1(tmp_path):
    p = tmp_path / "Spindle.LOG"
    p.write_text(
        "[WorkTime_Spindle]\r\n"
        "Total=00:10:00\r\n"
        "Tool5000=00:05:00\r\n",
        encoding="latin-1",
    )
    spindles = parse_spindle_log(str(p))
    assert len(spindles) == 1
    assert spindles[0]["spindle_no"] == 1
