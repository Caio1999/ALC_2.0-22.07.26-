# CORPUS_INGESTION_STATUS.md

## 1. Propósito

Rastreia o status real de ingestão de cada fonte listada em "Documentação de Fontes do ALC 2.0.md", já que aquele documento descreve o catálogo mas não o progresso. Este arquivo é o único lugar onde o status de ingestão deve ser atualizado — evita que o status fique disperso em conversas ou documentos de arquitetura.

> Atualizado em 2026-08-29 com o fechamento documental de `G-MVP-VERSION-01`.
> A disponibilidade física do raw é registrada conforme o checkout atual; a
> disponibilidade externa/legada é identificada como tal, sem inferir presença
> no checkout.

## 2. Tabela de Status

| Fonte | Status | Parser Existe? | Raw presente? | Volume Estimado | Prioridade | Observações |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Daylio | `stable` | **Sim** — `src/parser/daylio_parser.py` (implementa `BaseParser`) | **Não no checkout atual** — locator histórico esperado: `raw/daylio/daylio_export_2026_07_02.csv`; candidato externo localizado | Médio | **Alta** | Primeira fonte com ingestão real concluída (ROADMAP Fase 0 → Fase 1). Filename/metadata do candidato existem, mas a identidade atual com o raw histórico não é permanentemente provada; é material de preservação, não prova de regeneração completa from-raw. |
| ChatGPT (multi-conta) | `stable` | **Sim** — `src/parser/chatgpt_parser.py` (implementa `BaseParser`); corrigido nesta revisão para conversão correta de timestamp e tratamento nativo de ZIPs aninhados (ver `docs/PARSER_SPECIFICATION.md` §20) | **Não no checkout atual** — candidato externo com o filename esperado localizado | Muito Alto | Alta | Segunda fonte com ingestão real concluída em 2026-07-16 — ver nota abaixo da tabela e `docs/GOVERNANCE_LOG.md`. Não há hash/manifest histórico durável que prove a identidade exata do candidato; ele será preservado no Slice C, sem ser alegado como condição do restore do Core atual. |
| WhatsApp (Relacionamento, 2022-atual) | `not_started` | Não | Não — `raw/whatsapp/` vazio | Alto | Alta | Fonte contínua, deve suportar ingestão incremental. Exportar antes de priorizar. |
| Google Keep | `stable` | **Sim** — `src/parser/google_keep_parser.py`; adaptador `src/ingest_google_keep.py`; contrato reconciliado `BaseParser.parse() -> List[CoreRecord]` | **Não no checkout atual** — raw real recuperado externamente em legado ALC | Médio | Alta | Terceira fonte com ingestão canônica concluída (2026-12-03): 2.876 registros persistidos no `alc20_postgres` (total 10.860 CoreRecords), FTS V5 sincronizado, backfill semântico offline concluído sob spec compatível Linux (`6b270b5f...`) e 2.876 nós `CoreRecord` projetados no `alc20_neo4j` (total 10.862). |
| Facebook Messenger (Relacionamento, 2014-2017) | `not_started` | Não | Não — `raw/facebook/` vazio | Alto | Média | Requer parser de export legado Facebook. |
| WhatsApp (Geral, crypto15.db) | `not_started` | Não | Não | Alto | Média | Requer descompressão/decriptação prévia. |
| Diários OCR (idailydiary) | `stable` | **Sim** — `src/parser/idailydiary_parser.py` + `src/ingest_idailydiary.py` (`BaseParser -> List[CoreRecord]`) | **Sim** — `raw/idailydiary/` (339 imagens + `ocr_extracted.json`, ignorado no Git) | Baixo/Médio (338 registros) | Média | Quarta fonte canônica ingerida na Onda 2 (P09, 2026-12-03): 338 entradas válidas (2012-06-07 a 2020-11-23; 1 JPEG corrompido isolado) persistidas no `alc20_postgres` (total 11.198 CoreRecords), FTS V5 sincronizado, backfill semântico concluído sob spec Linux (`6b270b5f...`) e 338 nós `CoreRecord` projetados no `alc20_neo4j` (total 11.200). |
| Outras IAs (Gemini etc.) | `not_started` | Não | Não | Médio | Média | Formato de export variável por provedor. |
| Facebook Messenger (Geral) | `not_started` | Não | Não | Alto | Baixa | Volume grande, baixa densidade de sinal esperada. |
| Histórico de Navegadores | `not_started` | Não | Não — `raw/browsers/` vazio | Alto | Baixa | Alto ruído, baixo sinal direto. |

> **Atualização de ingestão em 2026-07-16 (Daylio):** ingestão real do Daylio concluída com sucesso — 1806 registros persistidos no PostgreSQL (2 duplicados corretamente ignorados via `ON CONFLICT` apoiado na constraint `UNIQUE (source_id)` de `infra/init/postgres_init.sql`), e 1808 nós `CoreRecord` + 6798 nós `Entity` criados no Neo4j. Ver `docs/GOVERNANCE_LOG.md` (entradas de 2026-07-16) para o detalhamento técnico completo.
>
> **Disponibilidade atual do raw Daylio:** o arquivo histórico acima é preservado como fato de ingestão; o locator esperado `raw/daylio/daylio_export_2026_07_02.csv` não existe no checkout principal atual. Há candidato externo com filename/metadados esperados, mas não há prova permanente de que ele seja exatamente o raw histórico; será preservado no Slice C sem alegação de regeneração completa from-raw.
>
> **Atualização de ingestão em 2026-07-16 (ChatGPT):** ingestão real do ChatGPT concluída com sucesso — 6178 registros persistidos no PostgreSQL, sem nenhum registro rejeitado por duplicidade nesta primeira carga; a idempotência via `ON CONFLICT (source_id)` foi revalidada, agora contra uma segunda fonte estruturalmente diferente do Daylio. No Neo4j, a ingestão gerou 6178 novos nós `CoreRecord`, além de novos nós `Entity` e `Event`. A ingestão só foi possível após a correção de um bug de determinismo de timestamp (`create_time` Unix epoch sendo lido como string ISO e caindo em fallback `datetime.now()`), documentado em `docs/PARSER_SPECIFICATION.md` §20 e `docs/GOVERNANCE_LOG.md`.

> **Disponibilidade atual do raw ChatGPT:** `raw/openai_exports/TecnoResgate99-OpenAI-export.zip` não existe no checkout canônico atual. Há candidato externo com o filename esperado, mas não há hash/manifest histórico durável que prove sua identidade exata; o Slice C o preservará sem depender dessa alegação para o restore do Core atual.
>
> **Totais agregados do Core após esta sessão (Daylio + ChatGPT combinados):** **7984 registros no PostgreSQL**; **7986 nós `CoreRecord`, 19154 nós `Entity` e 6178 nós `Event` no Neo4j.**
>
> **Nota de precisão (fato vs. inferência):** os totais agregados acima (7984 / 7986 / 19154 / 6178) são os valores confirmados nesta sessão. A decomposição por fonte do bloco ChatGPT (6178 registros Postgres; 6178 CoreRecord, ~12356 Entity novos, 6178 Event no Neo4j) foi **calculada por diferença aritmética** entre o total agregado e o checkpoint isolado do Daylio já registrado em 16/07 (1806 Postgres / 1808 CoreRecord / 6798 Entity / 0 Event) — não é uma medição direta e independente por fonte reportada nesta sessão. Se uma decomposição exata por fonte for necessária (ex.: para o Motor de Consolidação na Fase 2), recomenda-se extrair via `SELECT source, COUNT(*) FROM core_records GROUP BY source;` em vez de assumir esta subtração.
>
> **Atualização de consolidação em 2026-07-17 (execução histórica da implementação simplificada; Fase 2 hoje classificada como parcial):** o Motor de Consolidação (`src/core/consolidation.py`) rodou contra o Neo4j real via `apoc.refactor.mergeNodes`, fundindo entidades duplicadas (mesmo nome normalizado + mesmo `type`) em nós canônicos. Isso **não altera** os totais do PostgreSQL (7984 registros — tabela append-only, fora do escopo do Motor de Consolidação, que opera só no Neo4j) nem os nós `CoreRecord` no Neo4j (mantidos em 7986). Já os nós `Entity` no Neo4j, que estavam em **19154**, caíram para **2229** (29281 fusões); os nós `Event` subiram de **6178** para **12356** — efeito colateral esperado do parâmetro `mergeRels: true` do APOC (relações de evento duplicadas ao serem transferidas para o nó canônico durante a fusão), a ser tratado na Fase 4 (Motor de Evidências) ou via query de limpeza dedicada. Os totais agregados listados no bloco acima (referentes à sessão de 16/07, antes da consolidação) permanecem inalterados como registro histórico daquela sessão — este bloco documenta o estado seguinte, pós-consolidação. Ver `docs/GOVERNANCE_LOG.md` (2026-07-17) para o detalhamento completo da execução.
>
> **Atualização Google Keep — checkpoint 2026-08-29:** a validação real V4 ocorreu exclusivamente em stores isolados e descartáveis, usando raw recuperado externamente no legado ALC; não houve ingestão no Core/corpus canônico e o raw não foi restaurado ao checkout. O teste confirmou 2876 registros persistíveis, 2876 occurrence keys presentes e distintas, ausência de lineage identityless, primeira ingestão PostgreSQL/Neo4j coerente, readers por `id`/`source_id`, metadata/provenance V4 e reingestão idêntica sem novos UUIDs, versões ou projeções Neo4j. Essa evidência promove o parser/adaptador a `parser_ready`; não afirma `stable`.

> **Atualização Google Keep — fechamento P08 em 2026-12-03 (`stable`):** ingestão canônica concluída e auditada com **2.876 registros** persistidos no `alc20_postgres` (elevando o Core para **10.860 CoreRecords**: 6.178 ChatGPT + 1.806 Daylio + 2.876 Google Keep), projeção FTS V5 atualizada, backfill semântico offline concluído sob `COMPATIBLE_EMBEDDING_SPEC_IDS` (`6b270b5f...`) e **2.876 nós `CoreRecord`** sincronizados no `alc20_neo4j` (total **10.862 nós `CoreRecord`**; 0 relações entrantes até execução da Fase 3). Fonte promovida a `stable`.
>
> **Promoção RapidOCR PP-OCRv4 (`idailydiary` `parser_version=2.0.0`) em 2026-12-03:** upgrade determinístico com filtragem espacial de barras de UI e deduplicação por `image_sha256` (339 capturas brutas -> 338 válidas -> 283 entradas únicas com `aliases` ordenados e 100% idempotência), painel visual `raw/idailydiary/auditoria_ocr.html` e 100% de cobertura semântica offline (`6b270b5f...`).
>
> **Atualização Diários OCR (`idailydiary`) — Onda 2 / P09 em 2026-12-03 (`stable`):** extração OCR paralela determinística (`tesseract-ocr 5.3.4`, `por+eng`, cache SHA-256 em `raw/idailydiary/ocr_extracted.json`) sobre 339 imagens (338 válidas + 1 arquivo corrompido `Capture30-07-2018-02.35.59.jpg` isolado). Ingestão V4 idempotente concluída com **338 registros** persistidos no `alc20_postgres` (elevando o Core para **11.198 CoreRecords**: 6.178 ChatGPT + 1.806 Daylio + 2.876 Google Keep + 338 iDailyDiary), projeção FTS V5 atualizada, backfill semântico offline concluído sob `COMPATIBLE_EMBEDDING_SPEC_IDS` (`6b270b5f...`) e **338 nós `CoreRecord`** sincronizados no `alc20_neo4j` (total **11.200 nós `CoreRecord`**). Fonte promovida a `stable`.


> **Nota de acurácia sobre o critério de fusão:** a implementação atual do Motor de Consolidação funde por correspondência exata de nome (normalizado para minúsculas) + `type`, sem cálculo de score de confiança, sem comparação de aliases/contexto/embeddings, e sem os caminhos `separate`/`quarantine` — divergindo do critério mais granular descrito em `docs/CORE_ENGINE_SPECIFICATION.md` §5 e do item de checklist correspondente em `ROADMAP.md` Fase 2. Na prática, isso significa que entidades homônimas mas semanticamente distintas (ex.: duas pessoas diferentes com o mesmo nome e mesmo `type`) seriam fundidas incondicionalmente nesta versão — risco aberto, não mitigado nesta revisão.

## 3. Definição de Status

- `not_started` — fonte catalogada, nenhum parser implementado (mesmo que o raw já esteja presente).
- `parser_dev` — parser em desenvolvimento.
- `parser_ready` — parser/adaptador testado e validado, sem ingestão no Core/corpus canônico nem configuração incremental estável.
- `ingesting` — ingestão incremental em andamento.
- `stable` — fonte totalmente ingerida e incremental configurada.
- `quarantine` — fonte com falhas recorrentes de validação de schema (ver `OPERATIONAL_RUNBOOK.md`).

## 4. Regra de Priorização

Prioridade alta = fontes estruturadas, contínuas, com alta densidade semântica e raw disponível no checkout quando uma nova ingestão for necessária. Daylio permanece `stable` pelo histórico de ingestão e pela prova auditável G-MVP-READ-01B, mas seu locator histórico não está presente no checkout atual; isso não é gate para a consulta factual já demonstrada e passa a ser requisito operacional antes de qualquer nova ingestão Daylio. ChatGPT, Google Keep e as demais fontes seguem a disponibilidade indicada na tabela.

## 5. Classificação para o legado V8.x (ver `BLUEPRINT.md` §16)

Ao decidir o que promover de RIS/Matrizes antigos para o Core, classificar cada item como:
- `converges_to_alc20_core` — dado estruturado real, promover via parser dedicado.
- `bridge_document` — referência metodológica útil, não vira corpus.
- `legacy_or_ephemeral` — descartar.

## 6. Atualização

Este arquivo deve ser atualizado a cada mudança real de status — nunca deixado desatualizado em relação ao código (esta foi uma das inconsistências corrigidas na revisão de 2026-07-07: a versão anterior listava Daylio como `not_started` mesmo com o Roadmap já descrevendo o parser "em andamento"). Toda mudança relevante de arquitetura decorrente de uma ingestão específica deve gerar entrada correspondente em `GOVERNANCE_LOG.md`.

> **Refinamento OCR RapidOCR 2.5x + Viterbi (`idailydiary` `parser_version=2.1.0`, 2026-12-03):** upscale Lanczos 2.5x (`unclip_ratio=1.2`), recorte de barra superior/calendário e segmentação lexical PT-BR/EN com pontuação e dicionário sem acento (283 entradas únicas, 100% cobertura semântica offline).
