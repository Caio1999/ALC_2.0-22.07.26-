"""Extrator OCR paralelo, resiliente e determinístico para capturas do iDailyDiary."""
from __future__ import annotations

import os
os.environ["OMP_THREAD_LIMIT"] = "1"

import concurrent.futures
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytesseract
from PIL import Image, UnidentifiedImageError

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
MAX_WIDTH = 1800


def _prepare_image(img: Image.Image) -> Image.Image:
    gray = img.convert("L")
    if gray.width > MAX_WIDTH:
        ratio = MAX_WIDTH / float(gray.width)
        new_h = max(1, int(round(gray.height * ratio)))
        gray = gray.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
    return gray


def _process_one(image_path_str: str) -> dict:
    p = Path(image_path_str)
    raw_bytes = p.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    mtime_iso = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
    try:
        with Image.open(p) as img:
            prepared = _prepare_image(img)
            try:
                ocr_text = pytesseract.image_to_string(
                    prepared, lang="por+eng", config="--psm 6", timeout=25
                )
            except RuntimeError:
                try:
                    ocr_text = pytesseract.image_to_string(
                        prepared, lang="por", config="--psm 6", timeout=20
                    )
                except RuntimeError:
                    ocr_text = f"[OCR_TIMEOUT: {p.name}]"
    except (UnidentifiedImageError, OSError) as exc:
        ocr_text = f"[OCR_UNREADABLE: {p.name} ({type(exc).__name__})]"
    return {
        "filename": p.name,
        "image_sha256": sha256,
        "mtime_iso": mtime_iso,
        "ocr_text": ocr_text,
    }


def _save_manifest(output_json: Path, files: list[Path], results_map: dict[str, dict]) -> None:
    ordered = [results_map[f.name] for f in files if f.name in results_map]
    payload = {
        "source": "idailydiary",
        "ocr_engine": "tesseract-ocr-5.3.4:por+eng",
        "total_images": len(ordered),
        "records": ordered,
    }
    output_json.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_json.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(output_json)


def extract_directory(images_dir: Path, output_json: Path) -> list[dict]:
    files = sorted(
        f for f in images_dir.iterdir()
        if f.is_file() and f.suffix.lower() in IMAGE_EXTS
    )
    existing_by_sha: dict[str, dict] = {}
    if output_json.exists():
        try:
            cached = json.loads(output_json.read_text(encoding="utf-8"))
            for item in cached.get("records", []):
                if item.get("image_sha256") and item.get("ocr_text"):
                    existing_by_sha[item["image_sha256"]] = item
        except Exception:
            existing_by_sha = {}

    to_process: list[str] = []
    results_map: dict[str, dict] = {}
    for f in files:
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        if sha in existing_by_sha:
            cached_item = dict(existing_by_sha[sha])
            cached_item["filename"] = f.name
            results_map[f.name] = cached_item
        else:
            to_process.append(str(f))

    print(
        f"[OCR] Total imagens: {len(files)} | Em cache: {len(results_map)} | A processar: {len(to_process)}",
        flush=True,
    )

    if to_process:
        with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
            for idx, item in enumerate(pool.map(_process_one, to_process, chunksize=1), start=1):
                results_map[item["filename"]] = item
                if idx % 25 == 0 or idx == len(to_process):
                    _save_manifest(output_json, files, results_map)
                    print(f"[OCR] Checkpoint salvo: {idx}/{len(to_process)} imagens...", flush=True)

    _save_manifest(output_json, files, results_map)
    ordered = [results_map[f.name] for f in files if f.name in results_map]
    timeouts = sum(1 for r in ordered if str(r.get("ocr_text", "")).startswith("[OCR_TIMEOUT:"))
    unreadable = sum(1 for r in ordered if str(r.get("ocr_text", "")).startswith("[OCR_UNREADABLE:"))
    print(
        f"[OCR] Manifesto final salvo em {output_json} ({len(ordered)} registros | timeouts: {timeouts} | ilegíveis: {unreadable}).",
        flush=True,
    )
    return ordered


if __name__ == "__main__":
    img_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("raw/idailydiary/images")
    out_file = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("raw/idailydiary/ocr_extracted.json")
    extract_directory(img_dir, out_file)
