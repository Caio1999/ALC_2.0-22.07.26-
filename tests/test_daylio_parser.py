from datetime import datetime, timezone
from pathlib import Path

from src.core.schema_models import CoreRecord
from src.parser.daylio_parser import DaylioParser


def _write_csv(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "daylio.csv"
    path.write_text(content, encoding="utf-8")
    return path


def test_daylio_parser_returns_list_of_core_records(tmp_path):
    path = _write_csv(
        tmp_path,
        "date,mood,note,activity\n2025-01-01,good,nota,correr\n",
    )

    records = DaylioParser().parse(str(path))

    assert isinstance(records, list)
    assert len(records) == 1
    assert isinstance(records[0], CoreRecord)
    assert records[0].content.raw_text


def test_daylio_parser_creates_behavior_events_for_activities(tmp_path):
    path = _write_csv(
        tmp_path,
        "date,mood,note,activity\n2025-01-01,good,nota,correr\n",
    )

    record = DaylioParser().parse(str(path))[0]

    assert record.entities == []
    assert len(record.events) == 1
    event = record.events[0]
    assert event.type == "BEHAVIOR"
    assert event.description == "correr"
    assert event.start_time == datetime(2025, 1, 1)
    assert event.confidence == 1.0


def test_daylio_activity_events_are_distinct_and_deterministic(tmp_path):
    path = _write_csv(
        tmp_path,
        "date,mood,note,activity_b,activity_a\n2025-01-01,good,nota,correr,caminhar\n",
    )

    first = DaylioParser().parse(str(path))[0]
    second = DaylioParser().parse(str(path))[0]

    assert first.entities == []
    assert [event.type for event in first.events] == ["BEHAVIOR", "BEHAVIOR"]
    assert [event.description for event in first.events] == ["caminhar", "correr"]
    assert [event.event_id for event in first.events] == [event.event_id for event in second.events]
    assert len({event.event_id for event in first.events}) == 2


def test_daylio_duplicate_activity_events_are_distinct_and_repeatable(
    tmp_path, monkeypatch
):
    path = _write_csv(
        tmp_path,
        "date,mood,note,activity_a,activity_b\n"
        "2025-01-01,good,nota,correr,correr\n",
    )

    class ForbiddenClock:
        @classmethod
        def now(cls):
            raise AssertionError("duplicate event identity must not use the clock")

    def forbidden_uuid4():
        raise AssertionError("duplicate event identity must not use random UUIDs")

    monkeypatch.setattr("src.parser.daylio_parser.datetime", ForbiddenClock)
    monkeypatch.setattr("src.parser.daylio_parser.uuid.uuid4", forbidden_uuid4)
    ingestion_timestamp = datetime(2026, 8, 29, tzinfo=timezone.utc)

    first = DaylioParser().build_v4_records(
        str(path), ingestion_timestamp=ingestion_timestamp
    )[0]
    second = DaylioParser().build_v4_records(
        str(path), ingestion_timestamp=ingestion_timestamp
    )[0]

    assert len(first.record_data["events"]) == 2
    assert [event["type"] for event in first.record_data["events"]] == [
        "BEHAVIOR",
        "BEHAVIOR",
    ]
    assert [event["description"] for event in first.record_data["events"]] == [
        "correr",
        "correr",
    ]
    first_ids = [event["event_id"] for event in first.record_data["events"]]
    second_ids = [event["event_id"] for event in second.record_data["events"]]
    assert first_ids[0] != first_ids[1]
    assert first_ids == second_ids


def test_daylio_v4_activity_events_use_only_source_timestamp(tmp_path, monkeypatch):
    path = _write_csv(
        tmp_path,
        "date,mood,note,activity\n2025-01-01,good,nota,correr\n",
    )

    class ClockForbidden:
        @classmethod
        def now(cls):
            raise AssertionError("V4 Daylio must not consult the execution clock")

    monkeypatch.setattr("src.parser.daylio_parser.datetime", ClockForbidden)
    record = DaylioParser().build_v4_records(
        str(path), ingestion_timestamp=datetime(2026, 8, 29, tzinfo=timezone.utc)
    )[0]

    assert record.record_data["entities"] == []
    event = record.record_data["events"][0]
    assert event["start_time"] == "2025-01-01T00:00:00"
    assert event["description"] == "correr"
    assert event["confidence"] == 1
    assert record.candidate.record_state["entities"] == []
    assert record.candidate.record_state["events"] == [
        {key: value for key, value in event.items() if key != "event_id"}
    ]


def test_daylio_parser_handles_missing_columns_gracefully(tmp_path):
    path = _write_csv(tmp_path, "date\n2025-01-01\n")

    records = DaylioParser().parse(str(path))

    assert len(records) == 1
    assert records[0].system_status == "active"
    assert records[0].events == []


def test_daylio_parser_quarantines_invalid_date(tmp_path):
    path = _write_csv(tmp_path, "date,mood\ninvalid_date,good\n")

    records = DaylioParser().parse(str(path))

    assert len(records) == 1
    assert records[0].system_status == "quarantine"
    assert records[0].confidence < 1.0


def test_daylio_parser_handles_empty_csv(tmp_path):
    path = _write_csv(tmp_path, "date,mood,note\n")

    assert DaylioParser().parse(str(path)) == []
