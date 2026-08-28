import json
from pathlib import Path

import pytest

from src.core.schema_models import CoreRecord
from src.parser.google_keep_parser import GoogleKeepParser


def _write_note(tmp_dir: Path, filename: str, payload: dict) -> Path:
    path = tmp_dir / filename
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


@pytest.fixture
def parser():
    return GoogleKeepParser()


def test_parse_simple_text_note_returns_core_record(tmp_path, parser):
    _write_note(
        tmp_path,
        "nota1.json",
        {
            "title": "Ideia",
            "textContent": "Comprar leite",
            "createdTimestampUsec": 1610085770000000,
            "userEditedTimestampUsec": 1610085778488000,
            "labels": [{"name": "compras"}],
        },
    )

    records = parser.parse(str(tmp_path))

    assert len(records) == 1
    assert isinstance(records[0], CoreRecord)
    assert records[0].source == "googlekeep"
    assert "Comprar leite" in records[0].content.raw_text


def test_parse_checklist_note(tmp_path, parser):
    _write_note(
        tmp_path,
        "checklist.json",
        {
            "title": "Lista de tarefas",
            "listContent": [
                {"text": "Item 1", "isChecked": True},
                {"text": "Item 2", "isChecked": False},
            ],
            "createdTimestampUsec": 1610085770000000,
        },
    )

    record = parser.parse(str(tmp_path))[0]

    assert "[x] Item 1" in record.content.raw_text
    assert "[ ] Item 2" in record.content.raw_text


def test_empty_note_is_skipped(tmp_path, parser):
    _write_note(tmp_path, "vazia.json", {"title": "", "textContent": ""})

    assert parser.parse(str(tmp_path)) == []


def test_source_id_is_deterministic(tmp_path, parser):
    payload = {
        "title": "Determinismo",
        "textContent": "mesmo conteudo",
        "createdTimestampUsec": 1610085770000000,
    }
    _write_note(tmp_path, "a.json", payload)

    records_1 = parser.parse(str(tmp_path))
    records_2 = parser.parse(str(tmp_path))

    assert records_1[0].source_id == records_2[0].source_id
    assert records_1[0].source_id.startswith("googlekeep:")


def test_malformed_json_does_not_crash_parser(tmp_path, parser):
    (tmp_path / "corrompida.json").write_text("{ isso nao e json valido ", encoding="utf-8")
    _write_note(
        tmp_path,
        "boa.json",
        {"title": "Nota valida", "textContent": "conteudo valido"},
    )

    records = parser.parse(str(tmp_path))

    assert len(records) == 1
    assert records[0].content.raw_text.startswith("Nota valida")


def test_missing_path_raises(parser):
    with pytest.raises(FileNotFoundError):
        parser.parse("/caminho/que/nao/existe/jamais")
