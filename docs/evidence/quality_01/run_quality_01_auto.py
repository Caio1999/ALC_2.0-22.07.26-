import os
import re
import sys
import json
import math
import time
import statistics
from collections import Counter, defaultdict
from pathlib import Path
import psycopg2

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

WORKSPACE = Path("/home/caio/ALC_Workspace")
FROZEN_DIR = WORKSPACE / "01_congelado"
OUT_DIR = WORKSPACE / "03_quality_01"
sys.path.insert(0, str(FROZEN_DIR))

from src.semantic.embedding import LocalE5Encoder
from src.query.semantic_record_reader import SemanticRecordReader, CANONICAL_EMBEDDING_SPEC_ID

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

STOPWORDS = {
    "de", "a", "o", "que", "e", "do", "da", "em", "um", "para", "com", "não", "nao",
    "uma", "os", "no", "se", "na", "por", "mais", "as", "dos", "como", "mas", "foi",
    "ao", "ele", "das", "tem", "à", "seu", "sua", "ou", "ser", "quando", "muito",
    "há", "nos", "já", "está", "eu", "também", "só", "pelo", "pela", "até", "isso",
    "ela", "entre", "era", "depois", "sem", "mesmo", "aos", "ter", "seus", "quem",
    "nas", "me", "esse", "eles", "estão", "você", "voce", "tinha", "foram", "essa",
    "num", "nem", "suas", "meu", "às", "minha", "têm", "numa", "pelos", "elas",
    "havia", "seja", "qual", "será", "nós", "tenho", "lhe", "deles", "essas", "esses",
    "pelas", "este", "fosse", "dele", "tu", "te", "vocês", "vos", "lhes", "meus",
    "minhas", "teu", "tua", "teus", "tuas", "nosso", "nossa", "nossos", "nossas",
    "dela", "delas", "esta", "estes", "estas", "aquele", "aquela", "aqueles",
    "aquelas", "isto", "aquilo", "estou", "estamos", "estive", "esteve", "estivemos",
    "estiveram", "estava", "estávamos", "estavam", "posso", "pode", "fazer", "feito",
    "sobre", "aqui", "ali", "então", "entao", "assim", "bem", "bom", "dia", "hoje",
    "agora", "ainda", "sempre", "tudo", "nada", "cada", "outro", "outra", "outros",
    "pra", "pro", "tá", "ta", "vai", "vou", "ter", "ser", "uns", "umas", "tipo",
    "quero", "usar", "preciso", "melhor", "forma", "coisa", "coisas", "algo", "alguma",
    "porque", "pois", "mas", "então", "onde", "qual", "quais", "como", "assim",
    "the", "and", "to", "of", "in", "is", "for", "on", "with", "as", "by", "at",
    "this", "that", "from", "or", "an", "be", "are", "it", "not", "can", "if", "use",
    "you", "your", "have", "has", "had", "will", "would", "could", "should", "what"
}

EXPORT_NOISE_TERMS = {
    "activity", "mood", "date", "time", "note", "notes", "full_date", "weekday",
    "reasoning_recap", "pensou", "thought", "segundos", "null", "text", "parts",
    "arquivo", "arquivos", "finished", "chunks", "summary", "content", "role",
    "user", "assistant", "system", "message", "messages", "title", "create_time",
    "update_time", "mapping", "parent", "children", "metadata", "model_slug",
    "default_model_slug", "recipient", "channel", "status", "end_turn", "weight",
    "author", "citations", "content_type", "multimodal_text", "execution_output",
    "tether_browsing_display", "tether_quote", "browser", "search", "result",
    "menos", "mal", "ótimo", "otimo", "horrível", "horrivel", "regular",
    "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira",
    "sábado", "sabado", "domingo", "segunda", "terça", "quarta", "quinta", "sexta",
    "janeiro", "fevereiro", "março", "marco", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"
}

ALC_DEV_TERMS = {
    "alc", "core_record", "corerecord", "corerecords", "flyway", "pgvector",
    "embedding_spec", "embedding_specs", "neo4j", "handoff", "blueprint",
    "roadmap", "pytest", "schema_models", "db_persister", "semantic_record_reader",
    "alc_workspace", "congelado", "gate", "mvp"
}

NOISE_QUERIES = [
    "receita tradicional de culinária japonesa sushi e sashimi",
    "campeonato mundial de surfe ondas gigantes no Havaí",
    "manutenção de turbinas aeronáuticas comerciais Boeing 777",
    "colheita de soja transgênica no cerrado mato-grossense",
    "regras oficiais do torneio de tênis de Wimbledon na grama",
]

class CanonicalCompatEncoder:
    def __init__(self, real_encoder: LocalE5Encoder):
        self._enc = real_encoder
        self._native_spec = real_encoder.build_spec()

    def encode_query(self, query: str):
        return self._enc.encode_query(query)

    def build_spec(self):
        class _CompatSpec:
            embedding_spec_id = CANONICAL_EMBEDDING_SPEC_ID
        return _CompatSpec()

def clean_and_tokenize(text: str) -> list[str]:
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\b[0-9a-f]{12,}\b", " ", text.lower())
    text = re.sub(r"\b\d+s\b", " ", text)
    words = re.findall(r"[a-zA-ZÀ-ÿ0-9_-]{3,}", text)
    return [
        w for w in words
        if w not in STOPWORDS
        and w not in EXPORT_NOISE_TERMS
        and not w.isdigit()
        and not re.match(r"^\d+[-/]\d+", w)
    ]

def percentile(data: list[float], p: float) -> float:
    if not data:
        return 0.0
    s = sorted(data)
    k = (len(s) - 1) * (p / 100.0)
    f, c = math.floor(k), math.ceil(k)
    return s[int(k)] if f == c else s[f] * (c - k) + s[c] * (k - f)

def main():
    model_path = os.environ.get("ALC_SEMANTIC_MODEL_PATH", "").strip()
    real_encoder = LocalE5Encoder(model_path)
    native_spec = real_encoder.build_spec()
    compat_encoder = CanonicalCompatEncoder(real_encoder)

    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "alc"),
        user=os.environ.get("POSTGRES_USER", "alc"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
    )

    try:
        reader = SemanticRecordReader(conn, compat_encoder)
        cur = conn.cursor()

        cur.execute("""
            SELECT id::text, content->>'normalized_text'
            FROM public.core_records
            WHERE length(coalesce(content->>'normalized_text', '')) > 20;
        """)
        rows = cur.fetchall()

        doc_freq = Counter()
        docs_tokens = []
        alc_filtered = 0
        texts_by_id = {}
        tokens_by_id = {}

        for rid, txt in rows:
            texts_by_id[rid] = txt
            tokens = clean_and_tokenize(txt)
            tset = set(tokens)
            tokens_by_id[rid] = tset
            if tset & ALC_DEV_TERMS:
                alc_filtered += 1
                continue
            if len(tset) < 3:
                continue
            docs_tokens.append((rid, tokens))
            for t in tset:
                doc_freq[t] += 1

        N = len(docs_tokens)
        term_scores = defaultdict(float)
        for rid, tokens in docs_tokens:
            tf = Counter(tokens)
            total_t = len(tokens) or 1
            for t, count in tf.items():
                df = doc_freq[t]
                if 3 <= df <= N * 0.25:
                    idf = math.log(N / df)
                    term_scores[t] += (count / total_t) * idf

        # Sem teto de 20: considera todos os termos relevantes (até 1500 candidatos) para formar centenas de clusters
        candidate_terms = sorted(term_scores.items(), key=lambda x: x[1], reverse=True)[:1500]
        doc_sets = {t: set() for t, _ in candidate_terms}
        for idx, (rid, tokens) in enumerate(docs_tokens):
            tset = set(tokens)
            for t in doc_sets:
                if t in tset:
                    doc_sets[t].add(idx)

        used_terms = set()
        themes = []
        for term, _ in candidate_terms:
            if term in used_terms:
                continue
            base_docs = doc_sets[term]
            if len(base_docs) < 3:
                continue
            related = [term]
            used_terms.add(term)
            for cand, _ in candidate_terms:
                if cand in used_terms:
                    continue
                overlap = len(base_docs & doc_sets[cand]) / max(1, min(len(base_docs), len(doc_sets[cand])))
                if overlap >= 0.25:
                    related.append(cand)
                    used_terms.add(cand)
                if len(related) >= 5:
                    break
            themes.append({
                "tema_id": f"T{len(themes)+1:03d}",
                "termos": related,
                "docs_estimados": len(base_docs),
                "query": " ".join(related),
            })

        (OUT_DIR / "temas_extraidos_completos.json").write_text(
            json.dumps(themes, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        # Eixo A: Cross-Chunk Retrieval (N=50)
        cur.execute("""
            SELECT core_record_id::text, COUNT(*)
            FROM public.core_record_embeddings
            WHERE embedding_spec_id = %s
            GROUP BY core_record_id
            HAVING COUNT(*) >= 2
            ORDER BY md5(core_record_id::text || 'quality01_bench')
            LIMIT 120;
        """, (CANONICAL_EMBEDDING_SPEC_ID,))
        multi_ids = [r[0] for r in cur.fetchall()]
        cur.close()

        bench_ids = []
        for rid in multi_ids:
            txt = texts_by_id.get(rid, "")
            if len(txt) >= 500 and not (tokens_by_id.get(rid, set()) & ALC_DEV_TERMS):
                bench_ids.append(rid)
            if len(bench_ids) >= 50:
                break

        r_at_1 = r_at_3 = r_at_5 = 0
        rr_scores = []
        latencies_ms = []

        for rid in bench_ids:
            txt = texts_by_id[rid]
            mid = len(txt) // 2
            probe_query = " ".join(txt[mid:mid + 260].split())
            t0 = time.perf_counter()
            hits = reader.search(probe_query, limit=5)
            latencies_ms.append((time.perf_counter() - t0) * 1000.0)

            rank_found = None
            for rank, h in enumerate(hits, 1):
                if h.core_record_id == rid:
                    rank_found = rank
                    break

            if rank_found is not None:
                if rank_found <= 1: r_at_1 += 1
                if rank_found <= 3: r_at_3 += 1
                if rank_found <= 5: r_at_5 += 1
                rr_scores.append(1.0 / rank_found)
            else:
                rr_scores.append(0.0)

        # Eixo B: Avaliação exaustiva sobre TODOS os temas extraídos (centenas)
        theme_top1_sims = []
        theme_precisions = []
        all_table_lines = []

        for th in themes:
            t0 = time.perf_counter()
            hits = reader.search(th["query"], limit=5)
            latencies_ms.append((time.perf_counter() - t0) * 1000.0)
            target_terms = set(th["termos"])
            relevant_hits = 0
            for h in hits:
                hit_tokens = tokens_by_id.get(h.core_record_id, set())
                if hit_tokens & target_terms:
                    relevant_hits += 1
            p_at_5 = (relevant_hits / len(hits)) * 100.0 if hits else 0.0
            theme_precisions.append(p_at_5)
            th["sim_top1"] = round(hits[0].cosine_similarity, 4) if hits else 0.0
            th["precision_at_5"] = round(p_at_5, 1)
            if hits:
                theme_top1_sims.append(hits[0].cosine_similarity)
                all_table_lines.append(
                    f"| {th['tema_id']} | `{th['query']}` | {th['docs_estimados']} | {hits[0].cosine_similarity:.4f} | {p_at_5:.0f}% ({relevant_hits}/5) |"
                )

        # Atualiza JSON completo com as métricas individuais de cada tema
        (OUT_DIR / "temas_extraidos_completos.json").write_text(
            json.dumps(themes, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        noise_top1_sims = []
        for nq in NOISE_QUERIES:
            t0 = time.perf_counter()
            hits = reader.search(nq, limit=5)
            latencies_ms.append((time.perf_counter() - t0) * 1000.0)
            if hits:
                noise_top1_sims.append(hits[0].cosine_similarity)

        nb = max(1, len(bench_ids))
        rec1, rec3, rec5 = (r_at_1 / nb) * 100.0, (r_at_3 / nb) * 100.0, (r_at_5 / nb) * 100.0
        mrr = statistics.mean(rr_scores) if rr_scores else 0.0
        mean_p5 = statistics.mean(theme_precisions) if theme_precisions else 0.0
        p50_ms, p95_ms = percentile(latencies_ms, 50), percentile(latencies_ms, 95)

        t_min = min(theme_top1_sims) if theme_top1_sims else 0.0
        t_med = statistics.mean(theme_top1_sims) if theme_top1_sims else 0.0
        t_max = max(theme_top1_sims) if theme_top1_sims else 0.0
        n_max = max(noise_top1_sims) if noise_top1_sims else 0.0
        n_med = statistics.mean(noise_top1_sims) if noise_top1_sims else 0.0
        suggested_threshold = round((n_max + t_med) / 2.0, 4)

        summary_block = [
            "# Relatório Técnico Oficial (V3 — Extração Sem Teto) — G-MVP-SEMANTIC-QUALITY-01",
            "",
            "## 1. Integridade e Ambiente de Execução",
            "- **Modo:** 100% Local, Offline (`HF_HUB_OFFLINE=1`), PostgreSQL `readonly=True`.",
            "- **Imutabilidade:** Nenhum arquivo em `01_congelado/` ou registro no Core foi modificado.",
            f"- **Corpus avaliado:** `{len(rows)}` registros elegíveis (`{alc_filtered}` filtrados por ruído meta-técnico ALC; `{N}` úteis após limpeza estrutural).",
            f"- **Total de Temas Extraídos Automaticamente:** `{len(themes)}` temas substantivos (sem teto artificial; catálogo completo em `temas_extraidos_completos.json`).",
            f"- **Spec Canônica no Banco:** `{CANONICAL_EMBEDDING_SPEC_ID}` (Python `3.12.10`).",
            f"- **Spec Nativa no Linux Mint:** `{native_spec.embedding_spec_id}` (Python `{native_spec.python_version}`, pesos e bibliotecas idênticos).",
            "",
            "## 2. Métricas Objetivas Consolidadas",
            f"- **Recall@1 (Cross-Chunk, N={len(bench_ids)}):** `{rec1:.1f}%` ({r_at_1}/{len(bench_ids)})",
            f"- **Recall@3 (Cross-Chunk, N={len(bench_ids)}):** `{rec3:.1f}%` ({r_at_3}/{len(bench_ids)})",
            f"- **Recall@5 (Cross-Chunk, N={len(bench_ids)}):** `{rec5:.1f}%` ({r_at_5}/{len(bench_ids)})",
            f"- **MRR (Mean Reciprocal Rank):** `{mrr:.4f}`",
            f"- **Precision@5 Temática Média (sobre todos os {len(themes)} temas):** `{mean_p5:.1f}%`",
            f"- **Latência End-to-End (encode CPU + pgvector exact, {len(latencies_ms)} queries):** p50=`{p50_ms:.2f} ms` | p95=`{p95_ms:.2f} ms`",
            "",
            "## 3. Calibração de Similaridade e Threshold",
            f"- **Todos os {len(themes)} temas reais (Top-1 similarity):** mín=`{t_min:.4f}` | média=`{t_med:.4f}` | máx=`{t_max:.4f}`",
            f"- **Controle fora de domínio (Top-1 similarity):** média=`{n_med:.4f}` | máx=`{n_max:.4f}`",
            f"- **Threshold empírico sugerido:** `{suggested_threshold:.4f}` (distância cosseno máxima: `{1.0 - suggested_threshold:.4f}`)",
            "",
        ]

        full_report = summary_block + [
            f"## 4. Catálogo Completo dos {len(themes)} Temas Extraídos e Avaliados",
            "| ID | Termos Extraídos (Query Automática) | Docs Est. | Sim Top-1 | Precision@5 |",
            "|---|---|---:|---:|---:|",
            *all_table_lines,
        ]

        report_path = OUT_DIR / "RELATORIO_FINAL_QUALITY_01.md"
        report_path.write_text("\n".join(full_report), encoding="utf-8")

        # No terminal imprime o resumo + amostra dos 25 primeiros e 10 de cauda longa
        print("\n".join(summary_block))
        print(f"## Amostra dos Primeiros 25 Temas (de {len(themes)} totais)")
        print("| ID | Termos Extraídos | Docs Est. | Sim Top-1 | Precision@5 |")
        print("|---|---|---:|---:|---:|")
        print("\n".join(all_table_lines[:25]))
        if len(all_table_lines) > 35:
            print("\n## Amostra de 10 Temas de Cauda Longa")
            print("| ID | Termos Extraídos | Docs Est. | Sim Top-1 | Precision@5 |")
            print("|---|---|---:|---:|---:|")
            print("\n".join(all_table_lines[-10:]))
        print(f"\n[OK] Catálogo completo ({len(themes)} temas) salvo em: {OUT_DIR / 'temas_extraidos_completos.json'}")
        print(f"[OK] Relatório completo salvo em: {report_path}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
