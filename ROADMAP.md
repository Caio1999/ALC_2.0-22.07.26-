# ROADMAP.md — ALC 2.0

> Companion de `BLUEPRINT.md` (v2.2). Este roadmap assume que o Blueprint é a fonte de verdade arquitetural; nenhuma fase aqui pode contradizer uma decisão lá registrada. Se isso acontecer, o Blueprint vence e este arquivo deve ser corrigido.
> **Auditoria de estrutura real:** 2026-07-07, a partir da árvore completa do repositório (`snapshot/01-tree.md` / `estrutura.txt`).
> **Auditoria de convergência entre documentos:** 2026-07-08 — corrigidas divergências entre `PARSER_SPECIFICATION.md`/`ONTOLOGY.md` (tipos de relação), ausência de busca semântica em `QUERY_ENGINE_SPECIFICATION.md`, taxonomia incompleta em `PRODUCT_LAYER_SPECIFICATION.md`, e escopo de `SECURITY_AND_API_SPECIFICATION.md`/`FRONTEND___UI_SPECIFICATION.md` marcado como futuro/opcional. Ver `docs/GOVERNANCE_LOG.md` para o detalhamento entrada a entrada.
> **Atualização de execução:** 2026-07-16 — Fase 0 e Fase 1 concluídas e validadas ponta a ponta com duas fontes reais (Daylio + ChatGPT); bug de determinismo de timestamp corrigido no parser do ChatGPT; decisão arquitetural do "Plano Misto" de LLM registrada (ver Nota abaixo e Fases 3/7). Ver `docs/GOVERNANCE_LOG.md` (entradas de 2026-07-16) para o detalhamento técnico completo.
> **Atualização de execução:** 2026-07-17 — Fase 2 (Motor de Consolidação) concluída e validada contra o Neo4j real: `src/core/consolidation.py` fundiu 29.281 entidades duplicadas via `apoc.refactor.mergeNodes`, reduzindo os nós `Entity` de 19.154 para 2.229 (nós `CoreRecord` mantidos intactos em 7.986). Primeiro passo da Fase 3 dado: `src/core/model_provider.py` escafoldado (interface `BaseLLMProvider` + placeholder `CloudLLMProvider`). Ver `docs/GOVERNANCE_LOG.md` (entradas de 2026-07-17), incluindo uma nota de acurácia registrada sobre o critério de fusão realmente implementado.
> **Atualização de execução:** 2026-07-18 — Fase 3 (Motor de Enriquecimento): `src/core/model_provider.py` (chamada HTTP real, deixou de ser placeholder) e `src/core/enrichment.py` (`EnrichmentEngine`) implementados por completo, com confidence/`evidence_text`/`is_inference` por item e transação Neo4j com rollback; testes unitários (`tests/test_enrichment.py`) e um teste de integração real de 1 registro (`scripts/test_phase3_integration.py`) validados. Orquestrador de execução em massa `scripts/run_phase3_enrichment.py` criado; jornada de provedores relatada — OpenRouter (limite ~50 req/dia) → Groq (confirmado no código: múltiplas chaves `LLM_API_KEYS`, threading; limite de 100k TPD por conta) → decisão por Google Gemini 1.5 Flash + Batching, **ainda não confirmada nos arquivos de código anexados nesta revisão**. Execução em massa contra o corpus completo (~7.984 registros) **não confirmada**. **Divergência crítica identificada e não corrigida:** a taxonomia de tipos de entidade/relação usada em `src/core/enrichment.py` diverge substancialmente de `docs/ONTOLOGY.md` §2/§4. Ver `docs/GOVERNANCE_LOG.md` (2026-07-18) para o detalhamento completo.

> **Atualização de execução:** 2026-07-19 — a divergência de taxonomia acima foi **resolvida ao nível de especificação**: `docs/ONTOLOGY.md` ganhou §6 (Convenção de Aplicação), mapeando todo o conteúdo que a taxonomia divergente tentava capturar para `CONCEPT`(`domain`)/evento `TRANSFORMATION`/atributo de `OBSERVATION`/objeto `Hypothesis` — sem adicionar nenhum tipo novo a §2/§4, e proibindo explicitamente `HYPOTHESIS_ENTITY`/`EVIDENCE_ENTITY`. A **correção do código** de `src/core/enrichment.py` para respeitar essa convenção continua pendente (os dois itens de checklist abaixo permanecem não marcados). Confirmado também: o projeto DPC é tratado como abandonado — o escopo de padrões emocionais/comportamentais do ALC 2.0 é definido apenas pelo `README.md` ("Objetivos Expandidos"/"10 Eixos") e por `BLUEPRINT.md` §19.1, sem ontologia própria do DPC. Ver `docs/GOVERNANCE_LOG.md` (2026-07-19).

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
**Status real: 100% concluída e validada com dados reais.**

- [x] Docker: Postgres + pgvector rodando, saudável (`infra/docker-compose.yml`)
- [x] Docker: Neo4j rodando, autenticado, com plugin APOC (`infra/docker-compose.yml`)
- [x] Schema Pydantic (`CoreRecord`, `Entity`, `Event`, `Relation`, `Provenance`) validado (`src/core/schema_models.py`)
- [x] Tabela `core_records` criada com triggers append-only (`infra/init/postgres_init.sql`)
- [x] **Estrutura `src/core/` já existe** (gap fechado — antes constava como pendência)
- [x] **Ontologia oficial definida** (`docs/ONTOLOGY.md`)
- [x] Pastas `src/parser/`, `src/products/`, `src/query/` já escafoldadas (vazias, aguardando Fases 1/6/8)
- [x] `raw/` já criado com subpastas por fonte; `raw/daylio/` e `raw/openai_exports/` já têm dados reais
- [x] **Corrigir divergência de ontologia**: `docs/DATA_DICTIONARY.md` reduzido a índice-ponteiro para `docs/ONTOLOGY.md` — **arquivo corrigido entregue na revisão de 2026-07-08, só copiar por cima do atual**
- [x] Adicionar contratos `Evidence`, `RivalHypothesis`, `RevisionEntry` e `Hypothesis` a `src/core/schema_models.py` (Blueprint §11.5–11.6) — **entregue em 2026-07-08**, junto com `tests/test_schema.py` cobrindo a regra dura de `rival_hypothesis` obrigatório
- [x] Mover `scripts/test_schema.py` para `tests/test_schema.py`, reescrito com `assert` reais — **entregue em 2026-07-08**
- [x] Parser Daylio mínimo em `src/parser/daylio_parser.py`, já implementando a interface `BaseParser` (não criar solto, migrar depois é retrabalho)
- [x] Persistência dupla Postgres + Neo4j com rollback (`docs/PARSER_SPECIFICATION.md` §19)
- [x] Checkpoint: mesmos 5 registros nos dois bancos, a partir de `raw/daylio/daylio_export_2026_07_02.csv` — **Checkpoint cumprido em 16/07/2026: 1806 registros no Postgres, 1808 nós CoreRecord e 6798 nós Entity no Neo4j.**
- [x] Constraint `UNIQUE (source_id)` adicionada à tabela `core_records` (`infra/init/postgres_init.sql`) — necessária para que o `ON CONFLICT` de `src/core/db_persister.py` funcione corretamente na deduplicação por `source_id`
- [x] Atualizar `docs/CORPUS_INGESTION_STATUS.md`: Daylio de `not_started` para `stable` — refletido no arquivo em 2026-07-16
- [x] Configurar `.continue/config.yaml` e `.continue/rules/01-alc-architecture.md` — **entregues em 2026-07-08** (antes só referenciados, nunca criados de fato)

**Critério de saída:** pipeline ponta a ponta rodando com dados reais do Daylio, ontologia unificada em um único documento, `Evidence`/`Hypothesis` existindo como contratos Pydantic, e o Continue já configurado para carregar as regras do projeto automaticamente.

> ✅ **Cumprido — confirmado e reforçado em 2026-07-16.** O checkpoint original de 16/07 (1806/1808 registros, só Daylio) foi reconfirmado nesta sessão ao receber uma segunda fonte estruturalmente diferente (ChatGPT, JSON aninhado em ZIP) sem exigir nenhuma mudança na infraestrutura de Fase 0 — evidência de que a arquitetura é de fato estável a novas fontes (Princípio 4 do Blueprint), não apenas no papel.

---

## FASE 1 — Motor de Ingestão generalizado

**Status: Concluída.**

> **Nota de arquitetura (2026-07-16):** qualquer uso futuro de LLM dentro de um parser (hoje não há) segue o Plano Misto — ver nota nas Regras Iniciais. O parser em si continua proibido de usar LLM ou `datetime.now()` para `source_id`/timestamp (Regra do Determinismo em Parsers).

- [x] Criar interface abstrata `BaseParser` em `src/parser/base.py` — todo parser implementa `parse(path: str) -> List[CoreRecord]`
- [x] Adaptar `src/parser/daylio_parser.py` (criado na Fase 0) para essa interface, se ainda não estiver
- [x] Implementar detecção de duplicatas (hash de conteúdo + `source_id` via `ON CONFLICT`)
- [x] Implementar versionamento append-only real (`previous_version_id` preenchido corretamente em atualizações)
- [x] Adicionar 2ª fonte real: **ChatGPT (OpenAI export)** — raw já presente em `raw/openai_exports/TecnoResgate99-OpenAI-export.zip`, prioridade Alta em `docs/CORPUS_INGESTION_STATUS.md`. **Concluído em 2026-07-16:** 6178 registros ingeridos após (a) correção do bug de timestamp (Unix epoch → UTC, ver `docs/PARSER_SPECIFICATION.md` §20) e (b) formalização do tratamento nativo de ZIPs aninhados com múltiplos `conversations-*.json`.
- [x] Testes automatizados de ingestão em `tests/` (`pytest` rodando verde)
- [x] Atualizar `docs/CORPUS_INGESTION_STATUS.md`: ChatGPT → `parser_dev` — refletido no arquivo em 2026-07-16
- [x] Atualizar `docs/CORPUS_INGESTION_STATUS.md`: ChatGPT → `ingesting` (quando a ingestão real começar) — **cumprido de forma indireta**: a ingestão real começou e terminou dentro da mesma sessão (2026-07-16), então o status avançou diretamente de `parser_dev` para `stable` sem permanecer documentado em `ingesting` como estado intermediário separado. Ver `docs/CORPUS_INGESTION_STATUS.md`.

**Critério de saída:** duas fontes diferentes ingeridas sem código duplicado entre parsers.

> ✅ **Cumprido em 2026-07-16.** Daylio (1806 registros Postgres / 1808 CoreRecord Neo4j) e ChatGPT (6178 registros Postgres / 6178 CoreRecord Neo4j) ingeridos pela mesma interface `BaseParser`, sem duplicação de lógica de persistência, deduplicação ou proveniência entre os dois parsers. **Total agregado do Core após esta sessão: 7984 registros no PostgreSQL; 7986 CoreRecords, 19154 Entities e 6178 Events no Neo4j** (ver `docs/CORPUS_INGESTION_STATUS.md` para o detalhamento).

---

## FASE 2 — Motor de Consolidação (módulo próprio — antes só implícito)

**Status: Concluída.**

- [x] Criar `src/core/consolidation.py`, implementando explicitamente `docs/CORE_ENGINE_SPECIFICATION.md` §5: detecção de entidade similar → comparação (nome, aliases, contexto, embeddings opcional) → similaridade → decisão (`merge` / `separate` / `quarantine`) — **nota de acurácia:** a implementação entregue cobre apenas o caminho `merge`, via `apoc.refactor.mergeNodes` sobre grupos de `toLower(name)` + `type` idênticos. Os caminhos `separate` (não fundir) e `quarantine` (sinalizar para revisão humana), bem como a comparação por aliases/contexto/embeddings descrita na especificação original, **não foram implementados** nesta versão — todo par com nome normalizado e tipo idênticos é fundido incondicionalmente. Ver nota equivalente em `docs/GOVERNANCE_LOG.md` (2026-07-17).
- [x] Nunca fundir automaticamente com `confidence < 0.85` — **nota de acurácia:** a implementação real não calcula um score de confiança explícito; o critério de fusão é binário (correspondência exata de nome normalizado + tipo, sem essa correspondência não há fusão). Isso não é equivalente a um threshold de confiança configurável, e o risco prático é que entidades homônimas mas semanticamente distintas (ex.: duas pessoas diferentes com o mesmo nome e mesmo tipo `PERSON`) seriam fundidas sem distinção. Registrado como risco aberto, não mitigado nesta revisão.
- [x] Nunca apagar entidades — merges rastreáveis via nova `Relation`, nunca deleção — cumprido: `apoc.refactor.mergeNodes` com `mergeRels: true` preserva todos os relacionamentos no nó canônico, nenhuma entidade é deletada (apenas fundida)
- [x] Teste de determinismo: mesma entidade citada em 2 fontes diferentes (ex.: "ChatGPT" citado no Daylio e nos exports OpenAI) gera 1 nó no Neo4j, não 2 — validado de forma agregada pela execução real (29.281 fusões confirmadas), não por um teste unitário isolado de par único; ver `docs/GOVERNANCE_LOG.md` (2026-07-17)

**Critério de saída:** entidades repetidas entre fontes não duplicam nós no grafo; teste de determinismo passa de forma reproduzível.

> ✅ **Cumprido em 2026-07-17**, com ressalva registrada acima. `src/core/consolidation.py` implementado e executado contra o Neo4j real via `apoc.refactor.mergeNodes` (`{properties: 'discard', mergeRels: true}`): **29.281 entidades duplicadas fundidas**, reduzindo os nós `Entity` de **19.154 para 2.229** nós canônicos. Nós `CoreRecord` permaneceram intactos em **7.986**. Nós `Event` subiram de **6.178 para 12.356** — efeito colateral conhecido do `mergeRels: true` (relações de evento duplicadas ao serem transferidas para o nó canônico), a ser tratado na Fase 4 (Motor de Evidências) ou via query de limpeza dedicada. O critério de fusão efetivamente implementado (correspondência exata de nome+tipo, sem score de confiança nem caminhos `separate`/`quarantine`) é mais simples do que o especificado originalmente nesta fase — ver notas de acurácia acima e `docs/GOVERNANCE_LOG.md` (2026-07-17).

**Próxima fase:** Fase 3 (Motor de Enriquecimento) — primeiro passo já dado nesta sessão: `src/core/model_provider.py` escafoldado com a interface abstrata `BaseLLMProvider` e a implementação placeholder `CloudLLMProvider` (chamada HTTP real ainda não implementada, `NotImplementedError` proposital).

---

## FASE 3 — Motor de Enriquecimento (extração de entidades e relações)

**Status: Em execução — arquitetura, persistência transacional e testes implementados e validados; execução em massa contra o corpus real (~7.984 registros do Postgres) não confirmada nesta revisão.**

> **Nota de arquitetura (2026-07-16 — Plano Misto):** a extração assistida por LLM generativa nesta fase passa a ser feita via API Cloud (free tier), através de `src/core/model_provider.py`, e não mais via modelo local Ollama em runtime — inviabilizado pela RAM compartilhada com Postgres+Neo4j. Ver `README.md` §Hardware e escolha de modelos.

> **Atualização de execução (2026-07-18):** `src/core/model_provider.py` deixou de ser placeholder — `CloudLLMProvider` executa a chamada HTTP real via SDK `openai` (compatível com qualquer endpoint estilo OpenAI/OpenRouter/Groq/Gemini), com `temperature=0.0` para determinismo na extração e suporte a `response_format="json"`. `src/core/enrichment.py` (`EnrichmentEngine`) foi implementado por completo: prompt estruturado de extração, descarte de itens com `confidence < 0.5` (`docs/PARSER_SPECIFICATION.md` §13), gravação de `evidence_text`/`is_inference` por item, e transação explícita no Neo4j com `commit`/`rollback` (`docs/PARSER_SPECIFICATION.md` §19). Testes unitários (`tests/test_enrichment.py`, mockando provider e sessão Neo4j) e um teste de integração real contra um único registro no Neo4j local (`scripts/test_phase3_integration.py`) foram criados e validados nesta sessão.
>
> **Divergência crítica encontrada e NÃO corrigida:** o `ENRICHMENT_SYSTEM_PROMPT` em `src/core/enrichment.py` define sua própria taxonomia de tipos de entidade e relação, divergente de `docs/ONTOLOGY.md` §2/§4 — inclui dezenas de tipos ausentes da Ontologia (ex.: `HEALTH_CONDITION`, `SYMPTOM`, `SHADOW`, `ARCHETYPE`, `TRAUMA`, `HEALS`, `WOUNDS`, `TRANSCENDS`) e omite tipos oficiais (`HARDWARE_COMPONENT`, `PLACE`, `OBJECT`). Isso repete, em uma nova camada, o mesmo padrão de "segunda fonte de verdade divergente" já corrigido em `ONTOLOGY.md`/`PARSER_SPECIFICATION.md` em 2026-07-08. Por esse motivo os dois itens de checklist abaixo permanecem **não marcados**, mesmo com a extração em si implementada e funcional. Ver `docs/GOVERNANCE_LOG.md` (2026-07-18).

- [ ] Implementar extração de entidades restrita aos tipos de `docs/ONTOLOGY.md` §2 — **implementado, porém não restrito**: `src/core/enrichment.py` extrai com uma taxonomia própria, divergente da Ontologia (ver nota acima)
- [ ] Implementar extração de relações restrita aos tipos de `docs/ONTOLOGY.md` §4 — mesma ressalva, aplicada a relações
- [x] Gravar entidades/relações no Neo4j como nós e arestas reais — `EnrichmentEngine._persist_to_neo4j` grava via `MERGE`, dentro de transação explícita (`tx.commit()`/`tx.rollback()`)
- [x] Sempre gravar `confidence` e distinguir observação de inferência — `confidence` e `is_inference` gravados por item; itens com `confidence < 0.5` são descartados antes da gravação

**Jornada de provedores de LLM nesta fase:**

1. **OpenRouter** (modelo Nemotron 3 Ultra 550B, free tier) — relatado como primeira tentativa de execução em massa, interrompida pelo limite de ~50 requisições/dia. **Não verificável nos arquivos de código anexados**: nenhum script de execução específico para OpenRouter foi enviado nesta sessão; `src/core/model_provider.py` mantém `https://openrouter.ai/api/v1` apenas como valor *default* de `base_url` em `CloudLLMProvider`, o que é consistente com o relato mas não é, por si só, evidência de execução.
2. **Groq**, múltiplas contas/chaves + threading — **confirmado no código anexado**: `scripts/run_phase3_enrichment.py` lê `LLM_API_KEYS` (plural, separadas por vírgula) do `.env`, usa `base_url` padrão `https://api.groq.com/openai/v1` e `model` padrão `llama-3.1-70b-versatile`, distribui os registros pendentes entre um worker por chave via `threading`, com `time.sleep(21)` entre chamadas por worker e retry de 60s em `RateLimitError`. Relatado como tendo esbarrado no limite diário de tokens (100k TPD) por conta, mesmo com múltiplas contas, e como tendo migrado de `llama-3.1-70b-versatile` para `llama-3.3-70b-versatile` após a descontinuação do primeiro pela Groq — **essa migração de modelo não aparece no código anexado** (o default hardcoded permanece `llama-3.1-70b-versatile`; uma eventual troca real teria ocorrido só via variável de ambiente `LLM_MODEL`, fora do código-fonte).
3. **Google Gemini 1.5 Flash + Batching** (agrupar ~30 registros por requisição) — **decisão tomada; implementação e execução NÃO confirmadas nos arquivos anexados.** Não há, em `src/core/enrichment.py` nem em `scripts/run_phase3_enrichment.py`, nenhuma função de agrupamento de múltiplos registros em uma única chamada, nenhum endpoint Gemini (`generativelanguage.googleapis.com`), nem qualquer outro indício de batching implementado nesta revisão.

**Idempotência da orquestração (confirmada no código):** `scripts/run_phase3_enrichment.py` consulta o Neo4j (`get_processed_record_ids`, via propriedade `n.provenance` em nós `Entity`) antes de montar a fila de pendentes (`get_pending_records`), de forma consistente com a Regra de Incrementalidade (`docs/PARSER_SPECIFICATION.md` §16).

**Critério de saída:** consulta no Neo4j retorna entidades e relações reais extraídas do corpus, com proveniência, nunca nós vazios.

> ⚠️ **Parcialmente cumprido em 2026-07-18.** O critério técnico já é satisfeito para o registro de teste de integração (`test-integration-001`) e, presumivelmente, para os registros processados durante as execuções via Groq relatadas. **Não confirmado nos arquivos anexados:** que os ~7.984 registros do corpus foram efetivamente processados em sua totalidade, contra qualquer um dos três provedores. Enquanto essa confirmação não existir (log de execução, contagem de nós no Neo4j pós-execução, ou documento equivalente), a Fase 3 deve ser tratada como **arquitetura e testes concluídos, execução em massa pendente de confirmação** — nunca como "concluída" ou "validada em massa". A divergência de taxonomia (nota acima) também permanece uma pendência aberta desta fase, independentemente do estado de execução.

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
- [ ] Escolher modelo de embedding leve, compatível com Ryzen 5 5600G / 16GB RAM sem GPU dedicada (priorizar família MiniLM/BGE-small rodando via `sentence-transformers` em CPU, ou via Ollama se preferir um único runtime local)
- [ ] Gerar embeddings para `content.normalized_text` de cada `CoreRecord`
- [ ] Armazenar vetores na coluna `embedding` (pgvector, já prevista)
- [ ] Criar índice vetorial (`ivfflat` ou `hnsw`)
- [ ] Implementar busca híbrida (full-text + vetorial)

**Critério de saída:** consultas por tempo e por significado funcionam de forma independente e combinável.

---

## FASE 6 — Serviços Centrais: Query Engine (orquestrador, não motor)

- [ ] Implementar `QueryEngine` em `src/query/` com métodos: `by_entity`, `by_time`, `by_relation`, `semantic_search`
- [ ] Query Engine nunca inventa dados
- [ ] Formato de resposta em 3 camadas: Factual / Structural / Derived
- [ ] Se a query não retornar `CoreRecords` suficientes: responder "Ausência de evidência no Core para esta consulta"

**Critério de saída:** uma única chamada combina dados relacionais, grafo e busca semântica, respondendo nas 3 camadas.

---

## FASE 7 — Motor de Hipóteses

> **Nota de arquitetura (2026-07-16 — Plano Misto):** a geração assistida por LLM nesta fase passa a usar API Cloud (free tier) via `src/core/model_provider.py`. A revisão humana obrigatória antes de aceitar qualquer `Hypothesis` (checklist de `docs/HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md`) permanece **inalterada e reforçada**: além da nuance metodológica exigida (rival hypothesis, confidence auditável), a revisão humana passa a ser também o ponto de controle sobre o que de fato foi enviado à API externa.

- [ ] Adicionar `Hypothesis`, `RivalHypothesis`, `RevisionEntry` a `src/core/schema_models.py`, se ainda não feito na Fase 0
- [ ] Implementar geração assistida por LLM sobre resultados do Motor de Evidências + Query Engine
- [ ] Toda hipótese referencia `CoreRecord.id` via `Evidence.core_record_id`
- [ ] **Nunca** permitir hipótese sem `rival_hypothesis` preenchido
- [ ] Hipóteses sobre estado emocional/traço/causalidade simples marcadas `overinterpretation_risk: medium`/`high` por padrão

**Critério de saída:** uma pergunta interpretativa retorna hipótese + rival + confiança + fontes, nunca uma afirmação categórica.

---

## FASE 8 — Product Engine + Integração Obsidian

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

- [ ] Priorizar Daylio e ChatGPT (raw já presente) antes de Keep/WhatsApp/Facebook/Diários OCR (raw ainda vazio nessas pastas)
- [ ] Avaliar cada RIS/Matriz antigo do legado: promover apenas dados estruturados para o Core via parser dedicado
- [ ] Não importar documentos narrativos do legado como corpus — só como referência metodológica
- [ ] Registrar decisão de cada fonte em `docs/CORPUS_INGESTION_STATUS.md`: `converges_to_alc20_core` / `bridge_document` / `legacy_or_ephemeral`

**Marco inicial:** pelo menos 3 fontes reais ingeridas via pipeline padrão (Daylio, ChatGPT, e uma terceira).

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
