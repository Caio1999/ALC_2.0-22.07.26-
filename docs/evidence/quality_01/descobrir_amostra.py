import os
from pathlib import Path
import psycopg2

WORKSPACE = Path("/home/caio/ALC_Workspace")
FROZEN_DIR = WORKSPACE / "01_congelado"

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

def main():
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "alc"),
        user=os.environ.get("POSTGRES_USER", "alc"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
    )
    conn.set_session(readonly=True)

    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT source, COUNT(*), MIN(timestamp)::date, MAX(timestamp)::date
            FROM public.core_records
            GROUP BY source
            ORDER BY COUNT(*) DESC;
        """)
        stats = cur.fetchall()

        print("=== ESTATÍSTICAS DO CORE (READ-ONLY) ===")
        for src, cnt, dt_min, dt_max in stats:
            print(f"- Fonte: {src} | Registros: {cnt} | Período: {dt_min} até {dt_max}")

        # Pega uma amostra variada usando hash determinístico do ID (sem depender de random)
        cur.execute("""
            SELECT id::text, source, timestamp, content->>'normalized_text'
            FROM public.core_records
            WHERE length(coalesce(content->>'normalized_text', '')) > 80
            ORDER BY md5(id::text || 'quality01')
            LIMIT 12;
        """)
        samples = cur.fetchall()
        cur.close()

        lines = [
            "# Amostra Privada Local — Para Escolha do Golden Dataset (G-MVP-SEMANTIC-QUALITY-01)",
            "",
            "Este arquivo fica apenas no seu disco local. Use os exemplos abaixo para lembrar temas reais do seu histórico.",
            "",
            "## Resumo por Fonte",
        ]
        for src, cnt, dt_min, dt_max in stats:
            lines.append(f"- **{src}**: `{cnt}` registros (`{dt_min}` a `{dt_max}`)")

        lines.extend(["", "## 12 Registros Sorteados do Seu Histórico", ""])
        for i, (rid, src, ts, txt) in enumerate(samples, 1):
            clean_txt = " ".join(str(txt).split())[:450]
            lines.append(f"### Registro {i:02d} | `{src}` | `{ts}` | `id={rid}`")
            lines.append(f"> {clean_txt}...")
            lines.append("")

        out_file = WORKSPACE / "03_quality_01" / "amostra_local_para_caio.md"
        out_file.write_text("\n".join(lines), encoding="utf-8")
        print(f"\nArquivo privado gerado em: {out_file}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
