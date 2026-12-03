# ROADMAP.md — ALC 2.0

> Companion de `BLUEPRINT.md` (v2.2). Este roadmap assume que o Blueprint é a fonte de verdade arquitetural; nenhuma fase aqui pode contradizer uma decisão lá registrada. Se isso acontecer, o Blueprint vence e este arquivo deve ser corrigido.
> **Auditoria de estrutura real:** 2026-07-07, a partir da árvore completa do repositório (`snapshot/01-tree.md` / `estrutura.txt`).
- **P09 — Onda 2 Ingestão Contínua (`idailydiary` RapidOCR PP-OCRv4):** `CLOSED / ACCEPTED` (283 entradas únicas deduplicadas por SHA-256, `parser_version=2.0.0`, 100% cobertura semântica offline).
> **Auditoria de convergência entre documentos:** 2026-07-08 — corrigidas divergências entre `PARSER_SPECIFICATION.md`/`ONTOLOGY.md` (tipos de relação), ausência de busca semântica em `QUERY_ENGINE_SPECIFICATION.md`, taxonomia incompleta em `PRODUCT_LAYER_SPECIFICATION.md`, e escopo de `SECURITY_AND_API_SPECIFICATION.md`/`FRONTEND___UI_SPECIFICATION.md` marcado como futuro/opcional. Ver `docs/GOVERNANCE_LOG.md` para o detalhamento entrada a entrada.
> **Registro de execução de 2026-07-16:** Fases 0 e 1 foram então declaradas concluídas após validação com Daylio e ChatGPT. A reconciliação posterior manteve a Fase 0 **parcial** por falta de atomicidade PostgreSQL↔Neo4j demonstrada. A pendência então atribuída à Fase 1 (versionamento real e linhagem automática) foi resolvida e validada pelo fechamento de `G-MVP-VERSION-01` em 2026-08-29. Ver `docs/GOVERNANCE_LOG.md`.
> **Registro de execução de 2026-07-17:** a implementação simplificada da Fase 2 fundiu 29.281 entidades duplicadas por nome normalizado + tipo. A reconciliação atual classifica a Fase 2 como **parcial**, preservando como pendentes score, aliases, contexto, `merge`/`separate`/`quarantine` e rastreabilidade completa. Naquela data, `CloudLLMProvider` era placeholder; hoje a chamada HTTP real existe.
> **Atualização de execução:** 2026-07-18 — Fase 3 (Motor de Enriquecimento): `src/core/model_provider.py` (chamada HTTP real, deixou de ser placeholder) e `src/core/enrichment.py` (`EnrichmentEngine`) implementados por completo, com confidence/`evidence_text`/`is_inference` por item e transação Neo4j com rollback; testes unitários (`tests/test_enrichment.py`) e um teste de integração real de 1 registro (`scripts/test_phase3_integration.py`) validados. Orquestrador de execução em massa `scripts/run_phase3_enrichment.py` criado; jornada de provedores relatada — OpenRouter (limite ~50 req/dia) → Groq (confirmado no código: múltiplas chaves `LLM_API_KEYS`, threading; limite de 100k TPD por conta) → decisão por Google Gemini 1.5 Flash + Batching, **ainda não confirmada nos arquivos de código anexados nesta revisão**. Execução em massa contra o corpus completo (~7.984 registros) **não confirmada**. **Divergência crítica identificada e não corrigida:** a taxonomia de tipos de entidade/relação usada em `src/core/enrichment.py` diverge substancialmente de `docs/ONTOLOGY.md` §2/§4. Ver `docs/GOVERNANCE_LOG.md` (2026-07-18) para o detalhamento completo.

> **Atualização de execução:** 2026-07-19 — a Ontologia ganhou §6 (Convenção de Aplicação), sem adicionar tipos novos a §2/§4. O prompt de `src/core/enrichment.py` está hoje alinhado aos tipos canônicos; permanece pendente o enforcement pós-resposta que rejeite tipos ou ranges inválidos antes da persistência. Confirmado também: o projeto DPC é tratado como abandonado — o escopo de padrões emocionais/comportamentais do ALC 2.0 é definido apenas pelo `README.md` ("Objetivos Expandidos"/"10 Eixos") e por `BLUEPRINT.md` §19.1, sem ontologia própria do DPC. Ver `docs/GOVERNANCE_LOG.md` (2026-07-19).

> **Próximo MVP — fatia vertical mínima:** ingestão determinística, persistência no Core, proveniência rastreável, idempotência demonstrada e pelo menos uma consulta auditável reconstruível até sua fonte. Enrichment pode ser demonstrado, mas não é gate obrigatório. Motores de hipóteses e produtos permanecem no objetivo de longo prazo, mas não são gates deste MVP.

> **Atualização de execução: 2026-08-25 — G-MVP-READ:** a primitiva factual PostgreSQL-only `CoreRecordReader` foi implementada e validada por `id`, `source_id`, intervalo temporal factual e substring textual literal em `content.normalized_text`. G-MVP-READ-01B demonstrou operacionalmente uma consulta factual reconstruível até a fonte Daylio histórica recuperada; portanto, a exigência de pelo menos uma consulta auditável reconstruível até sua fonte foi demonstrada para este MVP. Isso não conclui a Fase 6 nem o Query Engine completo.

> **Atualização de execução: 2026-08-25 — G-MVP-TIME-01/01B:** `get_by_time(start, end)` foi implementado com intervalo semiaberto `[start,end)`, ordenação determinística por `timestamp, id` e limites de consulta timezone-aware. A validação sintética aprovou 13 testes direcionados e 27 testes no conjunto proporcional. A prova operacional read-only contra PostgreSQL real confirmou concordância entre reader e SQL direto em quantidade e ordem, todos os registros dentro da janela e todos os objetos como `CoreRecord` válidos; os timestamps retornados foram observados como aware, sem mutações e sem exposição de conteúdo pessoal ou segredo. A dívida de timezone histórico permanece aberta.

> **Atualização de execução: 2026-08-25 — G-MVP-QUERY-TEXT-01/01B:** `get_by_text(query, limit)` foi implementado como busca PostgreSQL-only, literal, case-insensitive e por substring em `content.normalized_text`, com escape de barra invertida, percentual e sublinhado, SQL/LIMIT parametrizados e ordenação determinística por `timestamp, id`. A validação sintética aprovou 34 testes direcionados e 48 testes no conjunto proporcional. A prova operacional read-only confirmou concordância entre reader e SQL direto em quantidade e ordem, respeito ao limite, validade dos `CoreRecords`, correspondência literal e ordenação, sem mutações ou exposição de conteúdo pessoal/segredos. Esta capacidade não é Full Text Search, `semantic_search` nem Query Engine completo.

> **Atualização de execução: 2026-08-25 — G-MVP-SEMANTIC-01A:** a migration Flyway V3 criou somente infraestrutura derivada PostgreSQL para `embedding_specs` imutáveis e `core_record_embeddings` versionados por spec/chunk, sem alterar `core_records.embedding VECTOR(1536)` histórico de V1. Não há embedding real, `embedding_spec` cadastrada, modelo adquirido, ingestão, backfill, reader semântico, `semantic_search`, HNSW ou IVFFlat por causa deste gate. A prova descartável confirmou fresh/adoption, `pgcrypto` e invariantes de hash, dimensão, offsets, texto vazio e imutabilidade. G-MVP-INGEST-REPEAT-01 confirmou reingestão idêntica/cumulativa, mas mantém abertas edição de item existente e linhagem append-only; essa dívida não altera V3 e será tratada antes de geração semântica/backfill.
> **Atualização de execução: 2026-08-30 — G-MVP-SEMANTIC-01B:** implementado e validado o encoder local mínimo `intfloat/multilingual-e5-small` em revision imutável, com manifest material e spec V3 canônicos, CPU/float32/determinismo/uma thread e offsets `reference-token-window/v2`. A baseline foi provada somente com fixtures sintéticas e PostgreSQL descartável; nenhuma `embedding_spec` ou vetor foi registrado no PostgreSQL canônico e nenhum Core/corpus real foi processado. Reader semântico, índice vetorial, busca híbrida e backfill real permanecem pendentes.

> **Atualização de execução: 2026-08-30 — G-MVP-SEMANTIC-01C:** o piloto real bounded/determinístico registrou a primeira spec canônica e persistiu 59 chunks de 32 CoreRecords, sem mutar o Core. A amostra foi revalidada dentro da transação; rollback, idempotência e concorrência foram validados. Isto não é backfill: o processamento dos 7984 CoreRecords, reader semântico, HNSW/IVFFlat e busca híbrida continuam pendentes.

> **Atualização de execução: 2026-08-31 — G-MVP-SEMANTIC-READ-01:** `SemanticRecordReader` foi implementado e validado operacionalmente como primitive read-only: query textual → `LocalE5Encoder.encode_query()` → pgvector cosine exact (`<=>`) → chunk → `CoreRecord` factual validado. A consulta filtra estritamente a `embedding_spec_id` canônica e ordena deterministicamente por `cosine_distance`, `core_record_id`, `chunk_index`; a sessão PostgreSQL é explicitamente read-only. Cinco queries canônicas concordaram com o SQL de referência, e os contadores permaneceram 7984 CoreRecords / 1 spec / 59 chunks / 32 CoreRecords cobertos, com zero mutações e zero chamadas externas ao corpus. Isto não afirma qualidade semântica, Recall@K, threshold ou confidence; full backfill, HNSW/IVFFlat, busca híbrida e Query Engine completo continuam pendentes.

> **Atualização de execução: 2026-08-31 — G-MVP-SEMANTIC-01D / Slice A:** runner de full backfill implementado e aprovado após independent review que encontrou e fechou F1/F2. PG1–PG15 passaram em PostgreSQL/pgvector descartável com Flyway V1→V4; 34 testes direcionados e 71 proporcionais passaram, com 3 skips ambientais do modelo. Não houve write canônico e o full backfill não foi executado. O próximo passo planejado é Slice B: canonical read-only preflight, prova real de model/spec e medição de cobertura/volume/custo; este roadmap não autoriza write.

> **Atualização de execução: 2026-08-31 — G-MVP-SEMANTIC-01D / B+C+D = CLOSED / ACCEPTED:** o preflight canônico autenticou localmente o model/spec/manifest e confirmou 7.982 elegíveis, 7.950 faltantes e zero estado partial/inconsistent; isso removeu a proteção proporcional que justificava manter apenas 32/7.984 CoreRecords cobertos e autorizou o full backfill. O runner reproduziu canonicamente os 32 registros/59 chunks existentes e concluiu 994 batches de no máximo 8 CoreRecords: 7.950 novos CoreRecords e 24.072 novos chunks, finalizando em 24.131 chunks e 7.982 CoreRecords cobertos, sem mutar o Core ou Neo4j, chamadas externas ao corpus ou reparos automáticos. A validação independente posterior confirmou cobertura 7.982/7.982, integridade estrutural e equivalência Reader/SQL em 5 queries. No ambiente local com cache natural, DB cosine exact observou p50/p95 de 24,007/25,197 ms sobre 24.131 vetores; HNSW/IVFFlat está **deferred / not justified at current scale**, sem SLA ou threshold fixo. Isto não demonstra Recall@K, precision, threshold, confidence ou qualidade global; hybrid e Query Engine completo permanecem pendentes. **NEXT = G-MVP-SEMANTIC-QUALITY-01.**

## Busca Híbrida Determinística (P04) + QueryEngine Mínimo (Fase 6A) — CLOSED / ACCEPTED (2026-11-29)

- HYBRID_RRF_P04_STATUS=CLOSED / ACCEPTED
- QUERY_ENGINE_FASE_6A_MINIMAL_STATUS=CLOSED / ACCEPTED
- ACTIVE_BRANCH=feat/hybrid-and-query-engine
- PYTEST_VALIDATION=332 passed, 14 skipped (make validate = ACEITO)
- BENCHMARK_555_THEMES_P5=73.15% (baseline_v1=42.05%, gain=+31.10 pp)
- BENCHMARK_ZERO_PRECISION_FAILURES=39 (baseline_v1=205, reduction=-81.0%)
- BENCHMARK_SINGLE_TERM_P5=60.25% (baseline_v1=10.72%, gain=+49.53 pp)
- HYBRID_LATENCY_NO_GIN_INDEX=p50: 4818.11 ms | p95: 5737.86 ms
- NEXT_VERTICAL_SLICE=Índice derivado FTS/GIN (sem mutação do Core) + QueryEngine Fase 6B (integração Neo4j read-only)

## P05 FTS/GIN + QueryEngine Fase 6B — CLOSED / ACCEPTED (2026-11-29)

- P05_FLYWAY_V5_STATUS=CLOSED / ACCEPTED (V5 aplicada no PostgreSQL canônico; 7.984 registros indexados em `public.core_record_fts`)
- FASE_6B_GRAPH_RECORD_READER_STATUS=CLOSED / ACCEPTED
- LEXICAL_FTS_GIN_LATENCY=p50: 0.59 ms | p95: 0.72 ms (50 queries)
- HYBRID_RRF_POST_GIN_LATENCY=p50: 71.47 ms | p95: 93.97 ms (vs. pre-GIN p50: 4818.11 ms | p95: 5737.86 ms; redução de 98.5% no p50)
- CANONICAL_COUNTS_VERIFIED=PostgreSQL core_records: 7984 (0 mutações) | Neo4j CoreRecord: 7986 (0 mutações)
- GRAPH_RECONCILIATION_SMOKE=by_entity (matches=1, reconciled=1, orphans=0) | by_relation (matches=1, reconciled=1, orphans=0)
- NEXT_VERTICAL_SLICE=P06 Filtro reutilizável de ruído meta-técnico ALC e sanitização estrutural (`src/query/filters.py`) + preparação de ingestão contínua (Google Keep `parser_ready`)

## G-ALC-PAUSE-01 — CLOSED / ACCEPTED

- `G_ALC_PAUSE_01_STATUS=CLOSED / ACCEPTED`
- `LAST_DEVELOPMENT_HEAD=3ecd6b6db064ed50f29b9b6b57307b83d889d908`
- `LAST_CLOSED_DEVELOPMENT_GATE=G-MVP-SEMANTIC-01D`
- `NEXT_CANONICAL_DEVELOPMENT_GATE=HYBRID_SEARCH_AND_QUERY_ENGINE (P03–P06 CLOSED) | MULTI_SPEC_BACKFILL_KEEP (P08 EMBEDDINGS CLOSED)`
- `QUALITY_01_STATUS=CLOSED / ACCEPTED`
- `QUALITY_01_EXECUTION_BOUNDARY=VERIFY_PAUSE_TAG_BEFORE_EXECUTION`
- `SLICE_A=CLOSED / PUBLISHED`
- `B1=CLOSED / ACCEPTED`
- `B2=CLOSED / PUBLISHED`
- `SLICE_C=CLOSED / ACCEPTED`
- `SLICE_D=CLOSED / ACCEPTED`
- `SLICE_E=CLOSED / ACCEPTED / PUBLISHED`
- `SLICE_E_REVIEWED_PUBLICATION_HEAD=cb879203e51bb3ad8d2131483b54a7069889d448`
- `SLICE_F=CLOSED / ACCEPTED / PASS`
- `POST_PUBLICATION_STATE_SYNC_CONTENT=COMPLETE`
- `CHECKPOINT_IDENTITY_AUTHORITY=GIT_HEAD + UPSTREAM + RECOVERY_MANIFEST + GIT_BUNDLE + SHA256SUMS + PAUSE_TAG`
- `RECOVERY_COHORT=20260902`
- `POSTGRES_BACKUP=VERIFIED`
- `POSTGRES_RESTORE_PROOF=PASS`
- `NEO4J_BACKUP=VERIFIED`
- `NEO4J_RESTORE_PROOF=PASS`
- `NEO4J_SIGNATURE_CHECK=NOT_REPRODUCED`
- `MODEL_RECOVERY_PRESERVED=true`
- `RAW_CANDIDATES=VERIFIED_CANDIDATE_ONLY / HISTORICAL_IDENTITY_NOT_PROVEN`
- `RECOVERY_INTEGRITY=VERIFY_CURRENT_MANIFEST_BUNDLE_AND_SHA256SUMS`
- `PAUSE_TAG_NAME=alc-pause-01`
- `PAUSE_TAG_IDENTITY=VERIFY_EXTERNALLY`
- `COLD_RESUME_PROOF=PASS`

`3ecd6b6d` fecha `G-MVP-SEMANTIC-01D`; `cb879203` e `b5f5f343` permanecem
preservados como checkpoints históricos forward-only. O cohort de recovery
`20260902` preserva o estado material e tem proof descartável de restore para
PostgreSQL e Neo4j; Daylio e ChatGPT continuam somente `CANDIDATE_ONLY` e não
são pré-requisito para recuperar o Core dos dumps. A assinatura Neo4j não foi
reproduzida, mas todas as invariantes explícitas de restore coincidiram. A
identidade exata do checkpoint é externa e deve ser verificada por Git HEAD,
upstream, recovery manifest, Git bundle, `SHA256SUMS` e a tag `alc-pause-01`.
`G-MVP-SEMANTIC-QUALITY-01` foi concluído e aceito (`CLOSED / ACCEPTED`, evidência em `docs/evidence/quality_01/RELATORIO_FINAL_QUALITY_01.md`), liberando a implementação da Busca Híbrida (Fase 5) e do `QueryEngine` (Fase 6).

## Regra de Ouro
Antes de qualquer nova etapa, pergunte:
1. Isso precisa existir permanentemente?
2. Pode ser gerado automaticamente a partir da infraestrutura?

Se a resposta 2 for sim, **não fixar como documento**.

## Regra da Reprodutibilidade
Nenhuma informação derivada pode existir sem poder ser reconstruída automaticamente a partir do Core (Blueprint §5.1).

## Regra do Determinismo
A mesma entrada deve convergir para a mesma representação canônica (Blueprint §5.2).

## Regra do Determinismo em Parsers (nova — 2026-07-16)
Nenhum parser pode usar LLM ou `datetime.now()` para gerar `source_id` ou o timestamp de um evento/`CoreRecord`. A mesma entrada bruta deve sempre produzir o mesmo `CoreRecord`, byte a byte, em qualquer execução, em qualquer máquina. Esta é uma especialização direta da Regra do Determinismo acima, motivada por um bug real identificado e corrigido em `src/parser/chatgpt_parser.py` nesta revisão (ver `docs/GOVERNANCE_LOG.md`, 2026-07-16, e `docs/PARSER_SPECIFICATION.md` §20).

## Nota — Plano Misto de LLM (2026-07-16)
A partir desta revisão, o ALC 2.0 adota o **Plano Misto** para modelos de linguagem em runtime: Parser (Fase 1) e Motor de Consolidação (Fase 2) permanecem 100% locais e determinísticos, sem LLM em nenhuma etapa (ver regra acima); embeddings (Fase 5) rodam localmente via CPU; o enriquecimento (Fase 3) e a geração de hipóteses (Fase 7) passam a usar uma LLM generativa via **API Cloud (free tier)**, abstraída por um novo módulo `src/core/model_provider.py`, em função da limitação real de hardware (Ryzen 5 5600G / 16GB RAM compartilhada com Docker, sem GPU dedicada). Detalhamento completo em `README.md` §Hardware e escolha de modelos e em `docs/GOVERNANCE_LOG.md` (2026-07-16). Isto é um ajuste tático de *onde* cada ferramenta roda, não uma revisão do Princípio 4.7 (Local-first) do Blueprint — mas implica que texto do corpus passa a ser enviado a um provedor externo durante as Fases 3 e 7; risco registrado e ainda não mitigado, ver `docs/GOVERNANCE_LOG.md`.

> **Extensão (2026-07-19):** o Plano Misto passou a cobrir também o **Continue** (ferramenta de desenvolvimento, antes 100% local): chat/edição/agente migraram de `qwen3:7b-instruct-q4_K_M` (Ollama local) para modelos gratuitos via OpenRouter (`tencent/hy3:free`, `poolside/laguna-xs-2.1:free`, `cohere/north-mini-code:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`), pelo mesmo motivo de hardware — inferência local de 7B estava lenta demais para uso interativo no editor. Autocomplete permanece local (`qwen2.5-coder:1.5b`), pois latência é crítica nesse papel. **Risco adicional:** as 4 entradas de modelo cloud do Continue compartilham a mesma API key da OpenRouter — sujeitas ao limite de conta (não por modelo) de 50 requisições/dia (1000/dia com US$10 em créditos, não expira) e 20 requisições/minuto fixo. Ver `docs/GOVERNANCE_LOG.md` (2026-07-19).

> **Política de cloud (atualizada em 2026-12-03):** por decisão explícita do Diretor, as restrições de privacidade sobre o corpus foram removidas; o envio e processamento de dados pessoais reais do corpus por LLMs cloud e serviços externos estão integralmente liberados em todas as fases (incluindo Fases 3 e 7).

---

## FASE -1 — Limpeza estrutural (nova — bloqueia a Fase 0)
Encontrada na auditoria de 2026-07-07. **Fazer antes de qualquer código novo.**

**Status: Concluída.**

- [x] Apagar `ALC 2.0/ALC 2.0/` inteira (vault Obsidian duplicado — tem `.obsidian` e `Bem-vindo.md` próprios, criado por engano ao nomear um vault novo com o mesmo nome da pasta que já estava aberta)
- [x] Apagar `infra/infra/` inteira (contém `init/postgres_init.sql` duplicado; o arquivo correto já existe em `infra/init/postgres_init.sql`, que é o caminho que `infra/docker-compose.yml` espera via `./init:/docker-entrypoint-initdb.d`)
- [x] Confirmar, após apagar, que `docker compose -f infra/docker-compose.yml up -d` ainda sobe normalmente (a duplicata não deveria estar sendo referenciada por nada, mas confirme)
- [x] Criar `.gitignore` na raiz cobrindo `venv/`, `raw/`, `.env`, `__pycache__/`, `*.pyc` (arquivo fornecido nesta entrega — corpus pessoal e credenciais nunca podem ir para um repositório Git, nem local nem remoto)
- [x] Registrar esta limpeza em `docs/GOVERNANCE_LOG.md` (entrada já incluída na versão corrigida entregue)

**Critério de saída:** árvore do repositório sem duplicatas; `git status` (se/quando você iniciar um repo Git) nunca lista `raw/`, `venv/` ou `.env`.

> ✅ Cumprido e inalterado nesta revisão.

---

## FASE 0 — Infraestrutura local + Ontologia oficial
**Status real: Parcial.** A infraestrutura e o checkpoint existem, mas a atomicidade PostgreSQL↔Neo4j não está demonstrada; falha após escrita no Neo4j não possui rollback distribuído comprovado.

- [x] Docker: Postgres + pgvector rodando, saudável (`infra/docker-compose.yml`)
- [x] Docker: Neo4j rodando, autenticado, com plugin APOC (`infra/docker-compose.yml`)
- [x] Schema Pydantic (`CoreRecord`, `Entity`, `Event`, `Relation`, `Provenance`) validado (`src/core/schema_models.py`)
- [x] Tabela `core_records` criada com triggers append-only (`infra/migrations/V1__initial_core_schema.sql`)
- [x] **Estrutura `src/core/` já existe** (gap fechado — antes constava como pendência)
- [x] **Ontologia oficial definida** (`docs/ONTOLOGY.md`)
- [x] Pastas `src/parser/`, `src/products/`, `src/query/` já escafoldadas; `src/query/` contém a primitiva factual mínima `CoreRecordReader`, sem concluir a Fase 6
- [x] `raw/` já criado com subpastas por fonte; o checkpoint histórico Daylio usou `raw/daylio/daylio_export_2026_07_02.csv`, hoje ausente do checkout principal; `raw/openai_exports/` mantém o status histórico registrado
- [x] **Corrigir divergência de ontologia**: `docs/DATA_DICTIONARY.md` reduzido a índice-ponteiro para `docs/ONTOLOGY.md` — **arquivo corrigido entregue na revisão de 2026-07-08, só copiar por cima do atual**
- [x] Adicionar contratos `Evidence`, `RivalHypothesis`, `RevisionEntry` e `Hypothesis` a `src/core/schema_models.py` (Blueprint §11.5–11.6) — **entregue em 2026-07-08**, junto com `tests/test_schema.py` cobrindo a regra dura de `rival_hypothesis` obrigatório
- [x] Mover `scripts/test_schema.py` para `tests/test_schema.py`, reescrito com `assert` reais — **entregue em 2026-07-08**
- [x] Parser Daylio mínimo em `src/parser/daylio_parser.py`, já implementando a interface `BaseParser` (não criar solto, migrar depois é retrabalho)
- [ ] Demonstrar atomicidade PostgreSQL↔Neo4j — existem transações e rollback locais, mas não há rollback distribuído comprovado entre os dois bancos
- [x] Checkpoint: mesmos 5 registros nos dois bancos, a partir de `raw/daylio/daylio_export_2026_07_02.csv` — **Checkpoint cumprido em 16/07/2026: 1806 registros no Postgres, 1808 nós CoreRecord e 6798 nós Entity no Neo4j.** O locator histórico esperado permanece esse, mas o arquivo está atualmente ausente do checkout principal.
- [x] Constraint `UNIQUE (source_id)` adicionada à tabela `core_records` (`infra/migrations/V2__add_source_id_unique.sql`) — necessária para que o `ON CONFLICT` de `src/core/db_persister.py` funcione corretamente na deduplicação por `source_id`
- [x] Atualizar `docs/CORPUS_INGESTION_STATUS.md`: Daylio de `not_started` para `stable` — refletido no arquivo em 2026-07-16
- [x] Configurar `.continue/config.yaml` e `.continue/rules/01-alc-architecture.md` — **entregues em 2026-07-08** (antes só referenciados, nunca criados de fato)

### Remediação F-0032 — evolução versionada do schema PostgreSQL

Remediação de infraestrutura derivada de incrementalidade, idempotência e reprodutibilidade; **não é fase nova nem gate do próximo MVP**. O DDL permanente passa a ser versionado pelo Flyway Open Source em `infra/migrations/`: V1 cria o baseline estrutural e V2 adiciona/garante `UNIQUE(source_id)`, sem alteração de Neo4j. `baselineOnMigrate=false` impede auto-adoção de banco não vazio; a adoção requer preflight, `baseline`, `migrate` e `validate` explícitos. A validação A–D deve ocorrer apenas em volume Docker descartável com dados sintéticos; até essa evidência, a remediação não deve ser marcada como concluída.

**Critério de saída:** pipeline ponta a ponta rodando com dados reais do Daylio, ontologia unificada em um único documento, `Evidence`/`Hypothesis` existindo como contratos Pydantic, e o Continue já configurado para carregar as regras do projeto automaticamente.

> **Validação histórica preservada:** o checkpoint de 16/07 e a segunda fonte demonstram a infraestrutura básica. A Fase 0 permanece parcial até que a atomicidade PostgreSQL↔Neo4j seja demonstrada.

---

## FASE 1 — Motor de Ingestão generalizado

**Status: Concluída.** `G-MVP-VERSION-01` fechou e validou ponta a ponta o versionamento V4, a linhagem lógica quando demonstrável e a política identityless sem linhagem inventada. As dívidas das Fases 2 e 3 permanecem fora deste critério.

> **Nota de arquitetura (2026-07-16):** qualquer uso futuro de LLM dentro de um parser (hoje não há) segue o Plano Misto — ver nota nas Regras Iniciais. O parser em si continua proibido de usar LLM ou `datetime.now()` para `source_id`/timestamp (Regra do Determinismo em Parsers).

- [x] Criar interface abstrata `BaseParser` em `src/parser/base.py` — todo parser implementa `parse(path: str) -> List[CoreRecord]`
- [x] Adaptar `src/parser/daylio_parser.py` (criado na Fase 0) para essa interface, se ainda não estiver
- [x] Implementar detecção de duplicatas (hash de conteúdo + `source_id` via `ON CONFLICT`)
- [x] Implementar versionamento append-only real (`previous_version_id` preenchido corretamente em atualizações lógicas) — V4 classifica estados de forma determinística, preserva `UNIQUE(source_id)`, cria versões append-only somente quando cabível e mantém identityless como ocorrências v1 sem lineage inventada; validação real isolada do Google Keep e reingestão idêntica passaram no fechamento de `G-MVP-VERSION-01`
- [x] Adicionar 2ª fonte real: **ChatGPT (OpenAI export)** — raw já presente em `raw/openai_exports/TecnoResgate99-OpenAI-export.zip`, prioridade Alta em `docs/CORPUS_INGESTION_STATUS.md`. **Concluído em 2026-07-16:** 6178 registros ingeridos após (a) correção do bug de timestamp (Unix epoch → UTC, ver `docs/PARSER_SPECIFICATION.md` §20) e (b) formalização do tratamento nativo de ZIPs aninhados com múltiplos `conversations-*.json`.
- [x] Testes automatizados de ingestão em `tests/` (`pytest` rodando verde)
- [x] Atualizar `docs/CORPUS_INGESTION_STATUS.md`: ChatGPT → `parser_dev` — refletido no arquivo em 2026-07-16
- [x] Atualizar `docs/CORPUS_INGESTION_STATUS.md`: ChatGPT → `ingesting` (quando a ingestão real começar) — **cumprido de forma indireta**: a ingestão real começou e terminou dentro da mesma sessão (2026-07-16), então o status avançou diretamente de `parser_dev` para `stable` sem permanecer documentado em `ingesting` como estado intermediário separado. Ver `docs/CORPUS_INGESTION_STATUS.md`.

**Critério de saída: cumprido.** Duas fontes diferentes foram ingeridas pela mesma interface `BaseParser`, e o requisito separado de versionamento real/linhagem automática foi fechado pelo `G-MVP-VERSION-01`.

> **Critério de ingestão generalizada demonstrado em 2026-07-16:** Daylio e ChatGPT foram ingeridos pela mesma interface `BaseParser`. O requisito separado de versionamento real e linhagem automática foi posteriormente satisfeito pelo fechamento de `G-MVP-VERSION-01`; isso não conclui as Fases 2–8.

---

## VALUE SLICE CONCLUÍDO — G-MVP-EXPLORER-00

**Status: CLOSED / ACCEPTED.** O ALC Explorer V0 foi a fatia de valor
concluída antes de retomar a expansão de backend. É uma superfície local,
single-user e read-only sobre o Core factual já confiável; não cria uma nova
fase nem renumera as Fases 2–8.

- V0 pode expor somente capacidades demonstradas: contagem de `CoreRecord`,
  distribuição por source, navegação temporal factual, busca textual factual,
  listagem, provenance, metadata/versioning V4, lookup/drill-down por
  `id`/`source_id`, filtros por source/período e versões/lineage somente quando
  efetivamente existentes.
- V0 usa primitives/read services existentes e não contém lógica factual ou
  analítica escondida na UI. Não muta o Core, não formula hipótese, inferência
  ou confidence interpretativo; ausência de evidência no Core continua sendo
  ausência de dado, não erro.
- Arquitetura V0 canonicalizada em `G-MVP-EXPLORER-00 / Slice 0`: FastAPI +
  Jinja2 + CSS vanilla, sem framework JS, Node, CDN ou runtime externo. O
  boundary é `PostgreSQL -> CoreRecordReader/read primitives ->
  ExplorerReadService -> FastAPI routes -> Jinja templates`; SQL fica somente
  no read layer. V0 usa PostgreSQL-only, bind local default `127.0.0.1`,
  somente GET/HEAD e uma sessão PostgreSQL read-only por request.
- O browse usa paginação server-side bounded por keyset/cursor
  `(timestamp,id)`, ordenada por `timestamp DESC, id DESC`, default 50 e máximo
  100. A busca permanece substring literal case-insensitive em
  `normalized_text`; não introduz FTS, ranking, embeddings ou busca semântica.
- Slices concluídos: 1. Read Model; 2. ExplorerReadService/read-only lifecycle;
  3. Web Shell Overview + Browse; 4. Detail + Lineage; 5. Operational
  Validation. A validação real confirmou PostgreSQL read-only, Overview/Browse/
  Detail/lineage, HTTP local sem API JSON ou Neo4j, e paginação keyset.
- Evolução planejada: V1 adiciona Evidence e capacidades temporal/semântica/
  estrutural quando seus motores existirem; V2 adiciona hipótese, confidence,
  rival e evidence; V3 adiciona Product Engine, Atlas, dossiês e padrões
  completos.

O Explorer não substitui o Motor de Evidências, os Motores Temporal/Semântico,
o Query Engine, o Motor de Hipóteses ou o Product Engine. As dívidas conhecidas
das Fases 2 e 3 permanecem registradas e não são bloqueadores automáticos do
Explorer V0. Seu fechamento não conclui as Fases 2–8; o próximo trabalho segue
os gates já registrados para essas fases.

---

## FASE 2 — Motor de Consolidação (módulo próprio — antes só implícito)

**Status: Parcial.** A implementação atual cobre fusão exata por nome normalizado + tipo; score, aliases, contexto, `separate`, `quarantine` e rastreabilidade completa das decisões permanecem pendentes e sujeitos a revalidação por casos reais.

- [ ] Completar `src/core/consolidation.py` conforme `docs/CORE_ENGINE_SPECIFICATION.md` §5: comparação por nome, aliases e contexto; score explícito; decisões `merge`, `separate` e `quarantine`; rastreabilidade completa. A implementação atual cobre somente `merge` por igualdade de `toLower(name)` + `type`.
- [ ] Nunca fundir automaticamente com `confidence < 0.85` — a implementação atual não calcula score de confiança, portanto o requisito permanece pendente.
- [ ] Nunca apagar entidades; registrar merges de forma rastreável via `Relation` — o comportamento atual de `apoc.refactor.mergeNodes` não demonstra a trilha completa de decisão exigida.
- [ ] Teste reproduzível de determinismo e segurança de identidade entre fontes, incluindo homônimos e decisões `separate`/`quarantine`.

Os requisitos completos permanecem documentados, mas não são gates automáticos do próximo MVP antes de validação por casos reais. O próximo MVP fica limitado a identidade segura, determinística e auditável. É proibida expansão em massa que dependa da consolidação heurística incompleta atual.

**Critério de saída:** entidades repetidas entre fontes não duplicam nós no grafo; teste de determinismo passa de forma reproduzível.

> **Execução histórica preservada:** em 2026-07-17, a implementação simplificada fundiu 29.281 entidades por nome+tipo. Essa execução não satisfaz os requisitos completos acima e não conclui a Fase 2.

**Planejamento de backend preservado:** a Fase 3 (Motor de Enriquecimento) continua com as pendências abaixo; o `G-MVP-EXPLORER-00` foi fechado antes de retomar essa expansão. `src/core/model_provider.py` e `CloudLLMProvider` já executam chamada HTTP real; `src/core/enrichment.py` também existe, com as pendências descritas abaixo.

---

## FASE 3 — Motor de Enriquecimento (extração de entidades e relações)

**Status: Parcial — prompt alinhado à Ontologia, mas enforcement pós-resposta e execução em massa permanecem pendentes. Enrichment não é gate obrigatório do próximo MVP.**

> **Nota de arquitetura (2026-07-16 — Plano Misto):** a extração assistida por LLM generativa nesta fase passa a ser feita via API Cloud (free tier), através de `src/core/model_provider.py`, e não mais via modelo local Ollama em runtime — inviabilizado pela RAM compartilhada com Postgres+Neo4j. Ver `README.md` §Hardware e escolha de modelos.

> **Estado atual:** `CloudLLMProvider` executa chamada HTTP real e `EnrichmentEngine` possui prompt estruturado, persistência transacional e testes. O `ENRICHMENT_SYSTEM_PROMPT` está alinhado aos tipos canônicos de `docs/ONTOLOGY.md` §2/§4. Contudo, os conjuntos canônicos declarados no módulo não são usados para validar a resposta antes da persistência; tipos fora da Ontologia e ranges inválidos ainda não têm enforcement completo.

- [ ] Aplicar enforcement pós-resposta que restrinja entidades aos tipos de `docs/ONTOLOGY.md` §2 — o prompt está alinhado, mas a resposta ainda não é validada contra `CANONICAL_ENTITY_TYPES`
- [ ] Aplicar enforcement pós-resposta que restrinja relações aos tipos de `docs/ONTOLOGY.md` §4 — a resposta ainda não é validada contra `CANONICAL_RELATION_TYPES`
- [x] Gravar entidades/relações no Neo4j como nós e arestas reais — `EnrichmentEngine._persist_to_neo4j` grava via `MERGE`, dentro de transação explícita (`tx.commit()`/`tx.rollback()`)
- [x] Sempre gravar `confidence` e distinguir observação de inferência — `confidence` e `is_inference` gravados por item; itens com `confidence < 0.5` são descartados antes da gravação

**Jornada de provedores de LLM nesta fase:**

1. **OpenRouter** (modelo Nemotron 3 Ultra 550B, free tier) — relatado como primeira tentativa de execução em massa, interrompida pelo limite de ~50 requisições/dia. **Não verificável nos arquivos de código anexados**: nenhum script de execução específico para OpenRouter foi enviado nesta sessão; `src/core/model_provider.py` mantém `https://openrouter.ai/api/v1` apenas como valor *default* de `base_url` em `CloudLLMProvider`, o que é consistente com o relato mas não é, por si só, evidência de execução.
2. **Groq**, múltiplas contas/chaves + threading — **confirmado no código anexado**: `scripts/run_phase3_enrichment.py` lê `LLM_API_KEYS` (plural, separadas por vírgula) do `.env`, usa `base_url` padrão `https://api.groq.com/openai/v1` e `model` padrão `llama-3.1-70b-versatile`, distribui os registros pendentes entre um worker por chave via `threading`, com `time.sleep(21)` entre chamadas por worker e retry de 60s em `RateLimitError`. Relatado como tendo esbarrado no limite diário de tokens (100k TPD) por conta, mesmo com múltiplas contas, e como tendo migrado de `llama-3.1-70b-versatile` para `llama-3.3-70b-versatile` após a descontinuação do primeiro pela Groq — **essa migração de modelo não aparece no código anexado** (o default hardcoded permanece `llama-3.1-70b-versatile`; uma eventual troca real teria ocorrido só via variável de ambiente `LLM_MODEL`, fora do código-fonte).
3. **Google Gemini 1.5 Flash + Batching** (agrupar ~30 registros por requisição) — **decisão tomada; implementação e execução NÃO confirmadas nos arquivos anexados.** Não há, em `src/core/enrichment.py` nem em `scripts/run_phase3_enrichment.py`, nenhuma função de agrupamento de múltiplos registros em uma única chamada, nenhum endpoint Gemini (`generativelanguage.googleapis.com`), nem qualquer outro indício de batching implementado nesta revisão.

**Idempotência da orquestração (confirmada no código):** `scripts/run_phase3_enrichment.py` consulta o Neo4j (`get_processed_record_ids`, via propriedade `n.provenance` em nós `Entity`) antes de montar a fila de pendentes (`get_pending_records`), de forma consistente com a Regra de Incrementalidade (`docs/PARSER_SPECIFICATION.md` §16).

**Critério de saída:** consulta no Neo4j retorna entidades e relações reais extraídas do corpus, com proveniência, nunca nós vazios.

> **Parcial:** existe evidência de integração de um registro, mas não de processamento completo do corpus. O alinhamento do prompt não substitui enforcement pós-resposta. Essas pendências permanecem no horizonte da Fase 3 sem tornar Enrichment gate do próximo MVP.

---

## FASE 4 — Motor de Evidências (antes ausente do roadmap original)

- [ ] Implementar `Evidence` (Blueprint §11.5) em `src/core/evidence_engine.py`
- [ ] Implementar função que recebe uma pergunta e retorna `List[Evidence]` pontuado
- [ ] Cruzar dados de múltiplas fontes para a mesma pergunta
- [ ] Rejeitar evidência fraca/insuficiente explicitamente
- [ ] Toda evidência retornada referencia `CoreRecord.id`

**Critério de saída:** uma pergunta gera uma lista de evidências rastreáveis, com pontuação, antes de qualquer hipótese ser formulada.

> Nota (2026-07-17): esta fase também é o local previsto para tratar a duplicação de arestas de `Event` gerada pela Fase 2 (ver nota técnica em `docs/GOVERNANCE_LOG.md`, 2026-07-17) e, potencialmente, para revisitar o critério de fusão do Motor de Consolidação (score de confiança, caminhos `separate`/`quarantine`) caso entidades homônimas distintas sejam identificadas no corpus real.

---

## FASE 5 — Motor Temporal e Motor Semântico (em paralelo)

**Temporal:**
- [ ] Normalizar todos os timestamps para UTC com timezone explícita
- [ ] Confirmar uso do índice `idx_core_records_timestamp`
- [ ] Reconstrução de períodos/fases a partir de densidade de eventos (nunca armazenar "timeline" como estado)

> Nota (2026-07-16): o primeiro item acima já está **parcialmente antecipado** pela correção do bug de timestamp no `chatgpt_parser.py` (Fase 1) — os timestamps das duas fontes já ingeridas estão corretamente normalizados em UTC. O Motor Temporal como módulo formal (reconstrução de período por densidade, confirmação de plano de consulta do índice) continua não implementado.

**Semântico:**
- [x] Criar infraestrutura derivada versionada de embeddings em PostgreSQL (`embedding_specs` e `core_record_embeddings`, Flyway V3), regenerável e separada do Core canônico; nenhuma spec ou vetor real foi inserido
- [x] Implementar o encoder local mínimo, adquirir a baseline versionada e construir/validar sua `embedding_spec` em PostgreSQL descartável; nenhuma spec ou vetor foi inserido no PostgreSQL canônico
- [x] Registrar a primeira `embedding_spec` no PostgreSQL canônico sob gate próprio — `G-MVP-SEMANTIC-01C` persistiu 1 spec e 59 chunks para uma amostra bounded/determinística de 32 CoreRecords, com rollback, idempotência e concorrência validados
- [x] Implementar a primitive read-only `SemanticRecordReader` — query embedding local compatível → pgvector cosine exact com spec canônica explícita → metadata de chunk → `CoreRecord` factual validado; ordenação determinística e sessão PostgreSQL read-only demonstradas, sem ser Query Engine completo
- [x] Gerar embeddings para `content.normalized_text` de cada `CoreRecord` elegível — `G-MVP-SEMANTIC-01D` cobriu 7.982 CoreRecords elegíveis, com 24.131 chunks; 2 CoreRecords com `normalized_text` vazio permanecem legitimamente fora do target
- [ ] Criar índice vetorial (`ivfflat` ou `hnsw`) — deferred / not justified at current scale; reabrir somente diante de crescimento real do corpus/workload ou gargalo exact mensurável
- [x] Implementar busca híbrida (full-text + vetorial) — `HybridRecordReader` (RRF `k=60`, `semantic_weight=1.0`, `lexical_weight=1.2`, P@5 global `73.15%` vs. `42.05%` baseline) + projeção derivada FTS/GIN (`Flyway V5`, p50 `71.47 ms`)
- [x] Avaliar qualidade real da recuperação semântica em cobertura completa — `G-MVP-SEMANTIC-QUALITY-01 = CLOSED / ACCEPTED` (`555` temas automáticos, `610` queries locais read-only, `Recall@5 = 90.0%`, `MRR = 0.8483`, `p50 = 100.81 ms`; evidência arquivada em `docs/evidence/quality_01/RELATORIO_FINAL_QUALITY_01.md`)

**Critério de saída:** consultas por tempo e por significado funcionam de forma independente e combinável.

---

## FASE 6 — Serviços Centrais: Query Engine (orquestrador, não motor)

> **Estado atual:** `src/query/core_record_reader.py` fornece um read path factual PostgreSQL-only por `id`, `source_id`, intervalo temporal e substring textual literal em `content.normalized_text`, validado operacionalmente para a consulta auditável mínima do MVP. Não implementa nem substitui o Query Engine desta fase.

- [ ] Implementar `QueryEngine` em `src/query/` com métodos: `by_entity`, `by_time`, `by_relation`, `semantic_search`
- [x] Query Engine nunca inventa dados
- [x] Formato de resposta em 3 camadas: Factual / Structural / Derived
- [ ] Se a query não retornar `CoreRecords` suficientes: responder "Ausência de evidência no Core para esta consulta"

**Critério de saída:** uma única chamada combina dados relacionais, grafo e busca semântica, respondendo nas 3 camadas.

---

## FASE 7 — Motor de Hipóteses

Esta fase permanece no horizonte de longo prazo; o Motor de Hipóteses não é gate do próximo MVP.

> **Nota de arquitetura (2026-07-16 — Plano Misto):** a geração assistida por LLM nesta fase passa a usar API Cloud (free tier) via `src/core/model_provider.py`. A revisão humana obrigatória antes de aceitar qualquer `Hypothesis` (checklist de `docs/HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md`) permanece **inalterada e reforçada**: além da nuance metodológica exigida (rival hypothesis, confidence auditável), a revisão humana passa a ser também o ponto de controle sobre o que de fato foi enviado à API externa.

- [x] Adicionar `Hypothesis`, `RivalHypothesis`, `RevisionEntry` a `src/core/schema_models.py` — contratos existentes
- [ ] Implementar geração assistida por LLM sobre resultados do Motor de Evidências + Query Engine
- [ ] Toda hipótese referencia `CoreRecord.id` via `Evidence.core_record_id`
- [ ] **Nunca** permitir hipótese sem `rival_hypothesis` preenchido
- [ ] Hipóteses sobre estado emocional/traço/causalidade simples marcadas `overinterpretation_risk: medium`/`high` por padrão

**Critério de saída:** uma pergunta interpretativa retorna hipótese + rival + confiança + fontes, nunca uma afirmação categórica.

---

## FASE 8 — Product Engine + Integração Obsidian

Esta fase e o catálogo de produtos permanecem no horizonte de longo prazo; produtos não são gates do próximo MVP.

- [ ] Implementar pipeline conforme `docs/PRODUCT_GENERATION_ENGINE.md` §3 em `src/products/`
- [ ] Criar os primeiros `ProductTemplate` YAML: `atlas_v1`, `dossie_tematico_v1`, `timeline_v1`, `matriz_padroes_v1`, `mapa_autorregulacao_v1`
- [ ] Cada template deve emitir **frontmatter YAML** (`confidence_score`, `overinterpretation_risk`, `hypothesis_id`, `generated_at`) para permitir consulta via Dataview no Obsidian
- [ ] Criar pasta `products/` dentro do vault Obsidian (`ALC 2.0/products/atlas`, `/dossies`, `/timelines`)
- [ ] Instalar plugin **Dataview** no Obsidian
- [ ] Instalar plugin **Local REST API** no Obsidian e configurar o Product Engine para escrever direto na pasta `products/` via essa API
- [ ] Nenhum produto gerado é salvo como estado canônico fora dessa pasta regenerável

**Critério de saída:** qualquer produto do ALC 1.x pode ser reproduzido via comando e aparece automaticamente navegável/consultável no Obsidian.

---

## Ingestão contínua de fontes (comportamento permanente, não fase final)

- [ ] Priorizar Daylio (ingestão histórica concluída; locator `raw/daylio/daylio_export_2026_07_02.csv` atualmente ausente do checkout principal) e ChatGPT antes de Keep/WhatsApp/Facebook/Diários OCR (raw ainda vazio nessas pastas)
- [ ] Avaliar cada RIS/Matriz antigo do legado: promover apenas dados estruturados para o Core via parser dedicado
- [ ] Não importar documentos narrativos do legado como corpus — só como referência metodológica
- [ ] Registrar decisão de cada fonte em `docs/CORPUS_INGESTION_STATUS.md`: `converges_to_alc20_core` / `bridge_document` / `legacy_or_ephemeral`

**Marco inicial:** pelo menos 3 fontes reais ingeridas via pipeline padrão (Daylio, ChatGPT, e uma terceira).

Este marco permanece como planejamento de ingestão contínua e não é condição automática do próximo MVP.

> Status em 2026-07-16: **2/3 cumprido** (Daylio, ChatGPT). Terceira fonte ainda pendente — candidatas priorizadas em `docs/CORPUS_INGESTION_STATUS.md`: Google Keep ou WhatsApp (Relacionamento), ambas prioridade Alta, raw ainda não staged em `raw/`.

---

## Checklist de Convergência Final

- [ ] O novo código respeita os Princípios Fundamentais (Blueprint §5)?
- [ ] Toda entidade/relação/evento usa tipos de `docs/ONTOLOGY.md`?
- [ ] Toda hipótese gerada tem `rival_hypothesis` preenchido?
- [ ] Nenhum produto foi salvo como arquivo permanente fora do padrão "gerado sob demanda" / pasta `products/`?
- [ ] `docs/GOVERNANCE_LOG.md` foi atualizado com a decisão desta fase?
- [ ] `docs/CORPUS_INGESTION_STATUS.md` reflete o estado real?

---

## Uso do Continue por Fase

| Fase | Papel do Continue | Autonomia |
|---|---|---|
| -1–1 | Scaffolding, limpeza, `BaseParser`, testes | Baixa |
| 2–4 | Implementação de módulos bem especificados | Média |
| 5–6 | Queries, integração de APIs, busca híbrida | Média |
| 7–8 | Apoio à estrutura de `Hypothesis` e templates — **nunca decisão de conteúdo interpretativo** | Baixa (revisão humana obrigatória) |
| Contínua | Scripts de ingestão de novas fontes, sempre com revisão humana antes de rodar contra dados reais | Baixa |

**Prompt sugerido para abrir sessão no Continue** (também vive em `.continue/rules/01-alc-architecture.md`, carregado automaticamente):

```text
Estou implementando o ALC 2.0 seguindo BLUEPRINT.md e ROADMAP.md deste repositório.
Antes de escrever qualquer código, confirme:
1. Qual fase do ROADMAP.md estamos implementando agora.
2. Se algum arquivo já existente no repo cobre parte dessa fase (ver BLUEPRINT.md
   Seção 17 — Tabela de Convergência) — se sim, editar/estender, nunca recriar do zero.
3. Se a mudança respeita os Princípios Fundamentais da Seção 5 do BLUEPRINT.md.
Nunca escreva dados de raw/ para fora da máquina local. Nunca sugira commitar
.env ou raw/ no Git.
Não avance para a próxima fase sem eu confirmar que o critério de saída da fase
atual foi cumprido.
```

> **Atualização de roster de modelos (2026-07-19):** chat/edição/agente do Continue passam a usar, via OpenRouter free tier: `tencent/hy3:free` (262K ctx, uso geral), `poolside/laguna-xs-2.1:free` (262K ctx, foco em código), `cohere/north-mini-code:free` (256K ctx, MoE 30B/3B ativo, otimizado para codificação agêntica/terminal) e `nvidia/nemotron-3-ultra-550b-a55b:free` (1M ctx, maior modelo Nemotron 3, melhor para raciocínio/planejamento de longo alcance) — substituindo `qwen3:7b-instruct-q4_K_M` local nessas três funções (ver nota do Plano Misto acima). Autocomplete permanece `qwen2.5-coder:1.5b` local. Atribuição recomendada por tipo de tarefa: North Mini Code ou Laguna XS 2.1 + modo Agent para edições diretas em arquivos de código existentes; Nemotron 3 Ultra + modo Plan para desenho arquitetural antes de qualquer edição; Nemotron 3 Ultra + modo Agent para sincronização final de documentação (maior janela de contexto). **Atenção**: as 4 entradas cloud compartilham a mesma API key da OpenRouter, sujeita a um limite de conta (não por modelo) de 50 requisições/dia (1000/dia com US$10 em créditos, não expira) e 20/minuto fixo — modo Agent consome uma requisição por chamada de ferramenta e pode esgotar a cota rapidamente em uma única sessão longa.

### Atualização de Execução (2026-12-03)
* [x] **P08 (Google Keep — Onda 1): CONCLUÍDO** — 2.876 registros ingeridos no Core (`10.860` total), FTS V5, backfill semântico compatível (`6b270b5f...`), projeção `CoreRecord` no Neo4j (`10.862` total) e promoção para `stable` em `docs/CORPUS_INGESTION_STATUS.md`. Próxima etapa: **P09 (Onda 2 em curso — `idailydiary` `stable` com 338 registros em 2026-12-03; próximas fontes: WhatsApp, Messenger, poemas, Outras IAs) (Onda 2 de Ingestão Multifonte)**.
