"""Testes unitários do parser e extrator RapidOCR PP-OCRv4 do iDailyDiary (P09)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

import scripts.extract_idailydiary_ocr as ocr_mod
from src.core.versioning import IdentityMode
from src.parser.idailydiary_parser import IDailyDiaryParser


def test_idailydiary_dedup_and_dates(tmp_path: Path) -> None:
    manifest = tmp_path / "ocr_extracted.json"
    manifest.write_text(
        json.dumps(
            {
                "engine": "rapidocr-onnxruntime:pp-ocrv4",
                "records": [
                    {
                        "filename": "a_first.jpg",
                        "image_sha256": "sha_dup_1",
                        "ocr_text": "Monday, October 15, 2018\n09:30 Reflexão matinal importante.",
                    },
                    {
                        "filename": "b_copy.jpg",
                        "image_sha256": "sha_dup_1",
                        "ocr_text": "Monday, October 15, 2018\n09:30 Reflexão matinal importante.",
                    },
                    {
                        "filename": "pt_entry.png",
                        "image_sha256": "sha_pt_2",
                        "ocr_text": "segunda-feira, 20 de maio de 2019\n14:15 Texto em português.",
                    },
                    {
                        "filename": "Capture30-07-2018-02.35.59.jpg",
                        "image_sha256": "sha_bad_3",
                        "ocr_text": "[OCR_UNREADABLE:0]",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    parser = IDailyDiaryParser()
    ts_ing = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
    v4 = parser.build_v4_records(str(manifest), ingestion_timestamp=ts_ing)
    assert len(v4) == 2
    assert v4[0].candidate.identity.mode is IdentityMode.LOGICAL
    assert v4[0].candidate.identity.source_item_id == "idailydiary:sha_dup_1"
    assert v4[0].candidate.source_state["aliases"] == ["a_first.jpg", "b_copy.jpg"]
    assert v4[0].candidate.record_state["timestamp"] == "2018-10-15T09:30:00+00:00"
    assert v4[1].candidate.record_state["timestamp"] == "2019-05-20T14:15:01+00:00"
    recs = parser.parse(str(manifest))
    assert len(recs) == 2
    assert recs[0].provenance.parser_version == "2.1.0"


def test_spatial_chrome_filter(monkeypatch) -> None:
    def fake_engine(arr):
        return (
            [
                ([[10, 5], [120, 5], [120, 20], [10, 20]], "iDailyDiary"),
                ([[50, 150], [400, 150], [400, 180], [50, 180]], "Texto real do diário"),
                ([[10, 980], [100, 980], [100, 995], [10, 995]], "Ready"),
            ],
            None,
        )

    monkeypatch.setattr(ocr_mod, "_get_ocr_engine", lambda: fake_engine)
    img = Image.new("RGB", (1000, 1000), color=(255, 255, 255))
    out = ocr_mod.extract_clean_text_from_image(img)
    assert out == "Texto real do diário"


def test_polish_ocr_text_viterbi_and_page_noise() -> None:
    raw = "A ri al BI U XX AA\nterca-feira,20deagostode2018(Hoje)-Pagel\nL#Page1\n08:0615dias tomando100mg desertralina.Me sinto 6 timo. Estavel. Finalmenteconseguiarrumarmeuhorario,\n2018 sab dom seg ter qua\nagosto 27"
    cleaned = ocr_mod.polish_ocr_text(raw)
    assert "A ri al" not in cleaned
    assert "L#Page1" not in cleaned
    assert "sab dom" not in cleaned
    assert "20 de agosto de 2018" in cleaned
    assert "08:06 15 dias" in cleaned
    assert "tomando 100mg de sertralina. Me sinto ótimo." in cleaned
    assert "Finalmente consegui arrumar meu horario," in cleaned
