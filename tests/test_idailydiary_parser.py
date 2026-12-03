"""Testes unitários determinísticos para o IDailyDiaryParser (Onda 2 — P09)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from src.core.schema_models import CoreRecord
from src.parser.base import BaseParser
from src.parser.idailydiary_parser import IDailyDiaryParser


def test_idailydiary_parser_implements_base_parser(tmp_path: Path) -> None:
    manifest = {
        "source": "idailydiary",
        "records": [
            {
                "filename": "07.09.20 - 1.png",
                "image_sha256": "a" * 64,
                "mtime_iso": "2020-09-07T12:00:00+00:00",
                "ocr_text": (
                    "File Edit View\n"
                    "Monday, September 7, 2020 (Today) - Page 1\n"
                    "08:09 Hoje comecei um novo caderno de reflexões.\n"
                ),
            },
            {
                "filename": "Capture30-07-2018-02.35.59.jpg",
                "image_sha256": "d" * 64,
                "mtime_iso": "2018-07-30T05:35:59+00:00",
                "ocr_text": "[OCR_UNREADABLE: Capture30-07-2018-02.35.59.jpg (UnidentifiedImageError)]",
            },
        ],
    }
    (tmp_path / "ocr_extracted.json").write_text(
        json.dumps(manifest, ensure_ascii=False), encoding="utf-8"
    )

    parser = IDailyDiaryParser()
    assert isinstance(parser, BaseParser)

    records = parser.parse(str(tmp_path))
    assert len(records) == 1
    rec = records[0]
    assert isinstance(rec, CoreRecord)
    assert rec.source == "idailydiary"
    assert rec.type == "DIARY_ENTRY"
    assert rec.timestamp == datetime(2020, 9, 7, 8, 9, 0, tzinfo=timezone.utc)
    assert "Hoje comecei um novo caderno de reflexões." in rec.content.normalized_text
    assert not rec.content.normalized_text.startswith("File Edit View")
