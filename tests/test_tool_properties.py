import os

from logwatch.tool_properties import parse_hms_to_seconds, parse_tool_properties

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "ToolProperties.INI")


def test_parse_hms_basic():
    assert parse_hms_to_seconds("00:00:00") == 0
    assert parse_hms_to_seconds("01:00:00") == 3600
    assert parse_hms_to_seconds("00:01:30") == 90


def test_parse_hms_hours_over_24():
    # Stunden dürfen 24 überschreiten: 27h*3600 + 10m*60 + 22s = 97822
    assert parse_hms_to_seconds("27:10:22") == 97822
    assert parse_hms_to_seconds("100:00:01") == 360001


def test_parse_hms_missing_or_malformed():
    assert parse_hms_to_seconds("") is None
    assert parse_hms_to_seconds(None) is None
    assert parse_hms_to_seconds("abc") is None
    assert parse_hms_to_seconds("1:2:3:4") is None


def test_parse_file_missing_returns_empty():
    assert parse_tool_properties("/nicht/vorhanden/ToolProperties.INI") == []
    assert parse_tool_properties("") == []


def test_parse_reference_fixture():
    tools = parse_tool_properties(FIXTURE)
    assert len(tools) == 129
    # Werkzeugnummern 0..128, aufsteigend sortiert
    assert tools[0]["tool_no"] == 0
    assert tools[-1]["tool_no"] == 128
    assert [t["tool_no"] for t in tools] == list(range(129))

    # Werkzeug 14 hat ActRunTime=27:10:22 -> 97822 Sekunden
    t14 = next(t for t in tools if t["tool_no"] == 14)
    assert t14["type"] == 14
    assert t14["act_runtime_s"] == 97822
    assert t14["max_runtime_s"] == 36000  # 10:00:00
    assert t14["avg_time_per_unit_s"] == 0  # 00:00:00

    # Alle erwarteten Schlüssel vorhanden
    for t in tools:
        assert set(t.keys()) == {
            "tool_no", "type", "act_runtime_s", "max_runtime_s",
            "avg_time_per_unit_s", "diameter",
        }


def test_parse_handles_empty_values_as_none_or_zero():
    tools = parse_tool_properties(FIXTURE)
    # Es darf keine Exception geben und die Felder sind int/float/None
    for t in tools:
        assert t["act_runtime_s"] is None or isinstance(t["act_runtime_s"], int)
        assert t["diameter"] is None or isinstance(t["diameter"], float)
