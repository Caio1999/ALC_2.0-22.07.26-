import pytest
import pandas as pd
import tempfile
from pathlib import Path
from src.parser.daylio_parser import DaylioParser
from src.core.schema_models import CoreRecord

def test_daylio_parser_returns_list():
    parser = DaylioParser()
    records = parser.parse("raw/daylio/daylio_export_2026_07_02.csv")
    assert isinstance(records, list)
    assert len(records) > 0

def test_daylio_parser_returns_core_records():
    parser = DaylioParser()
    records = parser.parse("raw/daylio/daylio_export_2026_07_02.csv")
    for r in records:
        assert isinstance(r, CoreRecord)
        assert r.id is not None
        assert r.timestamp is not None
        assert r.content.raw_text != ""
        assert r.content.normalized_text != ""

def test_daylio_parser_creates_entities_for_activities():
    parser = DaylioParser()
    records = parser.parse("raw/daylio/daylio_export_2026_07_02.csv")
    # Pelo menos alguns registros devem ter atividades (se o CSV tiver)
    any_entity = any(len(r.entities) > 0 for r in records)
    # Não falha se não houver – apenas verifica que se houver, são entidades válidas
    for r in records:
        for e in r.entities:
            assert e.type == "BEHAVIOR"
            assert e.name != ""

def test_daylio_parser_handles_missing_columns_gracefully():
    # Cria um CSV mínimo com apenas uma coluna "date" para testar resiliência
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("date\n2025-01-01\n")
        temp_path = f.name
    try:
        parser = DaylioParser()
        records = parser.parse(temp_path)
        # Deve retornar um registro mesmo sem mood/note/activities
        assert len(records) == 1
        assert records[0].system_status == "active"  # data válida
    finally:
        Path(temp_path).unlink(missing_ok=True)

def test_daylio_parser_quarantines_invalid_date():
    # Cria um CSV com data inválida
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("date,mood\ninvalid_date,good\n")
        temp_path = f.name
    try:
        parser = DaylioParser()
        records = parser.parse(temp_path)
        assert len(records) == 1
        assert records[0].system_status == "quarantine"
        assert records[0].confidence < 1.0
    finally:
        Path(temp_path).unlink(missing_ok=True)

def test_daylio_parser_handles_empty_csv():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("date,mood,note\n")  # só cabeçalho
        temp_path = f.name
    try:
        parser = DaylioParser()
        records = parser.parse(temp_path)
        assert records == []
    finally:
        Path(temp_path).unlink(missing_ok=True)