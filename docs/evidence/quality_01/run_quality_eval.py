import os
import sys
import time
import statistics
from pathlib import Path
import psycopg2

WORKSPACE = Path("/home/caio/ALC_Workspace")
FROZEN_DIR = WORKSPACE / "01_congelado"
sys.path.insert(0, str(FROZEN_DIR))

from src.semantic.embedding import LocalE5Encoder
from src.query.semantic_record_reader import SemanticRecordReader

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
load_env(WORKSPACE / ".env")

QUERIES = [
    ("Q01_CRISES_EMOCIONAIS", "crise borderline ódio ciúmes desregulação emocional intensa"),
    ("Q02_ANDROID_ADB", "modificações no Android comandos ADB e configurações no celular"),
    ("Q03_ELETRONICA_ESP32", "projetos de eletrônica com ESP32 Arduino e componentes"),
    ("Q04_CAD_3D", "modelagem 3D no Fusion 360 e Onshape"),
    ("Q05_GITHUB_IA_COTAS", "repositórios no GitHub de IA openclaw proxies e contornar limites de cota"),
    ("Q06_HUMOR_DAYLIO", "registro de humor dia bom dia ruim ou mais ou menos"),
    ("Q07_ENERGIA_CASA", "o que consome mais energia elétrica em casa e como economizar luz"),
    ("Q08_RENDA_PASSIVA_CPU", "renda passiva compartilhando rede e CPU no Ryzen 5 5600G"),
    ("Q09_CONTROLE_RUIDO_1", "receita tradicional de culinária japonesa sushi e sashimi"),
    ("Q10_CONTROLE_RUIDO_2", "campeonato mundial de surfe ondas gigantes no Havaí"),
]

def main():
    model_path = os.environ.get("ALC_SEMANTIC_MODEL_PATH", "").strip()
    if not model_path:
        fallback = WORKSPACE / "02_pause_recovery" / "model"
        if fallback.exists():
            model_path = str(fallback)

    print(f"Carregando encoder local de: {model_path or 'cache padrão'}...")
    encoder = LocalE5Encoder(model_path=Path(model_path) if model_path else None)

    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "alc"),
        user=os.environ.get("POSTGRES_USER", "alc"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
    )

    try:
        reader = SemanticRecordReader(conn, encoder)
        latencies_ms = []
        real_top1_sim = []
        real_top5_sim = []
        noise_top1_sim = []

        out_lines = [
            "# Relatório Exploratório — G-MVP-SEMANTIC-QUALITY-01",
            "",
            "- **Modo:** 100% Local / Read-Only (`SemanticRecordReader`)",
            "- **Escopo:** Golden Queries do Idealizador (excluindo dev do ALC)",
            "",
        ]

        for qid, qtext in QUERIES:
            t0 = time.perf_counter()
            hits = reader.search(qtext, limit=5)
            dt_ms = (time.perf_counter() - t0) * 1000.0
            latencies_ms.append(dt_ms)

            is_noise = "CONTROLE_RUIDO" in qid
            if hits:
                if is_noise:
                    noise_top1_sim.append(hits[0].cosine_similarity)
                else:
                    real_top1_sim.append(hits[0].cosine_similarity)
                    real_top5_sim.extend([h.cosine_similarity for h in hits])

            out_lines.append(f"## {qid}: \"{qtext}\"")
            out_lines.append(f"- Latência (encode + pgvector): `{dt_ms:.2f} ms` | Retornados: `{len(hits)}`")
            for idx, h in enumerate(hits, 1):
                rec = h.core_record
                src = getattr(rec, "source", "desconhecida")
                ts = getattr(rec, "timestamp", "sem-data")
                txt = ""
                if hasattr(rec, "content") and isinstance(rec.content, dict):
                    txt = rec.content.get("normalized_text", "")
                elif hasattr(rec, "content") and hasattr(rec.content, "normalized_text"):
                    txt = rec.content.normalized_text
                snippet = " ".join(str(txt).split())[:220]
                out_lines.append(
                    f"  {idx}. **[sim={h.cosine_similarity:.4f} | dist={h.cosine_distance:.4f}]** "
                    f"`{src}` | `{ts}` | `id={h.core_record_id[:8]}...` (chunk {h.chunk_index}) -> \"{snippet}...\""
                )
            out_lines.append("")

        out_lines.append("## Resumo Quantitativo Preliminar")
        out_lines.append(f"- **Latência média (encode + busca):** `{statistics.mean(latencies_ms):.2f} ms` (máx: `{max(latencies_ms):.2f} ms`)")
        if real_top1_sim:
            out_lines.append(f"- **Similaridade Top-1 (consultas reais Q01–Q08):** mín=`{min(real_top1_sim):.4f}` | média=`{statistics.mean(real_top1_sim):.4f}` | máx=`{max(real_top1_sim):.4f}`")
            out_lines.append(f"- **Similaridade Top-5 (consultas reais Q01–Q08):** mín=`{min(real_top5_sim):.4f}` | média=`{statistics.mean(real_top5_sim):.4f}` | máx=`{max(real_top5_sim):.4f}`")
        if noise_top1_sim:
            out_lines.append(f"- **Similaridade Top-1 (controle de ruído Q09–Q10):** mín=`{min(noise_top1_sim):.4f}` | máx=`{max(noise_top1_sim):.4f}`")

        report_path = WORKSPACE / "03_quality_01" / "relatorio_exploratorio_quality01.md"
        report_path.write_text("\n".join(out_lines), encoding="utf-8")
        print(f"\nConcluído! Relatório privado salvo em: {report_path}\n")
        print("\n".join(out_lines[-7:]))
    finally:
        conn.close()

if __name__ == "__main__":
    main()
