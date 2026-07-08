"""
Testes para GoogleKeepParser.

Cobre:
- Nota de texto simples
- Nota de checklist
- Nota vazia (deve ser ignorada)
- Nota arquivada/lixeira (deve ser processada, mas com metadata correta)
- Determinismo do source_id (mesma entrada -> mesmo source_id)
- JSON malformado (nao deve derrubar o parser inteiro)
"""

import json
import tempfile
from pathlib import Path

import pytest

from src.parser.google_keep_parser import GoogleKeepParser


def _write_note(tmp_dir: Path, filename: str, payload: dict) -> Path:
    path = tmp_dir / filename
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


@pytest.fixture
def parser():
    return GoogleKeepParser()


def test_parse_simple_text_note(tmp_path, parser):
    _write_note(tmp_path, "nota1.json", {
        "title": "Ideia",
        "textContent": "Comprar leite",
        "isArchived": False,
        "isTrashed": False,
        "createdTimestampUsec": 1610085770000000,
        "userEditedTimestampUsec": 1610085778488000,
        "labels": [{"name": "compras"}],
    })

    records = parser.parse(str(tmp_path))
    assert len(records) == 1
    record = records[0]
    assert record.source == "googlekeep"
    assert "Comprar leite" in record.content["raw_text"]
    assert record.metadata["labels"] == ["compras"]
    assert record.timestamp is not None


def test_parse_checklist_note(tmp_path, parser):
    _write_note(tmp_path, "checklist.json", {
        "title": "Lista de tarefas",
        "listContent": [
            {"text": "Item 1", "isChecked": True},
            {"text": "Item 2", "isChecked": False},
        ],
        "isArchived": False,
        "isTrashed": False,
    })

    records = parser.parse(str(tmp_path))
    assert len(records) == 1
    assert "[x] Item 1" in records[0].content["raw_text"]
    assert "[ ] Item 2" in records[0].content["raw_text"]
    assert records[0].metadata["has_checklist"] is True


def test_empty_note_is_skipped(tmp_path, parser):
    _write_note(tmp_path, "vazia.json", {
        "title": "",
        "textContent": "",
        "listContent": [],
    })

    records = parser.parse(str(tmp_path))
    assert len(records) == 0


def test_archived_and_trashed_metadata(tmp_path, parser):
    _write_note(tmp_path, "arquivada.json", {
        "title": "Nota antiga",
        "textContent": "conteudo",
        "isArchived": True,
        "isTrashed": True,
    })

    records = parser.parse(str(tmp_path))
    assert len(records) == 1
    assert records[0].metadata["is_archived"] is True
    assert records[0].metadata["is_trashed"] is True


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
    bad_path = tmp_path / "corrompida.json"
    bad_path.write_text("{ isso nao e json valido ", encoding="utf-8")

    _write_note(tmp_path, "boa.json", {
        "title": "Nota valida",
        "textContent": "conteudo valido",
    })

    records = parser.parse(str(tmp_path))
    assert len(records) == 1
    assert records[0].content["raw_text"].startswith("Nota valida")


def test_missing_path_raises(parser):
    with pytest.raises(FileNotFoundError):
        parser.parse("/caminho/que/nao/existe/jamais")
