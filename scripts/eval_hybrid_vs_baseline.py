import json
import math
import os
import re
import statistics
import sys
import time
from pathlib import Path
import psycopg2

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

WORKSPACE = Path("/home/caio/ALC_Workspace")
FROZEN_DIR = WORKSPACE / "01_congelado"
EVIDENCE_DIR = FROZEN_DIR / "docs" / "evidence" / "quality_01"
sys.path.insert(0, str(FROZEN_DIR))

from src.semantic.embedding import LocalE5Encoder
from src.query.semantic_record_reader import CANONICAL_EMBEDDING_SPEC_ID
from src.query.hybrid_record_reader import HybridRecordReader

def load_env(env_path: Path):
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

load_env(FROZEN_DIR / ".env")

class CanonicalCompatEncoder:
    def __init__(self, real_encoder: LocalE5Encoder):
        self._enc = real_encoder

    def encode_query(self, query: str):
        return self._enc.encode_query(query)

    def build_spec(self):
        class _CompatSpec:
            embedding_spec_id = CANONICAL_EMBEDDING_SPEC_ID
        return _CompatSpec()

def tokenize_set(text: str) -> set[str]:
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\b[0-9a-f]{12,}\b", " ", text.lower())
    text = re.sub(r"\b\d+s\b", " ", text)
    return set(re.findall(r"[a-zA-ZÀ-ÿ0-9_-]{3,}", text))

def percentile(data: list[float], p: float) -> float:
    if not data:
        return 0.0
    s = sorted(data)
    k = (len(s) - 1) * (p / 100.0)
    f, c = math.floor(k), math.ceil(k)
    return s[int(k)] if f == c else s[f] * (c - k) + s[c] * (k - f)

def main():
    print("Carregando encoder local e conectando ao PostgreSQL (read-only)...", flush=True)
    themes = json.loads((EVIDENCE_DIR / "temas_extraidos_completos.json").read_text(encoding="utf-8"))
    baseline = json.loads((EVIDENCE_DIR / "baseline_v1_segmented.json").read_text(encoding="utf-8"))

    model_path = os.environ.get("ALC_SEMANTIC_MODEL_PATH", "").strip()
    encoder = CanonicalCompatEncoder(LocalE5Encoder(model_path))

    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "alc"),
        user=os.environ.get("POSTGRES_USER", "alc"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
    )

    try:
        reader = HybridRecordReader(conn, encoder, rrf_k=60, semantic_weight=1.0, lexical_weight=1.2)
        cur = conn.cursor()
        cur.execute("SELECT id::text, content->>'normalized_text' FROM public.core_records;")
        tokens_by_id = {rid: tokenize_set(txt or "") for rid, txt in cur.fetchall()}
        cur.close()

        all_p5 = []
        latencies = []
        segments = {
            "head_docs_ge_50": [],
            "mid_docs_10_to_49": [],
            "tail_docs_lt_10": [],
            "single_term_queries": [],
            "multi_term_queries": [],
        }

        total = len(themes)
        for idx, th in enumerate(themes, 1):
            t0 = time.perf_counter()
            hits = reader.search(th["query"], limit=5, candidate_pool=30)
            latencies.append((time.perf_counter() - t0) * 1000.0)

            target_terms = set(th["termos"])
            rel = sum(1 for h in hits if tokens_by_id.get(h.core_record_id, set()) & target_terms)
            p5 = (rel / len(hits)) * 100.0 if hits else 0.0
            all_p5.append(p5)

            docs = th["docs_estimados"]
            if docs >= 50:
                segments["head_docs_ge_50"].append(p5)
            elif docs >= 10:
                segments["mid_docs_10_to_49"].append(p5)
            else:
                segments["tail_docs_lt_10"].append(p5)

            if len(th["termos"]) == 1:
                segments["single_term_queries"].append(p5)
            else:
                segments["multi_term_queries"].append(p5)

            if idx == 1 or idx % 5 == 0 or idx == total:
                elapsed = sum(latencies) / 1000.0
                eta_m = ((elapsed / idx) * (total - idx)) / 60.0
                p5_now = statistics.mean(all_p5)
                print(f"[{idx}/{total}] P@5 parcial={p5_now:.1f}% | decorrido={elapsed:.0f}s | restante~{eta_m:.1f}m", flush=True)

        mean_p5 = round(statistics.mean(all_p5), 2)
        zero_cnt = sum(1 for x in all_p5 if x == 0.0)
        perf_cnt = sum(1 for x in all_p5 if x == 100.0)
        p50_ms = round(percentile(latencies, 50), 2)
        p95_ms = round(percentile(latencies, 95), 2)

        seg_summary = {}
        for seg, vals in segments.items():
            b_p5 = baseline["segments"][seg]["mean_precision_at_5"]
            h_p5 = round(statistics.mean(vals), 2)
            seg_summary[seg] = {
                "count": len(vals),
                "baseline_v1_p5": b_p5,
                "hybrid_rrf_p5": h_p5,
                "gain_pp": round(h_p5 - b_p5, 2),
            }

        out_data = {
            "retrieval_mode": "hybrid_rrf_pgvector_fts",
            "params": {"rrf_k": 60, "semantic_weight": 1.0, "lexical_weight": 1.2, "candidate_pool": 30},
            "total_themes": total,
            "baseline_v1_overall_p5": baseline["overall_precision_at_5"],
            "hybrid_rrf_overall_p5": mean_p5,
            "gain_pp": round(mean_p5 - baseline["overall_precision_at_5"], 2),
            "zero_precision_count": zero_cnt,
            "perfect_precision_count": perf_cnt,
            "latency_p50_ms": p50_ms,
            "latency_p95_ms": p95_ms,
            "segments": seg_summary,
        }
        out_path = EVIDENCE_DIR / "hybrid_rrf_vs_baseline_v1.json"
        out_path.write_text(json.dumps(out_data, ensure_ascii=False, indent=2), encoding="utf-8")

        print("\n=== COMPARATIVO BUSCA HÍBRIDA RRF vs BASELINE_V1 (555 TEMAS) ===")
        print(f"Precision@5 Global: {baseline['overall_precision_at_5']}% -> {mean_p5}% (ganho: +{round(mean_p5 - baseline['overall_precision_at_5'], 2)} pp)")
        print(f"Falhas Totais (0%): {baseline['zero_precision_count']} -> {zero_cnt} | Perfeitos (100%): {baseline['perfect_precision_count']} -> {perf_cnt}")
        print(f"Latência End-to-End Híbrida: p50={p50_ms:.2f} ms | p95={p95_ms:.2f} ms\n")
        print("| Segmento | Qtd | Baseline_v1 P@5 | Híbrida RRF P@5 | Ganho |")
        print("|---|---:|---:|---:|---:|")
        for seg, st in seg_summary.items():
            print(f"| {seg} | {st['count']} | {st['baseline_v1_p5']}% | {st['hybrid_rrf_p5']}% | +{st['gain_pp']} pp |")
        print(f"\n[OK] Evidência salva em: {out_path}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
