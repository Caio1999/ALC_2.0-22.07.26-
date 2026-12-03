"""Extrator OCR RapidOCR PP-OCRv4 com upscale 2.5x, filtro espacial e segmentacao lexical PT/EN."""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "ORT_INTRA_OP_NUM_THREADS"):
    os.environ[_k] = "1"

import concurrent.futures
import hashlib
import html
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, UnidentifiedImageError

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
PIPELINE_VER = "pp-ocrv4-up2.5-viterbi-v2"
_OCR_ENGINE: Any = None
_VOCAB: set[str] | None = None
_VOCAB_1 = set("aeouéà")
_COMMON_2 = set(
    "de do da em no na um os as ao ou se me te eu tu ja já so só la lá ca cá "
    "vi li ri ir ar pe pé po pó fe fé no nó va vá em"
    .split()
)
_CHROME_RE = re.compile(
    r"^(?:idailydiary|file|edit|view|insert|format|tools|help|search|spell|undo|redo|"
    r"cut|copy|paste|bold|italic|underline|font|size|color|align|bullet|number|"
    r"print|save|lock|today|previous|next|calendar|bookmarks|index|ready|ins|caps|num)$",
    re.IGNORECASE,
)
_PAGE_RE = re.compile(r"^[\W_A-Za-z]{0,4}Page\s*\d+\b.*$", re.IGNORECASE)
_DATE_HDR_RE = re.compile(
    r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|"
    r"segunda-feira|ter[çc]a-feira|quarta-feira|quinta-feira|sexta-feira|s[áa]bado|sabado|domingo)[,\s]+",
    re.IGNORECASE,
)
_CAL_LINE_RE = re.compile(
    r"(?:\b(?:sab|sáb|sib|dom|seg|ter|qua|qui|sex|mon|tue|wed|thu|fri|sat|sun)\b.*){3,}",
    re.IGNORECASE,
)
_MONTH_ONLY_RE = re.compile(
    r"^(?:janeiro|fevereiro|mar[çc]o|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro|"
    r"january|february|march|april|may|june|july|august|september|october|november|december)(?:\s+\d{1,2})*$",
    re.IGNORECASE,
)
_TOK_PUNCT_RE = re.compile(r"^([^\wÀ-ÿ]*)([A-Za-zÀ-ÿ]+)([^\wÀ-ÿ]*)$")


def _strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def _get_vocab() -> set[str]:
    global _VOCAB
    if _VOCAB is None:
        v = set(
            "a e o u é à ao aos as os da de do das dos em no na nos nas um uma uns umas "
            "me te se lhe nos vos ou ja já so só pra pro pros pras que com por para sem mas "
            "nem pois bem mal sim nao não mg ml kg km h min seg sertralina rivotril melatonina "
            "estavel estável otimo ótimo hoje ontem amanha amanhã agora depois antes tudo nada "
            "algo alguem alguém ninguem ninguém muito muita muitos muitas pouco pouca poucos poucas "
            "todo toda todos todas esse essa esses essas este esta estes estas isso isto aquilo "
            "aqui ali lá cá onde quando como porque porquê quem qual quais page the sims "
            "cedo tarde noite dia dias semana semanas mes meses ano anos horas horario horarios "
            "depressao ansiedade remedio remedios manipulacao farmacia despertador cachorros "
            "divertido suficiente video placa computador instalar jogar jogos pessoas conversar "
            "informacoes sumindo prints salvando escrevendo perdido perdendo atras"
            .split()
        )
        dict_dir = Path("/usr/share/dict")
        if dict_dir.exists():
            for p in dict_dir.iterdir():
                if p.is_file() and p.name != "README.select-wordlist":
                    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                        w = line.strip().lower()
                        if len(w) >= 2 and w.isalpha():
                            v.add(w)
                            v.add(_strip_accents(w))
        _VOCAB = v
    return _VOCAB


def _split_core_word(core: str) -> str:
    vocab = _get_vocab()
    low = core.lower()
    if len(core) <= 4 or low in vocab or _strip_accents(low) in vocab:
        return core
    n = len(core)
    dp: list[tuple[float, int]] = [(-1e9, 0)] * (n + 1)
    dp[0] = (0.0, 0)
    for i in range(1, n + 1):
        for j in range(max(0, i - 24), i):
            sub = low[j:i]
            L = len(sub)
            if sub in vocab:
                if L >= 3:
                    sc = (L ** 1.55) - 0.7
                elif L == 2:
                    sc = 1.25 if sub in _COMMON_2 else 0.65
                else:
                    sc = 0.25 if sub in _VOCAB_1 else -5.5
            else:
                sc = -5.5 if L == 1 else -4.2 * L
            if dp[j][0] + sc > dp[i][0]:
                dp[i] = (dp[j][0] + sc, j)
    parts: list[str] = []
    idx = n
    while idx > 0:
        prev = dp[idx][1]
        parts.append(core[prev:idx])
        idx = prev
    return " ".join(reversed(parts))


def _split_glued(tok: str) -> str:
    m = _TOK_PUNCT_RE.match(tok)
    if not m:
        return tok
    pre, core, suf = m.group(1), m.group(2), m.group(3)
    return f"{pre}{_split_core_word(core)}{suf}"


def _rejoin_broken_ocr_words(line: str) -> str:
    vocab = _get_vocab()
    toks = line.split()
    out: list[str] = []
    i = 0
    while i < len(toks):
        if i + 1 < len(toks):
            m1 = _TOK_PUNCT_RE.match(toks[i])
            m2 = _TOK_PUNCT_RE.match(toks[i + 1])
            if m1 and m2 and not m1.group(3) and not m2.group(1):
                c1, c2 = m1.group(2), m2.group(2)
                joined = (c1 + c2).lower()
                if (
                    len(c1) <= 2
                    and c1.lower() not in _COMMON_2
                    and len(joined) >= 4
                    and joined in vocab
                ):
                    out.append(f"{m1.group(1)}{c1}{c2}{m2.group(3)}")
                    i += 2
                    continue
                if (
                    len(c2) == 1
                    and c2.lower() not in _VOCAB_1
                    and len(joined) >= 5
                    and joined in vocab
                ):
                    out.append(f"{m1.group(1)}{c1}{c2}{m2.group(3)}")
                    i += 2
                    continue
        out.append(toks[i])
        i += 1
    return " ".join(out)


def polish_ocr_text(raw: str) -> str:
    raw_lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    start_idx = next((i for i, ln in enumerate(raw_lines) if _DATE_HDR_RE.search(ln)), 0)
    kept_lines = raw_lines[start_idx:] if start_idx > 0 else raw_lines

    out: list[str] = []
    for ln in kept_lines:
        m_hdr = _DATE_HDR_RE.search(ln)
        if m_hdr and m_hdr.start() > 0 and m_hdr.start() <= 8:
            ln = ln[m_hdr.start():]
        if not ln or _PAGE_RE.match(ln) or _CAL_LINE_RE.search(ln) or _MONTH_ONLY_RE.match(ln):
            continue
        ln = re.sub(r"\b([01]?\d|2[0-3]):([0-5]\d)(\d{1,2})\b", r"\1:\2 \3", ln)
        ln = re.sub(r"\bsinto\s*6\s*timo\b", "sinto ótimo", ln, flags=re.IGNORECASE)
        ln = re.sub(r"\b6\s*timo\b", "ótimo", ln, flags=re.IGNORECASE)
        ln = re.sub(r"([,;!?])([A-Za-zÀ-ÿ0-9])", r"\1 \2", ln)
        ln = re.sub(r"([.:])([A-Za-zÀ-ÿ])", r"\1 \2", ln)
        ln = re.sub(r"([a-záéíóúâêôãõç])([A-ZÁÉÍÓÚÂÊÔÃÕÇ])", r"\1 \2", ln)
        ln = re.sub(r"([A-Za-zÀ-ÿ]{2,})(\d+)", r"\1 \2", ln)
        ln = re.sub(r"(\d+)([A-Za-zÀ-ÿ]{2,})", r"\1 \2", ln)
        ln = re.sub(r"(\d+)\s+(mg|ml|kg|km|h|min)\b", r"\1\2", ln, flags=re.IGNORECASE)
        ln = re.sub(r"\b(\d+(?:mg|ml|kg|km|h|min))([a-záéíóúâêôãõç]{2,})\b", r"\1 \2", ln, flags=re.IGNORECASE)
        ln = _rejoin_broken_ocr_words(ln)
        ln = " ".join(_split_glued(t) for t in ln.split())
        ln = _rejoin_broken_ocr_words(ln)
        out.append(ln)
    return "\n".join(out).strip()


def _get_ocr_engine() -> Any:
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR_ENGINE = RapidOCR(unclip_ratio=1.2)
    return _OCR_ENGINE


def extract_clean_text_from_image(img: Image.Image) -> str:
    rgb = img.convert("RGB")
    if rgb.width == 0 or rgb.height == 0:
        return "[OCR_UNREADABLE:0]"
    up = rgb.resize((int(rgb.width * 2.5), int(rgb.height * 2.5)), Image.Resampling.LANCZOS)
    res, _ = _get_ocr_engine()(np.asarray(up))
    if not res:
        return "[OCR_UNREADABLE:0]"
    uw, uh = up.width, up.height
    kept: list[tuple[float, float, str]] = []
    for item in res:
        box, txt = item[0], str(item[1]).strip()
        if not txt:
            continue
        xs = [float(p[0]) / uw for p in box]
        ys = [float(p[1]) / uh for p in box]
        xc, yc = sum(xs) / 4.0, sum(ys) / 4.0
        if yc < 0.045 or (yc < 0.095 and _CHROME_RE.match(txt)) or yc > 0.90:
            continue
        if uw > 2000 and (xc < 0.19 or xc > 0.84) and re.fullmatch(r"\d{1,2}|[A-Za-zÀ-ÿ]{3}", txt):
            continue
        kept.append((min(ys) * uh, min(xs) * uw, txt))
    if not kept:
        return "[OCR_UNREADABLE:0]"
    kept.sort(key=lambda t: (t[0], t[1]))
    tol = max(14.0, uh * 0.012)
    lines: list[str] = []
    cur_y = kept[0][0]
    cur: list[tuple[float, str]] = []
    for y, x, t in kept:
        if abs(y - cur_y) <= tol:
            cur.append((x, t))
        else:
            lines.append(" ".join(w for _, w in sorted(cur)))
            cur_y, cur = y, [(x, t)]
    if cur:
        lines.append(" ".join(w for _, w in sorted(cur)))
    clean = polish_ocr_text("\n".join(lines))
    return f"[OCR_UNREADABLE:{len(clean)}]" if len(re.sub(r"\W+", "", clean)) < 3 else clean


def _process_one(path_str: str) -> dict[str, Any]:
    p = Path(path_str)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    mtime_iso = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
    try:
        with Image.open(p) as im:
            txt = extract_clean_text_from_image(im)
    except (UnidentifiedImageError, OSError) as exc:
        txt = f"[OCR_UNREADABLE:{exc}]"
    return {
        "filename": p.name,
        "image_sha256": sha,
        "mtime_iso": mtime_iso,
        "pipeline_version": PIPELINE_VER,
        "ocr_text": txt,
    }


def _save_manifest(out_json: Path, records: list[dict[str, Any]]) -> None:
    ordered = sorted(records, key=lambda r: r["filename"])
    tmp = out_json.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(
            {"engine": "rapidocr-onnxruntime:pp-ocrv4", "pipeline_version": PIPELINE_VER, "records": ordered},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    tmp.replace(out_json)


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
<title>ALC 2.0 — Auditoria Visual RapidOCR PP-OCRv4 + Viterbi (iDailyDiary)</title>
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
<div class="top"><strong>ALC 2.0 · Auditoria RapidOCR 2.5x + Viterbi ({PIPELINE_VER})</strong>
<span>Total: {len(recs)} | SHA-256 Únicos: {len(sha_groups)} | Duplicatas: {len(recs)-len(sha_groups)}</span>
<input id="q" placeholder="Filtrar por texto, data ou arquivo..." oninput="f()">
<select id="st" onchange="f()"><option value="">Todos</option><option value="ÚNICO">Únicos</option><option value="DUPLICATA">Duplicatas</option><option value="ILEGÍVEL">Ilegíveis</option></select></div>
{"".join(cards)}
<script>function f(){{const q=document.getElementById('q').value.toLowerCase(),s=document.getElementById('st').value;
document.querySelectorAll('.card').forEach(c=>{{const ok=(!q||c.dataset.q.includes(q))&&(!s||c.dataset.status===s);c.style.display=ok?'grid':'none';}});}}</script>
</body></html>"""
    out_html.write_text(page, encoding="utf-8")
    print(f"[HTML] Painel visual gerado em {out_html} ({len(recs)} cards).", flush=True)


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
            if r.get("pipeline_version") == PIPELINE_VER and not str(r.get("ocr_text", "")).startswith("[OCR_UNREADABLE:"):
                polished = polish_ocr_text(str(r["ocr_text"]))
                rec = dict(r)
                rec["ocr_text"] = polished if len(re.sub(r"\W+", "", polished)) >= 3 else r["ocr_text"]
                cache[r["image_sha256"]] = rec

    sha_to_paths: dict[str, list[Path]] = {}
    for p in imgs:
        sha_to_paths.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), []).append(p)

    todo_paths = [paths[0] for sha, paths in sorted(sha_to_paths.items(), key=lambda kv: kv[1][0].name) if sha not in cache]
    print(f"[OCR] Pipeline={PIPELINE_VER} | Arquivos={len(imgs)} | SHA únicos={len(sha_to_paths)} | Em cache={len(cache)} | A processar={len(todo_paths)}", flush=True)

    def _expand_records() -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for sha, paths in sha_to_paths.items():
            if sha in cache:
                base = cache[sha]
                for p in paths:
                    rec = dict(base)
                    rec["filename"] = p.name
                    rec["mtime_iso"] = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat()
                    out.append(rec)
        return out

    if todo_paths:
        workers = max(1, min(4, os.cpu_count() or 2))
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            for idx, item in enumerate(ex.map(_process_one, [str(p) for p in todo_paths], chunksize=1), 1):
                cache[item["image_sha256"]] = item
                if idx % 25 == 0 or idx == len(todo_paths):
                    _save_manifest(out_json, _expand_records())
                    print(f"[OCR] Checkpoint salvo: {idx}/{len(todo_paths)} imagens únicas...", flush=True)

    final_records = _expand_records()
    _save_manifest(out_json, final_records)
    print(f"[OCR] Manifesto salvo em {out_json} ({len(final_records)} registros).", flush=True)


if __name__ == "__main__":
    main()
