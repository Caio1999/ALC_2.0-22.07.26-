import pytest
from src.parser.daylio_parser import DaylioParser
from src.core.schema_models import CoreRecord

def test_daylio_parser_returns_list():
    parser = DaylioParser()
    records = parser.parse("raw/daylio/daylio_export_2026_07_02.csv")
    assert isinstance(records, list)
    assert len(records) > 0  # espera que o CSV tenha pelo menos uma linha

def test_daylio_parser_returns_core_records():
    parser = DaylioParser()
    records = parser.parse("raw/daylio/daylio_export_2026_07_02.csv")
    for r in records:
        assert isinstance(r, CoreRecord)
        assert r.id is not None
        assert r.timestamp is not None
        assert r.content.raw_text != ""