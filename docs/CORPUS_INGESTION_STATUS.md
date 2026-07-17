# CORPUS_INGESTION_STATUS.md

## 1. Propósito

Rastreia o status real de ingestão de cada fonte listada em "Documentação de Fontes do ALC 2.0.md", já que aquele documento descreve o catálogo mas não o progresso. Este arquivo é o único lugar onde o status de ingestão deve ser atualizado — evita que o status fique disperso em conversas ou documentos de arquitetura.

> Atualizado em 2026-07-16 a partir da ingestão real de Daylio e ChatGPT (ver `docs/GOVERNANCE_LOG.md`) e da auditoria original da pasta `raw/` (ver `BLUEPRINT.md` §18).

## 2. Tabela de Status

| Fonte | Status | Parser Existe? | Raw presente? | Volume Estimado | Prioridade | Observações |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Daylio | `stable` | **Sim** — `src/parser/daylio_parser.py` (implementa `BaseParser`) | **Sim** — `raw/daylio/daylio_export_2026_07_02.csv` | Médio | **Alta** | Primeira fonte com ingestão real concluída (ROADMAP Fase 0 → Fase 1). Formato tabular já aprovado como patrimônio técnico no legado. Ver nota de atualização de 2026-07-16 logo após a tabela. |
| ChatGPT (multi-conta) | `stable` | **Sim** — `src/parser/chatgpt_parser.py` (implementa `BaseParser`); corrigido nesta revisão para conversão correta de timestamp e tratamento nativo de ZIPs aninhados (ver `docs/PARSER_SPECIFICATION.md` §20) | **Sim** — `raw/openai_exports/TecnoResgate99-OpenAI-export.zip` | Muito Alto | Alta | Segunda fonte com ingestão real concluída em 2026-07-16 — ver nota abaixo da tabela e `docs/GOVERNANCE_LOG.md`. |
| WhatsApp (Relacionamento, 2022-atual) | `not_started` | Não | Não — `raw/whatsapp/` vazio | Alto | Alta | Fonte contínua, deve suportar ingestão incremental. Exportar antes de priorizar. |
| Google Keep | `not_started` | Não | Não — `raw/google_keep/` vazio | Médio | Alta | Formato estruturado (Takeout JSON), parser simples. Exportar antes de priorizar. |
| Facebook Messenger (Relacionamento, 2014-2017) | `not_started` | Não | Não — `raw/facebook/` vazio | Alto | Média | Requer parser de export legado Facebook. |
| WhatsApp (Geral, crypto15.db) | `not_started` | Não | Não | Alto | Média | Requer descompressão/decriptação prévia. |
| Diários OCR (idailydiary) | `not_started` | Não | Não | Baixo/Médio | Média | Requer pipeline OCR antes do Parser. |
| Outras IAs (Gemini etc.) | `not_started` | Não | Não | Médio | Média | Formato de export variável por provedor. |
| Facebook Messenger (Geral) | `not_started` | Não | Não | Alto | Baixa | Volume grande, baixa densidade de sinal esperada. |
| Histórico de Navegadores | `not_started` | Não | Não — `raw/browsers/` vazio | Alto | Baixa | Alto ruído, baixo sinal direto. |

> **Atualização de ingestão em 2026-07-16 (Daylio):** ingestão real do Daylio concluída com sucesso — 1806 registros persistidos no PostgreSQL (2 duplicados corretamente ignorados via `ON CONFLICT` apoiado na constraint `UNIQUE (source_id)` de `infra/init/postgres_init.sql`), e 1808 nós `CoreRecord` + 6798 nós `Entity` criados no Neo4j. Ver `docs/GOVERNANCE_LOG.md` (entradas de 2026-07-16) para o detalhamento técnico completo.
>
> **Atualização de ingestão em 2026-07-16 (ChatGPT):** ingestão real do ChatGPT concluída com sucesso — 6178 registros persistidos no PostgreSQL, sem nenhum registro rejeitado por duplicidade nesta primeira carga; a idempotência via `ON CONFLICT (source_id)` foi revalidada, agora contra uma segunda fonte estruturalmente diferente do Daylio. No Neo4j, a ingestão gerou 6178 novos nós `CoreRecord`, além de novos nós `Entity` e `Event`. A ingestão só foi possível após a correção de um bug de determinismo de timestamp (`create_time` Unix epoch sendo lido como string ISO e caindo em fallback `datetime.now()`), documentado em `docs/PARSER_SPECIFICATION.md` §20 e `docs/GOVERNANCE_LOG.md`.
>
> **Totais agregados do Core após esta sessão (Daylio + ChatGPT combinados):** **7984 registros no PostgreSQL**; **7986 nós `CoreRecord`, 19154 nós `Entity` e 6178 nós `Event` no Neo4j.**
>
> **Nota de precisão (fato vs. inferência):** os totais agregados acima (7984 / 7986 / 19154 / 6178) são os valores confirmados nesta sessão. A decomposição por fonte do bloco ChatGPT (6178 registros Postgres; 6178 CoreRecord, ~12356 Entity novos, 6178 Event no Neo4j) foi **calculada por diferença aritmética** entre o total agregado e o checkpoint isolado do Daylio já registrado em 16/07 (1806 Postgres / 1808 CoreRecord / 6798 Entity / 0 Event) — não é uma medição direta e independente por fonte reportada nesta sessão. Se uma decomposição exata por fonte for necessária (ex.: para o Motor de Consolidação na Fase 2), recomenda-se extrair via `SELECT source, COUNT(*) FROM core_records GROUP BY source;` em vez de assumir esta subtração.

## 3. Definição de Status

- `not_started` — fonte catalogada, nenhum parser implementado (mesmo que o raw já esteja presente).
- `parser_dev` — parser em desenvolvimento.
- `parser_ready` — parser testado, ingestão não executada.
- `ingesting` — ingestão incremental em andamento.
- `stable` — fonte totalmente ingerida e incremental configurada.
- `quarantine` — fonte com falhas recorrentes de validação de schema (ver `OPERATIONAL_RUNBOOK.md`).

## 4. Regra de Priorização

Prioridade alta = fontes estruturadas, contínuas, com alta densidade semântica **e com raw já disponível em `raw/`** (Daylio, ChatGPT). Isso reduz retrabalho e valida o pipeline (Parser → Core → Query) antes de enfrentar fontes de alto custo de engenharia (OCR, crypto15.db, Messenger legado) ou que ainda exigem exportação manual (WhatsApp, Keep, Facebook). Com Daylio e ChatGPT agora `stable`, a próxima fonte prioritária (Google Keep ou WhatsApp Relacionamento) exige exportação manual antes de qualquer trabalho de parser — ver coluna Observações acima.

## 5. Classificação para o legado V8.x (ver `BLUEPRINT.md` §16)

Ao decidir o que promover de RIS/Matrizes antigos para o Core, classificar cada item como:
- `converges_to_alc20_core` — dado estruturado real, promover via parser dedicado.
- `bridge_document` — referência metodológica útil, não vira corpus.
- `legacy_or_ephemeral` — descartar.

## 6. Atualização

Este arquivo deve ser atualizado a cada mudança real de status — nunca deixado desatualizado em relação ao código (esta foi uma das inconsistências corrigidas na revisão de 2026-07-07: a versão anterior listava Daylio como `not_started` mesmo com o Roadmap já descrevendo o parser "em andamento"). Toda mudança relevante de arquitetura decorrente de uma ingestão específica deve gerar entrada correspondente em `GOVERNANCE_LOG.md`.
