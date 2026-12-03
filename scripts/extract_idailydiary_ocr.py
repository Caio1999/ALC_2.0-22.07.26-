"""Extrator OCR paralelo e filtrado espacialmente (RapidOCR PP-OCRv4) para o iDailyDiary."""
from __future__ import annotations

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["ORT_INTRA_OP_NUM_THREADS"] = "1"

import concurrent.futures
import hashlib
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, UnidentifiedImageError

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
_OCR_ENGINE: Any = None
_CHROME_RE = re.compile(
    r"^(?:idailydiary|file|edit|view|insert|format|tools|help|search|spell|undo|redo|"
    r"cut|copy|paste|bold|italic|underline|font|size|color|align|bullet|number|"
    r"print|save|lock|today|previous|next|calendar|bookmarks|index|ready|ins|caps|num)$",
    re.IGNORECASE,
)


def _get_ocr_engine() -> Any:
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR_ENGINE = RapidOCR()
    return _OCR_ENGINE


def extract_clean_text_from_image(img: Image.Image) -> str:
    arr = np.asarray(img.convert("RGB"))
    h, w = arr.shape[:2]
    if h == 0 or w == 0:
        return "[OCR_UNREADABLE:0]"
    result, _ = _get_ocr_engine()(arr)
    if not result:
        return "[OCR_UNREADABLE:0]"
    kept: list[tuple[float, float, str]] = []
    for item in result:
        box, txt = item[0], str(item[1]).strip()
        if not txt:
            continue
        xs = [float(p[0]) for p in box]
        ys = [float(p[1]) for p in box]
        xc, yc = (sum(xs) / 4.0) / w, (sum(ys) / 4.0) / h
        if yc < 0.045 or (yc < 0.088 and _CHROME_RE.match(txt)):
            continue
        if yc > 0.945:
            continue
        if w > 900 and (xc < 0.19 or xc > 0.84) and re.fullmatch(r"\d{1,2}|[A-Za-zÀ-ÿ]{3}", txt):
            continue
        kept.append((min(ys), min(xs), txt))
    if not kept:
        return "[OCR_UNREADABLE:0]"
    kept.sort(key=lambda t: (t[0], t[1]))
    tol = max(10.0, h * 0.012)
    lines: list[list[tuple[float, str]]] = []
    cur_y = kept[0][0]
    cur_line: list[tuple[float, str]] = []
    for y, x, txt in kept:
        if abs(y - cur_y) <= tol:
            cur_line.append((x, txt))
        else:
            lines.append(sorted(cur_line, key=lambda p: p[0]))
            cur_y, cur_line = y, [(x, txt)]
    if cur_line:
        lines.append(sorted(cur_line, key=lambda p: p[0]))
    clean = "\n".join(" ".join(t for _, t in ln) for ln in lines).strip()
    if len(re.sub(r"\W+", "", clean)) < 3:
        return f"[OCR_UNREADABLE:{len(clean)}]"
    return clean


def _process_one(path_str: str) -> dict[str, Any]:
    p = Path(path_str)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    mtime_iso = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
    try:
        with Image.open(p) as im:
            txt = extract_clean_text_from_image(im)
    except (UnidentifiedImageError, OSError) as exc:
        txt = f"[OCR_UNREADABLE:{exc}]"
    return {"filename": p.name, "image_sha256": sha, "mtime_iso": mtime_iso, "ocr_text": txt}


def build_html_report(images_dir: Path, manifest_path: Path, out_html: Path) -> None:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    recs = sorted(data.get("records", []), key=lambda r: r.get("filename", ""))
    sha_groups: dict[str, list[str]] = {}
    for r in recs:
        sha_groups.setdefault(r["image_sha256"], []).append(r["filename"])
    cards = []
    for idx, r in enumerate(recs, 1):
        fn = r["filename"]
        sha = r["image_sha256"]
        txt = r.get("ocr_text", "")
        unreadable = txt.startswith("[OCR_UNREADABLE:")
        aliases = sorted(sha_groups.get(sha, [fn]))
        is_dup = len(aliases) > 1 and aliases[0] != fn
        badge = "ILEGÍVEL" if unreadable else ("DUPLICATA" if is_dup else "ÚNICO")
        cards.append(
            f'<div class="card" data-status="{badge}" data-q="{html.escape((fn + " " + txt).lower())}">'
            f'<div class="img-box"><img src="images/{html.escape(fn)}" loading="lazy" alt="{html.escape(fn)}"></div>'
            f'<div class="txt-box"><div class="meta"><b>#{idx} {html.escape(fn)}</b> '
            f'<span class="tag {badge}">{badge}</span> · SHA256: <code>{sha[:12]}</code>'
            f'{(" · Aliases: " + html.escape(", ".join(aliases))) if len(aliases) > 1 else ""}</div>'
            f'<pre>{html.escape(txt)}</pre></div></div>'
        )
    page = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>ALC 2.0 — Auditoria Visual RapidOCR PP-OCRv4 (iDailyDiary)</title>
<style>
body{{font-family:system-ui,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:20px}}
.top{{position:sticky;top:0;background:#1e293b;padding:14px;border-radius:10px;margin-bottom:18px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;z-index:10}}
input,select{{padding:8px 12px;border-radius:6px;border:1px solid #475569;background:#0f172a;color:#f8fafc}}
.card{{display:grid;grid-template-columns:1fr 1fr;gap:16px;background:#1e293b;border:1px solid #334155;border-radius:10px;padding:14px;margin-bottom:14px}}
.img-box img{{max-width:100%;max-height:480px;border-radius:6px;border:1px solid #475569;background:#000}}
.meta{{font-size:13px;color:#94a3b8;margin-bottom:8px}}
pre{{white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:13px;line-height:1.45;background:#0f172a;padding:12px;border-radius:6px;max-height:430px;overflow:auto;margin:0}}
.tag{{padding:2px 7px;border-radius:4px;font-weight:600;font-size:11px}}
.ÚNICO{{background:#065f46;color:#6ee7b7}}.DUPLICATA{{background:#78350f;color:#fcd34d}}.ILEGÍVEL{{background:#7f1d1d;color:#fca5a5}}
</style></head><body>
<div class="top"><strong>ALC 2.0 · Auditoria RapidOCR PP-OCRv4</strong>
<span>Total: {len(recs)} | Únicos: {len(sha_groups)} | Duplicatas: {len(recs)-len(sha_groups)}</span>
<input id="q" placeholder="Filtrar por texto, data ou arquivo..." oninput="f()">
<select id="st" onchange="f()"><option value="">Todos</option><option value="ÚNICO">Únicos (283)</option><option value="DUPLICATA">Duplicatas (55)</option><option value="ILEGÍVEL">Ilegíveis (1)</option></select></div>
{"".join(cards)}
<script>function f(){{const q=document.getElementById('q').value.toLowerCase(),s=document.getElementById('st').value;
document.querySelectorAll('.card').forEach(c=>{{const ok=(!q||c.dataset.q.includes(q))&&(!s||c.dataset.status===s);c.style.display=ok?'grid':'none';}});}}</script>
</body></html>"""
    out_html.write_text(page, encoding="utf-8")
    print(f"[HTML] Painel visual gerado em {out_html} ({len(recs)} cards).")


def main() -> None:
    if len(sys.argv) == 5 and sys.argv[1] == "--html":
        build_html_report(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
        return
    if len(sys.argv) != 3:
        sys.exit("Uso: extract_idailydiary_ocr.py <images_dir> <out_json> | --html <images_dir> <manifest_json> <out_html>")
    img_dir, out_json = Path(sys.argv[1]), Path(sys.argv[2])
    imgs = sorted(p for p in img_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    cache: dict[str, dict[str, Any]] = {}
    if out_json.exists():
        old = json.loads(out_json.read_text(encoding="utf-8"))
        for r in old.get("records", []):
            if not str(r.get("ocr_text", "")).startswith("[OCR_UNREADABLE:"):
                cache[r["image_sha256"]] = r
    records: list[dict[str, Any]] = []
    todo: list[Path] = []
    for p in imgs:
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if sha in cache:
            rec = dict(cache[sha])
            rec["filename"] = p.name
            records.append(rec)
        else:
            todo.append(p)
    if todo:
        with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 2))) as ex:
            for item in ex.map(_process_one, [str(p) for p in todo]):
                records.append(item)
    records.sort(key=lambda r: r["filename"])
    out_json.write_text(json.dumps({"engine": "rapidocr-onnxruntime:pp-ocrv4", "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OCR] Manifesto salvo em {out_json} ({len(records)} registros).")


if __name__ == "__main__":
    main()
