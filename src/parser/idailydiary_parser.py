"""Parser determinístico para capturas OCR do iDailyDiary (Onda 2 — P09)."""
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

import pytesseract
from PIL import Image, UnidentifiedImageError

from src.core.schema_models import CoreRecord
from src.core.versioning import IdentityMode, IdentityPolicy
from src.parser.base import BaseParser
from src.parser.source_adapters import SourceAdapterRecord, adapter_record, iso_timestamp

logger = logging.getLogger(__name__)

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

_EN_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}

_PT_MONTHS = {
    "janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4,
    "maio": 5, "junho": 6, "julho": 7, "agosto": 8,
    "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12,
}

_RE_EN_HEADER = re.compile(
    r"\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[,\s]+"
    r"(January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+(\d{1,2})[,\s]+(20\d{2})\b",
    re.IGNORECASE,
)

_RE_PT_HEADER = re.compile(
    r"\b(?:segunda-feira|ter[çc]a-feira|quarta-feira|quinta-feira|sexta-feira|s[áa]bado|domingo)[,\s]+"
    r"(\d{1,2})\s+de\s+"
    r"(janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)"
    r"\s+de\s+(20\d{2})\b",
    re.IGNORECASE,
)

_RE_PAGE = re.compile(r"\bPage\s+(\d+)\b", re.IGNORECASE)
_RE_ENTRY_TIME = re.compile(r"(?:^|\s)([01]?\d|2[0-3]):([0-5]\d)\s+[A-Za-zÀ-ÿ]")

_RE_FN_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[\s_-]+(\d{2})[_:.](\d{2})[_:.](\d{2}))?")
_RE_FN_CAPTURE = re.compile(r"^Capture(\d{2})-(\d{2})-(\d{4})-(\d{2})\.(\d{2})\.(\d{2})", re.IGNORECASE)
_RE_FN_DMY = re.compile(r"^(\d{2})\.(\d{2})\.(\d{2,4})(.*)$")
_RE_FN_DM = re.compile(r"^(\d{2})\.(\d{2})(?!\.\d)(.*)$")


@dataclass(frozen=True)
class _DiaryMaterial:
    source_state: dict[str, Any]
    raw_text: str
    normalized_text: str
    timestamp: datetime
    legacy_source_id: str


class IDailyDiaryParser(BaseParser):
    """iDailyDiary OCR parser implementing BaseParser and V4 SourceAdapterRecord."""

    SOURCE_NAME = "idailydiary"
    PARSER_VERSION = "1.0.0"
    OCR_MODEL = "tesseract-ocr-5.3.4:por+eng"

    def parse(self, path: str) -> List[CoreRecord]:
        materials = self._load_materials(Path(path))
        now = datetime.now(timezone.utc)
        records: list[CoreRecord] = []
        for mat in materials:
            records.append(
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
            )
        return records

    def build_v4_records(
        self, path: str, *, ingestion_timestamp: datetime
    ) -> list[SourceAdapterRecord]:
        materials = self._load_materials(Path(path))
        adapted: list[SourceAdapterRecord] = []
        for mat in materials:
            adapted.append(
                adapter_record(
                    source=self.SOURCE_NAME,
                    parser_version=self.PARSER_VERSION,
                    source_state=mat.source_state,
                    identity=IdentityPolicy(mode=IdentityMode.MULTISET),
                    record_data=self._record_data(
                        mat,
                        timestamp=mat.timestamp,
                        ingestion_timestamp=ingestion_timestamp,
                        origin_file=None,
                    ),
                    legacy_source_id=mat.legacy_source_id,
                )
            )
        return adapted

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
                for img_path in sorted(
                    f for f in root.iterdir()
                    if f.is_file() and f.suffix.lower() in IMAGE_EXTS
                ):
                    raw_bytes = img_path.read_bytes()
                    sha256 = hashlib.sha256(raw_bytes).hexdigest()
                    mtime_iso = datetime.fromtimestamp(
                        img_path.stat().st_mtime, tz=timezone.utc
                    ).isoformat()
                    try:
                        with Image.open(img_path) as img:
                            if img.mode not in ("RGB", "L"):
                                img = img.convert("RGB")
                            ocr_text = pytesseract.image_to_string(img, lang="por+eng")
                    except (UnidentifiedImageError, OSError) as exc:
                        logger.warning("Imagem corrompida ignorada (%s): %s", img_path.name, exc)
                        continue
                    raw_items.append(
                        {
                            "filename": img_path.name,
                            "image_sha256": sha256,
                            "mtime_iso": mtime_iso,
                            "ocr_text": ocr_text,
                        }
                    )
        else:
            raise ValueError(f"Entrada não suportada para IDailyDiaryParser: {root}")

        materials: list[_DiaryMaterial] = []
        for idx, item in enumerate(sorted(raw_items, key=lambda x: str(x.get("filename", "")))):
            mat = self._build_material(item, sequence_index=idx)
            if mat is not None:
                materials.append(mat)
        return materials

    def _build_material(self, item: dict[str, Any], *, sequence_index: int) -> _DiaryMaterial | None:
        filename = str(item.get("filename") or f"entry_{sequence_index}.png").strip()
        ocr_text = str(item.get("ocr_text") or "").strip()
        if not ocr_text or ocr_text.startswith("[OCR_UNREADABLE:"):
            logger.warning("Captura iDailyDiary sem texto OCR válido ignorada: %s", filename)
            return None

        image_sha256 = str(
            item.get("image_sha256")
            or hashlib.sha256(f"{filename}:{ocr_text}".encode("utf-8")).hexdigest()
        )
        mtime_iso = item.get("mtime_iso")

        page_num = self._extract_page_number(ocr_text, filename)
        ts, date_source = self._resolve_timestamp(
            ocr_text=ocr_text,
            filename=filename,
            mtime_iso=mtime_iso,
            page_num=page_num,
            sequence_index=sequence_index,
        )
        cleaned = self._clean_diary_text(ocr_text)
        normalized = " ".join((cleaned or ocr_text).split())

        source_state = {
            "image_sha256": image_sha256,
            "filename": filename,
            "resolved_date": ts.strftime("%Y-%m-%d"),
            "date_resolution": date_source,
            "page_number": page_num,
            "raw_ocr_text": ocr_text,
        }
        legacy_source_id = f"{self.SOURCE_NAME}:{image_sha256}"
        return _DiaryMaterial(
            source_state=source_state,
            raw_text=ocr_text,
            normalized_text=normalized,
            timestamp=ts,
            legacy_source_id=legacy_source_id,
        )

    @staticmethod
    def _extract_page_number(ocr_text: str, filename: str) -> int:
        m = _RE_PAGE.search(ocr_text)
        if m:
            return int(m.group(1))
        m_fn = re.search(r"[-_\s](\d+)(?:-\.)?\.[A-Za-z]+$", filename)
        if m_fn:
            val = int(m_fn.group(1))
            if 1 <= val <= 30:
                return val
        return 1

    @staticmethod
    def _clean_diary_text(ocr_text: str) -> str:
        lines = [ln.strip() for ln in ocr_text.splitlines() if ln.strip()]
        start_idx = 0
        for i, ln in enumerate(lines):
            if _RE_EN_HEADER.search(ln) or _RE_PT_HEADER.search(ln):
                start_idx = i
                break
        kept = lines[start_idx:] if start_idx > 0 else lines
        filtered = [
            ln for ln in kept
            if not ln.lower().startswith(("file edt view", "file edit view", "arquivo editar exibir"))
        ]
        return "\n".join(filtered).strip()

    @classmethod
    def _resolve_timestamp(
        cls,
        *,
        ocr_text: str,
        filename: str,
        mtime_iso: str | None,
        page_num: int,
        sequence_index: int,
    ) -> tuple[datetime, str]:
        entry_hour, entry_min = 0, 0
        m_time = _RE_ENTRY_TIME.search(ocr_text)
        if m_time:
            entry_hour = int(m_time.group(1))
            entry_min = int(m_time.group(2))

        offset_sec = min(59, max(0, (page_num - 1) if page_num > 1 else (sequence_index % 60)))

        # 1. Cabeçalho inglês dentro do OCR
        m_en = _RE_EN_HEADER.search(ocr_text)
        if m_en:
            month = _EN_MONTHS[m_en.group(1).lower()]
            day = int(m_en.group(2))
            year = int(m_en.group(3))
            try:
                dt = datetime(year, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc)
                return dt, "ocr_header_en"
            except ValueError:
                pass

        # 2. Cabeçalho português dentro do OCR
        m_pt = _RE_PT_HEADER.search(ocr_text)
        if m_pt:
            day = int(m_pt.group(1))
            month = _PT_MONTHS[m_pt.group(2).lower()]
            year = int(m_pt.group(3))
            try:
                dt = datetime(year, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc)
                return dt, "ocr_header_pt"
            except ValueError:
                pass

        stem = Path(filename).stem

        # 3. Filename ISO YYYY-MM-DD[ HH_MM_SS]
        m_iso = _RE_FN_ISO.match(stem)
        if m_iso:
            y, mo, d = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
            hh = int(m_iso.group(4)) if m_iso.group(4) else entry_hour
            mm = int(m_iso.group(5)) if m_iso.group(5) else entry_min
            ss = int(m_iso.group(6)) if m_iso.group(6) else offset_sec
            try:
                return datetime(y, mo, d, hh, mm, ss, tzinfo=timezone.utc), "filename_iso"
            except ValueError:
                pass

        # 4. Filename CaptureDD-MM-YYYY-HH.MM.SS
        m_cap = _RE_FN_CAPTURE.match(stem)
        if m_cap:
            d, mo, y = int(m_cap.group(1)), int(m_cap.group(2)), int(m_cap.group(3))
            hh, mm, ss = int(m_cap.group(4)), int(m_cap.group(5)), int(m_cap.group(6))
            try:
                return datetime(y, mo, d, hh, mm, ss, tzinfo=timezone.utc), "filename_capture"
            except ValueError:
                pass

        # 5. Filename XX.XX.YY
        m_dmy = _RE_FN_DMY.match(stem)
        if m_dmy:
            a, b, y_raw = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
            year = y_raw if y_raw >= 100 else 2000 + y_raw
            day, month = (b, a) if b > 12 else (a, b)
            try:
                return datetime(year, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc), "filename_dmy"
            except ValueError:
                pass

        # 6. Filename XX.XX (capturas de 2020 sem ano no nome)
        m_dm = _RE_FN_DM.match(stem)
        if m_dm:
            a, b = int(m_dm.group(1)), int(m_dm.group(2))
            day, month = (b, a) if b > 12 else (a, b)
            try:
                return datetime(2020, month, day, entry_hour, entry_min, offset_sec, tzinfo=timezone.utc), "filename_dm_2020"
            except ValueError:
                pass

        # 7. Fallback filesystem mtime
        if mtime_iso:
            try:
                dt = datetime.fromisoformat(str(mtime_iso).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt, "filesystem_mtime"
            except ValueError:
                pass

        return datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=sequence_index), "deterministic_epoch"

    def _record_data(
        self,
        material: _DiaryMaterial,
        *,
        timestamp: datetime,
        ingestion_timestamp: datetime,
        origin_file: str | None,
    ) -> dict[str, Any]:
        return {
            "schema_version": "1.1.0",
            "system_status": "active",
            "type": "DIARY_ENTRY",
            "timestamp": iso_timestamp(timestamp),
            "content": {
                "raw_text": material.raw_text,
                "normalized_text": material.normalized_text,
            },
            "entities": [],
            "events": [],
            "relations": [],
            "provenance": {
                "origin_system": self.SOURCE_NAME,
                "origin_file": origin_file,
                "ingestion_method": "tesseract_ocr_image",
                "ingestion_timestamp": iso_timestamp(ingestion_timestamp),
                "parser_version": self.PARSER_VERSION,
                "ai_processing_context": {
                    "model_or_service_used": self.OCR_MODEL,
                    "operation_type": "ocr_extraction",
                },
            },
            "confidence": 1,
        }
