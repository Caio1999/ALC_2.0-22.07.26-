# BLUEPRINT.md — ALC 2.0 Motor Longitudinal de Conhecimento

> **Versão:** 2.2 (convergência final + estrutura real do repositório) **Status:** Arquitetura Oficial **Tipo:** Documento de Arquitetura Permanente **Escopo:** Especificação arquitetural do ALC 2.0, consolidando ROADMAP.md, os specs existentes em `docs/` e o legado metodológico V8.x.

# 1. Objetivo

O **Arquivo Longitudinal do Caio (ALC 2.0)** transforma um conjunto heterogêneo de registros pessoais em uma **base de conhecimento longitudinal**, auditável, reproduzível e semanticamente consultável, capaz de responder perguntas sobre a história do usuário com rastreabilidade explícita, preservando permanentemente a distinção entre:

- evidência;

- inferência;

- hipótese;

- conhecimento consolidado.

O projeto não existe para produzir documentos. Existe para construir uma infraestrutura de conhecimento capaz de compreender, organizar, relacionar e consultar um corpus longitudinal de forma auditável. Todo produto gerado é consequência dessa infraestrutura, nunca seu estado permanente.

## 1.1 Objetivos Expandidos herdados (V8.1) — mantidos como horizonte

O ALC 2.0 não descarta a ambição do objetivo expandido do legado V8.1; ele apenas muda **como** ela é alcançada (infraestrutura reconsultável em vez de documentos fixos). Os 10 Eixos de Descoberta e os 10 Produtos Finais definidos em `02\\\_ALC\\\_OBJETIVO\\\_FINAL\\\_EXPANDIDO\\\_V8\\\_1\\\_MEMORIA\\\_SEMANTICA.txt` permanecem como horizonte e catálogo de capacidades de longo prazo (ver Seção 19). Não representam dez entregas simultâneas nem gates do próximo MVP: sua validação deve ocorrer incrementalmente por produtos representativos, preservando a possibilidade futura de reproduzir os demais produtos a partir do Core.

# 2. Escopo

O ALC 2.0 é uma infraestrutura pessoal de conhecimento. Permite:

- preservar registros digitais sem perda de informação relevante;

- integrar informações de diferentes fontes (Keep, Daylio, WhatsApp, ChatGPT, Facebook, Diários OCR, etc.);

- reconstruir contexto histórico;

- responder perguntas sobre qualquer período documentado;

- recuperar informações por tempo, tema, entidade ou significado;

- identificar padrões recorrentes;

- formular hipóteses revisáveis, nunca sentenças;

- gerar produtos derivados sob demanda;

- apoiar reflexão e autorregulação baseadas em evidência.

O ALC **não é**: backup, diário, banco de notas, RAG convencional, chatbot, sistema de diagnóstico, relatório psicológico ou oráculo.

# 3. Objetivos Permanentes

| Objetivo | Descrição |
| - | - |
| **3.1 Preservação** | Preservar o patrimônio digital sem perda de informação relevante. |
| **3.2 Organização** | Transformar registros heterogêneos em estruturas coerentes. |
| **3.3 Integração** | Relacionar informações de fontes diferentes num único modelo. |
| **3.4 Consulta** | Permitir consultas rápidas, semânticas e auditáveis. |
| **3.5 Rastreabilidade** | Toda afirmação possui origem identificável. |
| **3.6 Reprodutibilidade** | Todo conhecimento derivado pode ser reconstruído automaticamente. |
| **3.7 Evolução** | Novas fontes são incorporadas sem alterar a arquitetura. |


# 4. Princípios Arquiteturais

## 4.1 O estado canônico não é um documento

Nenhum documento textual representa o estado oficial do sistema. O estado oficial reside exclusivamente no Core. Todo documento produzido é derivado — **incluindo qualquer nota do vault Obsidian** (ver Seção 9.1).

## 4.2 O Core é a única fonte de verdade

Toda informação permanente existe apenas no Core (PostgreSQL + Neo4j). Produtos nunca armazenam estado próprio.

## 4.3 Produtos são reconstruíveis

Atlas, RIS, Matriz, Linha do Tempo, Relatórios, Painéis — todos são visualizações produzidas sob demanda (ver `docs/PRODUCT\\\_GENERATION\\\_ENGINE.md`). Nenhum faz parte do estado permanente.

## 4.4 Separação entre evidência e interpretação

O sistema nunca confunde: fato observado → evidência → inferência → hipótese → conhecimento consolidado. Cada camada tem representação própria (Seção 12).

## 4.5 Não-oracularidade

O sistema nunca afirma além do que suas evidências permitem. Incerteza é sempre preservada explicitamente.

## 4.6 Evolução incremental

A arquitetura cresce continuamente. Adicionar fonte nova nunca exige reconstrução completa do sistema.

## 4.7 Local-first

O corpus pertence ao usuário. A arquitetura assume funcionamento local (Docker/PostgreSQL/Neo4j, `infra/docker-compose.yml`). Serviços externos (LLMs remotas usadas via Continue ou via API) podem existir, mas nunca são dependência estrutural — o Core deve continuar íntegro e consultável mesmo sem internet.

# 5. Princípios Fundamentais (regras de código, não de documento)

## 5.1 Reprodutibilidade

Nenhuma informação derivada pode existir sem poder ser reconstruída automaticamente a partir do Core. Se um artefato exige manutenção manual, ele não pertence ao estado canônico.

## 5.2 Determinismo

A mesma entrada produz a mesma representação canônica. Isso é o que impede uma LLM de gerar "Projeto IA", depois "Projeto Inteligência Artificial", depois "Projeto de IA" para a mesma entidade — a normalização de nomes/aliases deve convergir (Motor de Consolidação, Seção 10.2).

## 5.3 Idempotência

Executar novamente qualquer etapa da ingestão não deve: duplicar registros, perder histórico, alterar versões anteriores ou produzir estados incompatíveis.

## 5.4 Append-only

O histórico nunca é destruído. Correções devem produzir novas versões via `previous\\\_version\\\_id`. Triggers de `UPDATE`/`DELETE` em `core_records` e campos de versionamento oferecem suporte parcial, mas o fluxo real de criação de novas versões ainda não está implementado ponta a ponta.

## 5.5 Proveniência obrigatória

Toda informação armazenada deve indicar: origem, momento, transformação, versão, responsável. A classe `Provenance` e campos correlatos oferecem suporte estrutural parcial; a cobertura automática e ponta a ponta de todas as transformações e decisões ainda está incompleta.

# 6. Camadas da Arquitetura

```
                    Fontes (raw/)    
                       │    
                       ▼    
              Motor de Ingestão (src/parser/)    
                       │    
                       ▼    
            Motor de Consolidação (src/core/consolidation.py)    
                       │    
                       ▼    
           Motor de Enriquecimento    
                       │    
                       ▼    
              ┌────────────────┐    
              │      CORE      │   (PostgreSQL + Neo4j — dados/conhecimento)    
              └────────────────┘    
                       │    
                       ▼    
              ┌────────────────┐    
              │ INFRAESTRUTURA │   (embeddings, índices, cache, materialized views)    
              └────────────────┘    
                       │    
                       ▼    
             Motor de Evidências    
                  │        │    
                  ▼        ▼    
         Motor Temporal  Motor Semântico    
                  └───┬────┘    
                      ▼    
     Serviços Centrais — Query Engine (src/query/)    
                      │    
                      ▼    
             Motor de Hipóteses    
                      │    
                      ▼    
          Product Engine (src/products/)    
                      │    
                      ▼    
     Atlas • RIS • Dossiês • Timeline • Painéis • API    
                      │    
                      ▼    
        Vault Obsidian (visualização local, não-canônica)
```

Cada camada conhece apenas a camada imediatamente inferior. Core e Infraestrutura são camadas logicamente distintas, mesmo que fisicamente coexistam na mesma instância PostgreSQL. A coluna histórica `core_records.embedding VECTOR(1536)` de V1 permanece intocada; a infraestrutura operacional de embeddings derivadas passa a usar as tabelas separadas `embedding_specs` e `core_record_embeddings` da V3.

# 7. Estado Canônico (Core)

| Elemento | Onde já está especificado/implementado |
| - | - |
| **7.1 Corpus normalizado** | `docs/PARSER\\\_SPECIFICATION.md` §6 |
| **7.2 Metadados** | `content` em `CoreRecord` (`src/core/schema\\\_models.py`) |
| **7.3 Entidades** | `docs/ONTOLOGY.md` §2 |
| **7.4 Relações** | `docs/ONTOLOGY.md` §4 |
| **7.5 Eventos** | `docs/ONTOLOGY.md` §3 |
| **7.6 Ontologia** | `docs/ONTOLOGY.md` (fonte única — ver correção na Seção 13) |
| **7.7 Proveniência** | `Provenance` em `src/core/schema\\\_models.py` |
| **7.8 Versionamento** | `previous\\\_version\\\_id` + triggers Postgres |
| **7.9 Scores de confiança** | `confidence` em `CoreRecord`/`Entity`/`Event`/`Relation` |
| **7.10 Inferências persistidas** | Apenas `Hypothesis.status == "revised"` (aprovada) integra o Core permanentemente |


**A Linha do Tempo nunca é armazenada.** É sempre: `query temporal + agregação de eventos + ordenamento`.

# 8. Infraestrutura (camada separada do Core)

- **Embeddings** — infraestrutura derivada em `embedding_specs` (configuração/modelo/runtime imutáveis e identificados) e `core_record_embeddings` (vetores `VECTOR` sem dimensão fixa por CoreRecord/spec/chunk), criada em `infra/migrations/V3__add_derived_embedding_infrastructure.sql`. A coluna histórica `core_records.embedding VECTOR(1536)` permanece sem uso operacional e sem alteração. V3 não cadastra spec nem vetor por si só. `G-MVP-SEMANTIC-01B` provou sinteticamente o encoder local mínimo e a baseline reproduzível; `G-MVP-SEMANTIC-01C` permanece como registro histórico do piloto real bounded de 1 spec, 59 embeddings/chunks e 32 CoreRecords. `src/query/semantic_record_reader.py` é a primitive read-only validada operacionalmente: gera query embedding pelo encoder local compatível, faz busca pgvector cosine exact com filtro estrito da spec canônica, recupera metadata do chunk e valida o `CoreRecord` factual sob sessão PostgreSQL read-only. Em `G-MVP-SEMANTIC-01D`, o runner bounded, resumable e fail-closed foi preflightado, executou o full backfill em batches de até 8 CoreRecords e teve o resultado validado independentemente. O estado canônico vigente é 1 spec, 24.131 chunks e 7.982 CoreRecords elegíveis cobertos (de 7.984; 2 têm `normalized_text` vazio), sem estado partial/inconsistent. A busca cosine exact permanece sem índice vetorial; HNSW/IVFFlat está **deferred / not justified at current scale** por não haver gargalo operacional demonstrado. Busca híbrida e Query Engine completo continuam pendentes; a próxima avaliação planejada é `G-MVP-SEMANTIC-QUALITY-01`, sem alegação prévia de qualidade semântica.

- **Índices** — `idx\\\_core\\\_records\\\_timestamp`, `idx\\\_core\\\_records\\\_source`, `idx\\\_core\\\_records\\\_type` (já criados) + full-text (`tsvector`) futuro. Índice vetorial (`ivfflat`/`hnsw`) permanece deferred enquanto crescimento real do corpus/workload ou nova evidência operacional não demonstrar gargalo mensurável na busca exact.

- **Cache** — resultados de queries frequentes, TTL curto, nunca fonte de verdade.

- **Materialized Views** — pré-cálculos de agregação temporal, regeneráveis a qualquer momento.

# 9. O que NÃO pertence ao Core

- Atlas, RIS, Matrizes, Dossiês, Linha do Tempo, Relatórios, Painéis, Dashboards;

- Respostas de LLM, prompts, sessões temporárias, caches descartáveis;

- Documentos de governança do legado V8.x (referência de normalização apenas — Seção 16);

- **Notas do vault Obsidian** (ver 9.1);

- Regras/config do Continue (`.continue/`) — são ferramenta de desenvolvimento, não conhecimento do usuário.

## 9.1 Papel do Obsidian na arquitetura

O vault Obsidian (`ALC 2.0/.obsidian`) é um **visualizador local do Product Engine**, nunca uma camada de armazenamento canônico. Toda nota Markdown dentro do vault que representa um produto (Atlas, Dossiê, Timeline) deve ser tratada como **saída regenerável**, nunca editada manualmente como se fosse fonte de verdade — isso violaria o Princípio 5.1 (Reprodutibilidade). Ver Seção 20 para a integração técnica recomendada (pasta `products/` dedicada + plugin Local REST API).

O `ALC Explorer` também pode ser uma superfície local e read-only, sem se tornar
camada de verdade: V0 expõe somente capacidades factuais já demonstradas do
Core; V1 acrescenta Evidence e capacidades temporal/semântica/estrutural quando
os motores existirem; V2 acrescenta hipóteses; V3 acrescenta produtos. Ele não
substitui os Motores de Evidências, Temporal, Semântico, de Hipóteses, o Query
Engine ou o Product Engine, e não calcula fato, inferência ou hipótese na UI.

## 9.2 ALC Explorer V0 — arquitetura canônica

`G-MVP-EXPLORER-00 / Slice 0` fixa o Explorer V0 como uma superfície local,
single-user, factual e read-only. Sua stack é FastAPI + Jinja2 + CSS vanilla;
não usa React, Vue, Next, Streamlit, Django, Node, framework JavaScript, CDN ou
runtime externo. HTTP é somente transporte local de apresentação, com bind
default em `127.0.0.1` e somente métodos GET/HEAD.

O boundary obrigatório é `PostgreSQL -> CoreRecordReader/read primitives ->
ExplorerReadService -> FastAPI routes -> Jinja templates`. SQL existe somente
no read layer: routes e templates não consultam banco, e V0 não oferece API JSON
separada. Cada request abre conexão PostgreSQL em sessão read-only. V0 não usa
Neo4j, `DBPersister`, parsers, Enrichment, LLM ou cloud.

As primitives requeridas são `count_records()`, `count_by_source()`,
`get_time_bounds()`, `list_records(...)` e `get_lineage(record_id)`. A listagem
é ordenada por `timestamp DESC, id DESC` e paginada no servidor por
keyset/cursor `(timestamp,id)`, com default 50 e máximo 100. A busca permanece
literal e case-insensitive em `normalized_text`, sem FTS, ranking, embeddings
ou busca semântica; os filtros V0 são source, período `[start,end)` e texto
literal. Lineage segue exclusivamente `previous_version_id` persistido e nunca
é inferido.

As telas são Overview, Browse Records e Record Detail, mostrando lineage apenas
quando existir. Ausência de resultado deve mostrar “Ausência de evidência no
Core para esta consulta ou período.” A UI não calcula hipótese, inferência,
Derived, confidence interpretativo ou lógica factual escondida.

Slices 1–5 estão implementados e o V0 foi validado operacionalmente contra o
PostgreSQL local em sessão read-only, por HTTP em `127.0.0.1`, sem Neo4j. Essa
validação não amplia as capacidades V0 nem encerra as Fases 2–8.

# 10. Motores e Serviços

Motores transformam dados (produzem novo estado no Core). Serviços Centrais orquestram (leem o Core, sem alterá-lo).

## 10.1 Motor de Ingestão

Importa fontes de `raw/` e normaliza registros. Especificado em `docs/PARSER\\\_SPECIFICATION.md`. `BaseParser` existe em `src/parser/base.py`, com parsers para Daylio, ChatGPT e Google Keep; `G-MVP-VERSION-01` fechou o versionamento real de registros, preservando lineage somente quando a identidade lógica é demonstrável.

## 10.2 Motor de Consolidação

Resolve identidade entre fontes diferentes antes do enriquecimento. Especificado em `docs/CORE\\\_ENGINE\\\_SPECIFICATION.md` §5 (merge / separate / quarantine, `confidence \\\>= 0.85` para merge automático). Módulo alvo: `src/core/consolidation.py`.

## 10.3 Motor de Enriquecimento

Extrai entidades/eventos usando `docs/ONTOLOGY.md`; separa observação de inferência (`docs/PARSER\\\_SPECIFICATION.md` §8–10, `docs/CORE\\\_ENGINE\\\_SPECIFICATION.md` §12). O prompt canônico está alinhado à Ontologia, mas o enforcement pós-resposta dos tipos e ranges ainda está pendente.

## 10.4 Motor de Evidências

Ponte obrigatória entre dados brutos e hipóteses. O contrato Pydantic `Evidence` existe em `src/core/schema\\\_models.py`; o Motor de Evidências em `src/core/evidence\\\_engine.py` ainda não existe.

## 10.5 Motor Temporal

Reconstrói sequência/períodos a partir de eventos brutos (`docs/CORE\\\_ENGINE\\\_SPECIFICATION.md` §7).

## 10.6 Motor Semântico

Embeddings, busca híbrida, recuperação contextual — consome a Infraestrutura (Seção 8). A primitive read-only `src/query/semantic_record_reader.py` já oferece query textual → `LocalE5Encoder.encode_query()` → pgvector cosine exact → chunk → `CoreRecord` factual validado, com filtro estrito da spec canônica, ordenação determinística e sessão PostgreSQL read-only. Sobre os 24.131 vetores atuais, a busca exact foi observada localmente com DB p95 de 25,197 ms, sem converter a métrica em SLA universal. Ela não é o Query Engine orquestrador, não expõe embeddings e não cria threshold, confidence ou alegação de qualidade semântica; hybrid e a avaliação `G-MVP-SEMANTIC-QUALITY-01` permanecem pendentes.

## 10.7 Motor de Hipóteses

Formula hipótese + rival + confiança, sempre a partir do Motor de Evidências. O contrato Pydantic `Hypothesis` existe em `src/core/schema\\\_models.py`; o Motor de Hipóteses ainda não está implementado.

## 10.8 Product Engine (antes "Motor de Geração")

Especificado em `docs/PRODUCT\\\_LAYER\\\_SPECIFICATION.md` e `docs/PRODUCT\\\_GENERATION\\\_ENGINE.md`. Módulo alvo: `src/products/`.

## 10.9 Serviços Centrais — Query Engine (orquestrador, não motor)

Existe uma primitiva factual PostgreSQL-only em `src/query/core_record_reader.py`, validada para recuperar `CoreRecords` por `id`, `source_id`, intervalo temporal factual `[start,end)` ou substring textual literal case-insensitive em `content.normalized_text`; ela satisfaz a consulta auditável mínima demonstrada do MVP, mas não implementa este orquestrador nem seus quatro métodos especificados. A primitiva não agrega períodos, não fornece camada Structural/Derived, não implementa Full Text Search e não resolve política histórica de timezone.

Unifica PostgreSQL + Neo4j + busca semântica (`by\\\_entity`, `by\\\_time`, `by\\\_relation`, `semantic\\\_search`). Responde em 3 camadas: Factual / Structural / Derived. Módulo alvo: `src/query/`. Especificado em `docs/QUERY\\\_ENGINE\\\_SPECIFICATION.md` e `docs/ALC 2.0 BOOTSTRAP PROMPT.md`.

# 11. Contratos (cidadãos de primeira classe da arquitetura)

## 11.1–11.4 `CoreRecord`, `Entity`, `Event`, `Relation` — já implementados

Em `src/core/schema\\\_models.py`.

## 11.5 `Evidence` — contrato Pydantic implementado

```
class Evidence(BaseModel):    
    id: str    
    origin: str    
    core\\\_record\\\_id: str    
    weight: float    
    confidence: float    
    reason: str    
    supports: Optional\\\[str\\\] = None    
    contradicts: Optional\\\[str\\\] = None    
    generated\\\_at: datetime
```

## 11.6 `Hypothesis` — contrato Pydantic implementado

```
class RivalHypothesis(BaseModel):    
    statement: str    
    why\\\_considered: str    
    why\\\_not\\\_preferred: str    
    
class RevisionEntry(BaseModel):    
    date: datetime    
    change: str    
    trigger: str    
    
class Hypothesis(BaseModel):    
    hypothesis\\\_id: str    
    created\\\_at: datetime    
    schema\\\_version: str = "1.0"    
    statement: str    
    confidence\\\_score: float    
    confidence\\\_basis: str    
    supporting\\\_evidence: List\\\[Evidence\\\] = \\\[\\\]    
    rival\\\_hypothesis: RivalHypothesis    
    overinterpretation\\\_risk: str    
    overinterpretation\\\_notes: Optional\\\[str\\\] = None    
    limitations: List\\\[str\\\] = \\\[\\\]    
    revision\\\_history: List\\\[RevisionEntry\\\] = \\\[\\\]    
    status: str
```

**Regra dura**: nenhum `Hypothesis` pode existir sem `rival\\\_hypothesis` preenchido.

# 12. Ontologia

`docs/ONTOLOGY.md` é a fonte canônica única. **Correção crítica**: `docs/DATA\\\_DICTIONARY.md` foi reduzido a um índice de referência que aponta para `ONTOLOGY.md` (ver arquivo corrigido entregue nesta revisão) — ele não deve mais ser editado como fonte independente.

# 13. Invariantes Metodológicos

Rastreabilidade completa; Auditabilidade; Separação evidência/inferência; Hipótese + rival obrigatórias; Confiança explícita; Privacidade radical/corpus local; Não-oracularidade; Revisão contínua; Append-only; Reprodutibilidade; Determinismo; Idempotência.

# 14. Ingestão de novas fontes = comportamento contínuo

Toda nova fonte segue a ingestão pelo Parser até o Core. Consolidação e Enrichment são camadas separadas, acionadas conforme o fluxo e os gates aplicáveis; não são etapas automáticas de toda ingestão. Ver `docs/CORPUS\\\_INGESTION\\\_STATUS.md` (mantido sincronizado com o estado real do código a cada mudança).

# 15. Stack Técnico Decidido

| Camada | Tecnologia | Status real |
| - | - | - |
| Metadados relacionais | PostgreSQL + pgvector | Rodando via `infra/docker-compose.yml` |
| Grafo de conhecimento | Neo4j Community + APOC | Rodando |
| Contrato de dados | Pydantic v2 | `CoreRecord`/`Entity`/`Event`/`Relation`/`Evidence`/`Hypothesis` existem; tipos ontológicos e ranges ainda não têm enforcement completo |
| Ontologia | Documento formal | `docs/ONTOLOGY.md` — única fonte após correção da Seção 12 |
| Parser | Python + Pydantic | `BaseParser` e parsers de Daylio, ChatGPT e Google Keep existem; Keep reconciliou `BaseParser -> List[CoreRecord]` e foi validado contra raw real externo/legado em stores descartáveis, sem ingestão canônica |
| Embeddings/busca híbrida | pgvector; `embedding_specs` + `core_record_embeddings`; encoder local baseline | V3, baseline local pinned e 1 `embedding_spec` canônica existem no banco canônico, com 24.131 chunks de 7.982 CoreRecords elegíveis cobertos. `SemanticRecordReader` foi validado operacionalmente como primitive read-only de cosine exact com filtro estrito da spec e `CoreRecord` factual validado. Full backfill está concluído; HNSW/IVFFlat está deferred no volume/latência observados; busca híbrida e Query Engine completo permanecem pendentes |
| Agentes/IA (dev) | Continue (VS Code) | Instalado — nota: projeto adquirido pela Cursor em jun/2026, v2.0.0 é release final, mas 100% funcional e local-first |
| Agentes/IA (runtime) | `src/core/model\_provider.py`; `src/core/enrichment.py`; `scripts/run\_phase3\_enrichment.py` | Chamada HTTP, Enrichment e testes parciais existem; prompt alinhado à Ontologia, enforcement pós-resposta e confirmação de execução em massa pendentes. Sem protocolo específico, processamento cloud em massa de dados pessoais reais permanece bloqueado |
| Vault de visualização | Obsidian | Instalado — vault duplicado encontrado, ver Seção 20.1 |
| Explorer local | FastAPI + Jinja2 + CSS vanilla | `G-MVP-EXPLORER-00 = CLOSED / ACCEPTED`: V0 factual, local e read-only validado operacionalmente; PostgreSQL-only, sem API JSON separada, não é fonte canônica nem antecipa Query Engine completo |
| Governança de mudanças | `docs/GOVERNANCE\_LOG.md` | Existe, agora com entradas atualizadas |


# 16. Classificação do Legado (V8.x e anteriores)

- **converges\_to\_alc20\_core**: mapas de cobertura temporal, marcos agregados, protocolos com dados estruturados → referência de normalização válida.

- **bridge\_document**: notas de apoio, projetos paralelos (ex.: DPC) → amostra de corpus real para testar parser.

- **legacy\_or\_ephemeral**: binários, bibliotecas → descartar.

- **Daylio**: aprovado tecnicamente no legado; a ingestão histórica permanece evidenciada, mas o locator `raw/daylio/daylio_export_2026_07_02.csv` está ausente do checkout principal atual. Uma cópia histórica correspondente foi confirmada externamente para a prova G-MVP-READ-01B.

- **ChatGPT (OpenAI export)**: raw já presente em `raw/openai\\\_exports/TecnoResgate99-OpenAI-export.zip` → alta prioridade conforme `docs/CORPUS\\\_INGESTION\\\_STATUS.md`.

- **Google Keep**: já validado amostralmente no legado → segunda fonte prioritária (raw ainda não staged em `raw/google\\\_keep/`).

# 17. Tabela de Convergência (Blueprint ↔ Arquivos Reais do Projeto)

| Seção do Blueprint | Arquivo(s) reais | Status |
| - | - | - |
| Core / Contratos base | `src/core/schema\\\_models.py`, `src/core/db\\\_persister.py` | OK (inclui `src/core/db\\\_persister.py`) |
| Append-only/versionamento | Flyway V1–V4; persistência V4 | `G-MVP-VERSION-01` fechado: versionamento lógico real append-only quando identidade é demonstrável; identityless permanece multiset v1 sem lineage inventada |
| Ontologia | `docs/ONTOLOGY.md` | OK (após correção do `DATA\\\_DICTIONARY.md`) |
| Motor de Ingestão | `docs/PARSER\\\_SPECIFICATION.md`; `src/parser/` (`base.py`, `daylio\\\_parser.py`, `chatgpt\\\_parser.py`, `google\\\_keep\\\_parser.py`); `src/ingest\\\_daylio.py` | Implementado (`src/parser/`, `src/ingest\\\_daylio.py`) |
| Motor de Consolidação | `src/core/consolidation.py` (implementação); `docs/CORE\\\_ENGINE\\\_SPECIFICATION.md` §5 (especificação original) | Implementado (`src/core/consolidation.py`); validado ponta a ponta com APOC no Neo4j (29.281 fusões, nós `Entity` reduzidos de 19.154 para 2.229) — nota: cobre apenas o caminho `merge`, por correspondência exata de nome normalizado + tipo, sem score de confiança nem os caminhos `separate`/`quarantine` previstos na especificação original (ver `ROADMAP.md` Fase 2 e `docs/GOVERNANCE\\\_LOG.md`, 2026-07-17) |
| Motor de Enriquecimento | `src/core/model\\\_provider.py`, `src/core/enrichment.py`; `scripts/run\\\_phase3\\\_enrichment.py`; `docs/ONTOLOGY.md` §2/§4 | Prompt alinhado à Ontologia; implementação e testes parciais existem, mas falta enforcement pós-resposta dos tipos ontológicos e não há confirmação de execução completa contra o corpus real |
| Motor de Evidências | `src/core/schema\\\_models.py` (`Evidence`) | Contrato existe; motor ausente |
| Motor Temporal | `docs/CORE\\\_ENGINE\\\_SPECIFICATION.md` §7 | Especificado |
| Motor Semântico | `infra/migrations/V3__add_derived_embedding_infrastructure.sql`; `src/semantic/embedding.py`; `src/query/semantic_record_reader.py` | V3, encoder local pinned e 1 spec canônica com 24.131 vetores/chunks de 7.982 CoreRecords elegíveis existem no banco canônico. O `SemanticRecordReader` read-only foi validado com cosine exact, filtro estrito da spec, metadata auditável e `CoreRecord` factual; não é `semantic_search` do Query Engine. Full backfill está concluído; HNSW/IVFFlat está deferred no volume/latência observados; busca híbrida, qualidade de retrieval e Query Engine completo permanecem pendentes |
| Query Engine | `docs/QUERY\\\_ENGINE\\\_SPECIFICATION.md` | Primitiva factual PostgreSQL-only em `src/query/core_record_reader.py` validada por `id`, `source_id`, intervalo temporal `[start,end)` e substring textual literal case-insensitive em `content.normalized_text`; não implementa Full Text Search, não agrega períodos nem fornece camada Structural/Derived; o Query Engine/orquestrador completo permanece não implementado |
| Motor de Hipóteses | `src/core/schema\\\_models.py` (`Hypothesis`); `docs/HYPOTHESIS\\\_AND\\\_INFERENCE\\\_FRAMEWORK.md` | Contrato existe; motor ausente |
| Product Engine | `docs/PRODUCT\\\_LAYER\\\_SPECIFICATION.md`, `docs/PRODUCT\\\_GENERATION\\\_ENGINE.md` | Especificado; `src/products/` vazio |
| Governança | `docs/GOVERNANCE\\\_LOG.md` | Atualizado nesta revisão |
| Status de ingestão | `docs/CORPUS\\\_INGESTION\\\_STATUS.md` | Atualizado nesta revisão |
| Testes automatizados | `tests/` | `tests/test\\\_schema.py` com `assert`s reais (revisão 2026-07-08) |
| API/Web multiusuário | `docs/SECURITY\\\_AND\\\_API\\\_SPECIFICATION.md`, `docs/FRONTEND\\\_\\\_\\\_UI\\\_SPECIFICATION.md` | **Fora do escopo das Fases -1 a 8** — especificação de uma camada futura opcional, não implementar sem virar fase própria no `ROADMAP.md` |


# 18. Estrutura Real do Repositório (auditada em 2026-07-07)

> **Nota:** a árvore abaixo é um snapshot manual histórico de 2026-07-07. `project_map.md` é um inventário gerado por `generate_project_map.py` e pode estar defasado; não é fonte normativa nem foi regenerado nesta reconciliação.

> **Delta atual relevante:** a Tabela de Convergência registra o estado posterior: `src/query/` contém `CoreRecordReader`; o locator histórico Daylio `raw/daylio/daylio_export_2026_07_02.csv` está ausente do checkout principal, embora uma cópia histórica correspondente tenha sido confirmada fora dele. A árvore histórica abaixo não foi reescrita.

```
ALC 2.0/    
├── .obsidian/                  ← vault Obsidian real (raiz do projeto)    
├── .env                        ← credenciais Docker (nunca commitar)    
├── BLUEPRINT.md    
├── README.md    
├── ROADMAP.md    
├── docs/                       ← todas as especificações (.md/.json)    
├── infra/    
│   ├── docker-compose.yml    
│   └── init/    
│       └── postgres\\\_init.sql    
├── raw/                        ← corpus bruto por fonte (nunca commitar)    
│   ├── browsers/       (vazio)    
│   ├── daylio/         (daylio\\\_export\\\_2026\\\_07\\\_02.csv)    
│   ├── facebook/       (vazio)    
│   ├── google\\\_keep/    (vazio)    
│   ├── openai\\\_exports/ (TecnoResgate99-OpenAI-export.zip)    
│   └── whatsapp/       (vazio)    
├── scripts/            ← scripts exploratórios/manuais, não o pipeline oficial    
├── snapshot/    
│   └── 01-tree.md    
├── src/    
│   ├── core/           ← schema\\\_models.py (contratos Pydantic)    
│   ├── parser/         (vazio — Fase 1)    
│   ├── products/       (vazio — Fase 8)    
│   └── query/          (vazio — Fase 6)    
├── tests/              (vazio — pytest real ainda não existe)    
└── venv/               ← nunca commitar
```

## 18.1 Registro histórico da limpeza estrutural — já cumprida

Os itens abaixo registram a limpeza identificada em 2026-07-07 e já executada; não constituem tarefas pendentes.

1. **Apagar** `ALC 2.0/ALC 2.0/` inteira (vault Obsidian duplicado, criado por engano).

2. **Apagar** `infra/infra/` inteira (contém uma cópia redundante de `init/postgres\\\_init.sql`).

3. Mover `scripts/test\\\_schema.py` para `tests/test\\\_schema.py` e reescrevê-lo como teste `pytest` real (hoje é apenas um script que imprime JSON, não faz `assert`).

# 19. Mapeamento Objetivos Expandidos V8.1 → Arquitetura ALC 2.0

## 19.1 Eixos de Descoberta (herdados de `02\\\_ALC\\\_OBJETIVO\\\_FINAL\\\_EXPANDIDO\\\_V8\\\_1\\\_MEMORIA\\\_SEMANTICA.txt`)

| Eixo (V8.1) | Como o ALC 2.0 entrega |
| - | - |
| 1. Cronologia e fases | Motor Temporal + `QueryEngine.by\\\_time` |
| 2. Temas recorrentes | Motor Semântico (embeddings) + `QueryEngine.semantic\\\_search` |
| 3. Padrões emocionais textuais | Motor de Enriquecimento (tipo `OBSERVATION`) + Motor de Hipóteses (sempre com `overinterpretation\\\_risk`) |
| 4. Padrões relacionais | `ONTOLOGY.md` tipo `PERSON` + Motor de Consolidação (evita duplicar a mesma pessoa) |
| 5. Memória e narrativa de si | Product Engine, template `dossie\\\_tematico\\\_v1` |
| 6. Criatividade, poesia e linguagem | Motor Semântico + tipo de entidade `CONCEPT` |
| 7. Tomada de decisão e projetos | `ONTOLOGY.md` tipo `PROJECT` (`status: active/paused/completed/abandoned`) |
| 8. Relação com tecnologia e IAs | `ONTOLOGY.md` tipo `TOOL` + `relation\\\_type: USED\\\_BY` |
| 9. Autorregulação | Motor de Hipóteses + Product Engine (dossiê de autorregulação) |
| 10. Hipóteses longitudinais integradas | Motor de Evidências → Motor de Hipóteses (pipeline completo) |


## 19.2 Produtos Finais Possíveis (herdados do mesmo documento)

| Produto (V8.1) | Template equivalente no Product Engine |
| - | - |
| 1. Atlas Longitudinal V1 | `template\\\_id: atlas\\\_v1` |
| 2. Linha do Tempo | `template\\\_id: timeline\\\_v1` |
| 3. Matriz Longitudinal de Padrões | `template\\\_id: matriz\\\_padroes\\\_v1` |
| 4. Mapa de Autorregulação | `template\\\_id: mapa\\\_autorregulacao\\\_v1` |
| 5. Dossiês de Hipóteses | `template\\\_id: dossie\\\_tematico\\\_v1` |
| 6. Antologia comentada de criatividade | `template\\\_id: antologia\\\_criatividade\\\_v1` (futuro) |
| 7. Painel Local de Consulta | Vault Obsidian + Dataview (Seção 20) |
| 8. Memória Semântica Local/RAG | Motor Semântico (Fase 5) |
| 9. Engine de Autoconhecimento | Query Engine + Motor de Hipóteses combinados |
| 10. Guia de Consulta Futura | Este próprio conjunto de documentos (`BLUEPRINT.md` + `ROADMAP.md` + `docs/`) |


# 20. Obsidian como Camada de Visualização (não-canônica)

## 20.1 Higiene do vault

Antes de qualquer integração: resolver o item 18.1 (apagar vault duplicado). O vault oficial é `ALC 2.0/.obsidian`.

## 20.2 Estrutura recomendada dentro do vault

```
ALC 2.0/    
├── products/            ← saída do Product Engine (Markdown gerado, regenerável)    
│   ├── atlas/    
│   ├── dossies/    
│   └── timelines/    
└── docs/                ← os specs (podem ser abertos e navegados no Obsidian também)
```

A pasta `products/` deve ser tratada como cache visual: se apagada, o Product Engine a recria integralmente a partir do Core.

## 20.3 Plugins recomendados

- **Dataview** (community plugin) — permite consultar o frontmatter YAML dos Markdown gerados pelo Product Engine (ex.: `confidence\\\_score`, `overinterpretation\\\_risk`) como se fosse um banco de dados, direto no Obsidian. Cada produto gerado deve incluir frontmatter YAML com esses campos para isso funcionar.

- **Local REST API** (community plugin, `coddingtonbear/obsidian-local-rest-api`) — expõe um servidor REST/MCP local (porta 27123/27124) que permite ao Product Engine **escrever diretamente** os arquivos gerados na pasta `products/` do vault, sem precisar manipular arquivos manualmente. Também permite que um agente LLM (via MCP) leia o vault diretamente.

Ver `README.md` para os passos de instalação e configuração.

# 21. Agente LLM em Runtime (distinto do Continue)

O Continue é ferramenta de **desenvolvimento** (ajuda a escrever o código do ALC 2.0). O sistema, quando concluído, também precisa de um agente LLM em **runtime** para: (a) assistir o Motor de Enriquecimento (extração de entidades), e (b) formular hipóteses no Motor de Hipóteses. Essas são funções distintas e podem usar modelos diferentes — ver `README.md` Seção "Hardware e escolha de modelos" para a recomendação detalhada, dado que a máquina (Ryzen 5 5600G / 16GB RAM, sem GPU dedicada) tem RAM compartilhada com Postgres+Neo4j rodando em Docker.

