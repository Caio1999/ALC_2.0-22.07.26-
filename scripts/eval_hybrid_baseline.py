import json
import os
import statistics
from pathlib import Path

WORKSPACE = Path("/home/caio/ALC_Workspace")
FROZEN_DIR = WORKSPACE / "01_congelado"
EVIDENCE_DIR = FROZEN_DIR / "docs" / "evidence" / "quality_01"

def main():
    themes = json.loads((EVIDENCE_DIR / "temas_extraidos_completos.json").read_text(encoding="utf-8"))

    segments = {
        "head_docs_ge_50": [],
        "mid_docs_10_to_49": [],
        "tail_docs_lt_10": [],
        "single_term_queries": [],
        "multi_term_queries": [],
    }

    zero_precision_examples = []

    for th in themes:
        docs = th["docs_estimados"]
        p5 = th["precision_at_5"]
        sim = th["sim_top1"]
        n_terms = len(th["termos"])

        if docs >= 50:
            segments["head_docs_ge_50"].append((p5, sim))
        elif docs >= 10:
            segments["mid_docs_10_to_49"].append((p5, sim))
        else:
            segments["tail_docs_lt_10"].append((p5, sim))

        if n_terms == 1:
            segments["single_term_queries"].append((p5, sim))
        else:
            segments["multi_term_queries"].append((p5, sim))

        if p5 == 0.0 and len(zero_precision_examples) < 15:
            zero_precision_examples.append({
                "tema_id": th["tema_id"],
                "query": th["query"],
                "docs_estimados": docs,
                "sim_top1": sim,
            })

    summary = {
        "baseline_version": "baseline_v1_semantic_only",
        "total_themes": len(themes),
        "overall_precision_at_5": round(statistics.mean(t["precision_at_5"] for t in themes), 2),
        "overall_sim_top1": round(statistics.mean(t["sim_top1"] for t in themes), 4),
        "zero_precision_count": sum(1 for t in themes if t["precision_at_5"] == 0.0),
        "perfect_precision_count": sum(1 for t in themes if t["precision_at_5"] == 100.0),
        "segments": {},
        "sample_failures": zero_precision_examples,
    }

    for name, items in segments.items():
        if items:
            summary["segments"][name] = {
                "count": len(items),
                "mean_precision_at_5": round(statistics.mean(x[0] for x in items), 2),
                "mean_sim_top1": round(statistics.mean(x[1] for x in items), 4),
                "zero_precision_pct": round(100.0 * sum(1 for x in items if x[0] == 0.0) / len(items), 1),
            }

    out_path = EVIDENCE_DIR / "baseline_v1_segmented.json"
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== BASELINE_V1 SEGMENTADA (P03) ===")
    print(f"Total de temas: {summary['total_themes']} | Precision@5 global: {summary['overall_precision_at_5']}%")
    print(f"Temas com Precision@5 = 0%: {summary['zero_precision_count']} | Com 100%: {summary['perfect_precision_count']}\n")
    print("| Segmento | Qtd | Precision@5 Média | Sim Top-1 Média | % Falha Total (0%) |")
    print("|---|---:|---:|---:|---:|")
    for seg, st in summary["segments"].items():
        print(f"| {seg} | {st['count']} | {st['mean_precision_at_5']}% | {st['mean_sim_top1']} | {st['zero_precision_pct']}% |")
    print(f"\n[OK] Baseline congelada em: {out_path}")

if __name__ == "__main__":
    main()
