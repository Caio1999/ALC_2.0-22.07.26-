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


def test_daylio_parser_creates_entities_for_activities(tmp_path):
    path = _write_csv(
        tmp_path,
        "date,mood,note,activity\n2025-01-01,good,nota,correr\n",
    )

    record = DaylioParser().parse(str(path))[0]

    assert len(record.entities) == 1
    assert record.entities[0].type == "BEHAVIOR"
    assert record.entities[0].name == "correr"


def test_daylio_parser_handles_missing_columns_gracefully(tmp_path):
    path = _write_csv(tmp_path, "date\n2025-01-01\n")

    records = DaylioParser().parse(str(path))

    assert len(records) == 1
    assert records[0].system_status == "active"


def test_daylio_parser_quarantines_invalid_date(tmp_path):
    path = _write_csv(tmp_path, "date,mood\ninvalid_date,good\n")

    records = DaylioParser().parse(str(path))

    assert len(records) == 1
    assert records[0].system_status == "quarantine"
    assert records[0].confidence < 1.0


def test_daylio_parser_handles_empty_csv(tmp_path):
    path = _write_csv(tmp_path, "date,mood,note\n")

    assert DaylioParser().parse(str(path)) == []
