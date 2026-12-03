"""Parser determinístico para capturas OCR do iDailyDiary (Onda 2 — P09, RapidOCR PP-OCRv4)."""
from __future__ import annotations

import hashlib
import json
import logging
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, List

from PIL import Image, UnidentifiedImageError

from scripts.extract_idailydiary_ocr import extract_clean_text_from_image
from src.core.schema_models import CoreRecord
from src.core.versioning import IdentityMode, IdentityPolicy
from src.parser.base import BaseParser
from src.parser.source_adapters import SourceAdapterRecord, adapter_record, iso_timestamp

logger = logging.getLogger(__name__)
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

_EN_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "0ctober": 10, "november": 11, "december": 12,
}
_PT_MONTHS = {
    "janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4, "maio": 5, "junho": 6,
    "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12,
}
_RE_EN_HEADER = re.compile(
    r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[,\s]*"
    r"(January|February|March|April|May|June|July|August|September|October|0ctober|November|December)"
    r"\s*(\d{1,2})[,\s]+(20\d{2})\b",
    re.IGNORECASE,
)
_RE_PT_HEADER = re.compile(
    r"(?:segunda-feira|ter[çc]a-feira|quarta-feira|quinta-feira|sexta-feira|s[áa]bado|sabado|domingo)[,\s]*"
    r"(\d{1,2})\s*de\s*"
    r"(janeiro|fevereiro|mar[çc]o|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)"
    r"\s*de\s*(20\d{2})\b",
    re.IGNORECASE,
)
_RE_PAGE = re.compile(r"\bPage\s*(\d+)\b", re.IGNORECASE)
_RE_ENTRY_TIME = re.compile(r"(?:^|\s)([01]?\d|2[0-3]):([0-5]\d)\s*[A-Za-zÀ-ÿ0-9]")
_RE_FN_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[\s_-]+(\d{2})[_:.](\d{2})[_:.](\d{2}))?")
_RE_FN_CAPTURE = re.compile(r"^Capture(\d{2})-(\d{2})-(\d{4})-(\d{2})\.(\d{2})\.(\d{2})", re.IGNORECASE)
_RE_FN_DMY = re.compile(r"^(\d{2})\.(\d{2})\.(\d{2,4})(.*)$")
_RE_FN_DM = re.compile(r"^(\d{2})\.(\d{2})(?!\.\d)(.*)$")


@dataclass(frozen=True)
class _DiaryMaterial:
    source_item_id: str
    source_state: dict[str, Any]
    raw_text: str
    normalized_text: str
    timestamp: datetime
    legacy_source_id: str


class IDailyDiaryParser(BaseParser):
    """iDailyDiary OCR parser implementing BaseParser and logical V4 SourceAdapterRecord."""

    SOURCE_NAME = "idailydiary"
    PARSER_VERSION = "2.1.0"
    OCR_MODEL = "rapidocr-onnxruntime:pp-ocrv4-up2.5-viterbi"

    def parse(self, path: str) -> List[CoreRecord]:
        materials = self._load_materials(Path(path))
        now = datetime.now(timezone.utc)
        return [
            CoreRecord.model_validate(
                {
                    "id": str(uuid.uuid4()),
                    "source": self.SOURCE_NAME,
                    "source_id": mat.legacy_source_id,
                    **self._record_data(
                        mat,
                        timestamp=mat.timestamp,
                        ingestion_timestamp=now,
                        origin_file=mat.source_state.get("filename"),
                    ),
                }
            )
            for mat in materials
        ]

    def build_v4_records(self, path: str, *, ingestion_timestamp: datetime) -> list[SourceAdapterRecord]:
        return [
            adapter_record(
                source=self.SOURCE_NAME,
                parser_version=self.PARSER_VERSION,
                source_state=mat.source_state,
                identity=IdentityPolicy(mode=IdentityMode.LOGICAL, source_item_id=mat.source_item_id),
                record_data=self._record_data(
                    mat,
                    timestamp=mat.timestamp,
                    ingestion_timestamp=ingestion_timestamp,
                    origin_file=None,
                ),
                legacy_source_id=mat.legacy_source_id,
            )
            for mat in self._load_materials(Path(path))
        ]

    def _load_materials(self, root: Path) -> list[_DiaryMaterial]:
        if not root.exists():
            raise FileNotFoundError(f"Caminho não encontrado: {root}")
        raw_items: list[dict[str, Any]] = []
        if root.is_file() and root.suffix.lower() == ".json":
            payload = json.loads(root.read_text(encoding="utf-8"))
            raw_items = payload.get("records", []) if isinstance(payload, dict) else payload
        elif root.is_dir():
            manifest = root / "ocr_extracted.json"
            if manifest.exists():
                payload = json.loads(manifest.read_text(encoding="utf-8"))
                raw_items = payload.get("records", []) if isinstance(payload, dict) else payload
            else:
                for img_path in sorted(f for f in root.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTS):
                    sha256 = hashlib.sha256(img_path.read_bytes()).hexdigest()
                    mtime_iso = datetime.fromtimestamp(img_path.stat().st_mtime, tz=timezone.utc).isoformat()
                    try:
                        with Image.open(img_path) as img:
                            ocr_text = extract_clean_text_from_image(img)
                    except (UnidentifiedImageError, OSError) as exc:
                        logger.warning("Imagem corrompida ignorada (%s): %s", img_path.name, exc)
                        continue
                    raw_items.append({"filename": img_path.name, "image_sha256": sha256, "mtime_iso": mtime_iso, "ocr_text": ocr_text})
        else:
            raise ValueError(f"Entrada não suportada para IDailyDiaryParser: {root}")

        grouped: dict[str, list[dict[str, Any]]] = {}
        for idx, item in enumerate(sorted(raw_items, key=lambda x: str(x.get("filename", "")))):
            fn = str(item.get("filename") or f"entry_{idx}.png").strip()
            ocr_text = str(item.get("ocr_text") or "").strip()
            if not ocr_text or ocr_text.startswith("[OCR_UNREADABLE:"):
                logger.warning("Captura iDailyDiary sem texto OCR válido ignorada: %s", fn)
                continue
            sha = str(item.get("image_sha256") or hashlib.sha256(f"{fn}:{ocr_text}".encode("utf-8")).hexdigest())
            grouped.setdefault(sha, []).append({**item, "filename": fn, "image_sha256": sha, "ocr_text": ocr_text})

        materials: list[_DiaryMaterial] = []
        for idx, (sha, items) in enumerate(sorted(grouped.items(), key=lambda kv: kv[1][0]["filename"])):
            aliases = sorted({it["filename"] for it in items})
            primary = next(it for it in items if it["filename"] == aliases[0])
            mat = self._build_material(primary, aliases=aliases, sequence_index=idx)
            if mat is not None:
                materials.append(mat)
        return materials

    def _build_material(self, item: dict[str, Any], *, aliases: list[str], sequence_index: int) -> _DiaryMaterial | None:
        filename = aliases[0]
        ocr_text = item["ocr_text"]
        image_sha256 = item["image_sha256"]
        page_num = self._extract_page_number(ocr_text, filename)
        ts, date_source = self._resolve_timestamp(
            ocr_text=ocr_text, filename=filename, mtime_iso=item.get("mtime_iso"), page_num=page_num, sequence_index=sequence_index
        )
        cleaned = self._clean_diary_text(ocr_text)
        normalized = " ".join((cleaned or ocr_text).split())
        source_item_id = f"{self.SOURCE_NAME}:{image_sha256}"
        source_state = {
            "image_sha256": image_sha256,
            "filename": filename,
            "aliases": aliases,
            "resolved_date": ts.strftime("%Y-%m-%d"),
            "date_resolution": date_source,
            "page_number": page_num,
        }
        return _DiaryMaterial(source_item_id, source_state, ocr_text, normalized, ts, source_item_id)

    @staticmethod
    def _extract_page_number(ocr_text: str, filename: str) -> int:
        m = _RE_PAGE.search(ocr_text)
        if m:
            return int(m.group(1))
        m_fn = re.search(r"[-_\s](\d+)(?:-\.)?\.[A-Za-z]+$", filename)
        if m_fn and 1 <= int(m_fn.group(1)) <= 30:
            return int(m_fn.group(1))
        return 1

    @staticmethod
    def _clean_diary_text(ocr_text: str) -> str:
        lines = [ln.strip() for ln in ocr_text.splitlines() if ln.strip()]
        start_idx = next((i for i, ln in enumerate(lines) if _RE_EN_HEADER.search(ln) or _RE_PT_HEADER.search(ln)), 0)
        kept = lines[start_idx:] if start_idx > 0 else lines
        return "\n".join(ln for ln in kept if not ln.lower().startswith(("file edt view", "file edit view", "arquivo editar exibir"))).strip()

    @classmethod
    def _resolve_timestamp(cls, *, ocr_text: str, filename: str, mtime_iso: str | None, page_num: int, sequence_index: int) -> tuple[datetime, str]:
        m_time = _RE_ENTRY_TIME.search(ocr_text)
        entry_hour, entry_min = (int(m_time.group(1)), int(m_time.group(2))) if m_time else (0, 0)
        offset_sec = min(59, max(0, (page_num - 1) if page_num > 1 else (sequence_index % 60)))
        for rx, months, label, d_first in ((_RE_EN_HEADER, _EN_MONTHS, "ocr_header_en", False), (_RE_PT_HEADER, _PT_MONTHS, "ocr_header_pt", True)):
            m = rx.search(ocr_text)
            if m:
                day = int(m.group(1 if d_first else 2))
                month = months[m.group(2 if d_first else 1).lower()]
                year = int(m.group(3))
                try:
                    return datetime(year, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc), label
                except ValueError:
                    pass
        stem = Path(filename).stem
        m_iso = _RE_FN_ISO.match(stem)
        if m_iso:
            try:
                return datetime(int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3)), int(m_iso.group(4) or entry_hour), int(m_iso.group(5) or entry_min), int(m_iso.group(6) or offset_sec), tzinfo=timezone.utc), "filename_iso"
            except ValueError:
                pass
        m_cap = _RE_FN_CAPTURE.match(stem)
        if m_cap:
            try:
                return datetime(int(m_cap.group(3)), int(m_cap.group(2)), int(m_cap.group(1)), int(m_cap.group(4)), int(m_cap.group(5)), int(m_cap.group(6)), tzinfo=timezone.utc), "filename_capture"
            except ValueError:
                pass
        m_dmy = _RE_FN_DMY.match(stem)
        if m_dmy:
            a, b, y_raw = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
            day, month = (b, a) if b > 12 else (a, b)
            try:
                return datetime(y_raw if y_raw >= 100 else 2000 + y_raw, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc), "filename_dmy"
            except ValueError:
                pass
        m_dm = _RE_FN_DM.match(stem)
        if m_dm:
            a, b = int(m_dm.group(1)), int(m_dm.group(2))
            day, month = (b, a) if b > 12 else (a, b)
            try:
                return datetime(2020, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc), "filename_dm_2020"
            except ValueError:
                pass
        if mtime_iso:
            try:
                dt = datetime.fromisoformat(str(mtime_iso).replace("Z", "+00:00"))
                return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)), "filesystem_mtime"
            except ValueError:
                pass
        return datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=sequence_index), "deterministic_epoch"

    def _record_data(self, material: _DiaryMaterial, *, timestamp: datetime, ingestion_timestamp: datetime, origin_file: str | None) -> dict[str, Any]:
        return {
            "schema_version": "1.1.0",
            "system_status": "active",
            "type": "DIARY_ENTRY",
            "timestamp": iso_timestamp(timestamp),
            "content": {"raw_text": material.raw_text, "normalized_text": material.normalized_text},
            "entities": [],
            "events": [],
            "relations": [],
            "provenance": {
                "origin_system": self.SOURCE_NAME,
                "origin_file": origin_file,
                "ingestion_method": "rapidocr_onnx_image",
                "ingestion_timestamp": iso_timestamp(ingestion_timestamp),
                "parser_version": self.PARSER_VERSION,
                "ai_processing_context": {"model_or_service_used": self.OCR_MODEL, "operation_type": "ocr_extraction"},
            },
            "confidence": 1,
        }
