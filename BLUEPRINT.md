# BLUEPRINT.md — ALC 2.0 Motor Longitudinal de Conhecimento

> **Versão:** 2.2 (convergência final + estrutura real do repositório)
> **Status:** Arquitetura Oficial
> **Tipo:** Documento de Arquitetura Permanente
> **Escopo:** Especificação arquitetural do ALC 2.0, consolidando ROADMAP.md, os specs existentes em `docs/` e o legado metodológico V8.x.

---

# 1. Objetivo

O **Arquivo Longitudinal do Caio (ALC 2.0)** transforma um conjunto heterogêneo de registros pessoais em uma **base de conhecimento longitudinal**, auditável, reproduzível e semanticamente consultável, capaz de responder perguntas sobre a história do usuário com rastreabilidade explícita, preservando permanentemente a distinção entre:

- evidência;
- inferência;
- hipótese;
- conhecimento consolidado.

O projeto não existe para produzir documentos. Existe para construir uma infraestrutura de conhecimento capaz de compreender, organizar, relacionar e consultar um corpus longitudinal de forma auditável. Todo produto gerado é consequência dessa infraestrutura, nunca seu estado permanente.

## 1.1 Objetivos Expandidos herdados (V8.1) — mantidos como horizonte

O ALC 2.0 não descarta a ambição do objetivo expandido do legado V8.1; ele apenas muda **como** ela é alcançada (infraestrutura reconsultável em vez de documentos fixos). Os 10 Eixos de Descoberta e os 10 Produtos Finais definidos em `02_ALC_OBJETIVO_FINAL_EXPANDIDO_V8_1_MEMORIA_SEMANTICA.txt` continuam sendo o critério de sucesso de longo prazo do projeto, e cada um deve ser alcançável como uma combinação de Query Engine + Motor de Hipóteses + Product Engine (ver Seção 19 para o mapeamento completo eixo-a-eixo e produto-a-produto).

---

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

---

# 3. Objetivos Permanentes

| Objetivo | Descrição |
|---|---|
| **3.1 Preservação** | Preservar o patrimônio digital sem perda de informação relevante. |
| **3.2 Organização** | Transformar registros heterogêneos em estruturas coerentes. |
| **3.3 Integração** | Relacionar informações de fontes diferentes num único modelo. |
| **3.4 Consulta** | Permitir consultas rápidas, semânticas e auditáveis. |
| **3.5 Rastreabilidade** | Toda afirmação possui origem identificável. |
| **3.6 Reprodutibilidade** | Todo conhecimento derivado pode ser reconstruído automaticamente. |
| **3.7 Evolução** | Novas fontes são incorporadas sem alterar a arquitetura. |

---

# 4. Princípios Arquiteturais

## 4.1 O estado canônico não é um documento
Nenhum documento textual representa o estado oficial do sistema. O estado oficial reside exclusivamente no Core. Todo documento produzido é derivado — **incluindo qualquer nota do vault Obsidian** (ver Seção 9.1).

## 4.2 O Core é a única fonte de verdade
Toda informação permanente existe apenas no Core (PostgreSQL + Neo4j). Produtos nunca armazenam estado próprio.

## 4.3 Produtos são reconstruíveis
Atlas, RIS, Matriz, Linha do Tempo, Relatórios, Painéis — todos são visualizações produzidas sob demanda (ver `docs/PRODUCT_GENERATION_ENGINE.md`). Nenhum faz parte do estado permanente.

## 4.4 Separação entre evidência e interpretação
O sistema nunca confunde: fato observado → evidência → inferência → hipótese → conhecimento consolidado. Cada camada tem representação própria (Seção 12).

## 4.5 Não-oracularidade
O sistema nunca afirma além do que suas evidências permitem. Incerteza é sempre preservada explicitamente.

## 4.6 Evolução incremental
A arquitetura cresce continuamente. Adicionar fonte nova nunca exige reconstrução completa do sistema.

## 4.7 Local-first
O corpus pertence ao usuário. A arquitetura assume funcionamento local (Docker/PostgreSQL/Neo4j, `infra/docker-compose.yml`). Serviços externos (LLMs remotas usadas via Continue ou via API) podem existir, mas nunca são dependência estrutural — o Core deve continuar íntegro e consultável mesmo sem internet.

---

# 5. Princípios Fundamentais (regras de código, não de documento)

## 5.1 Reprodutibilidade
Nenhuma informação derivada pode existir sem poder ser reconstruída automaticamente a partir do Core. Se um artefato exige manutenção manual, ele não pertence ao estado canônico.

## 5.2 Determinismo
A mesma entrada produz a mesma representação canônica. Isso é o que impede uma LLM de gerar "Projeto IA", depois "Projeto Inteligência Artificial", depois "Projeto de IA" para a mesma entidade — a normalização de nomes/aliases deve convergir (Motor de Consolidação, Seção 10.2).

## 5.3 Idempotência
Executar novamente qualquer etapa da ingestão não deve: duplicar registros, perder histórico, alterar versões anteriores ou produzir estados incompatíveis.

## 5.4 Append-only
O histórico nunca é destruído. Correções produzem novas versões via `previous_version_id`. **Já implementado** em `infra/init/postgres_init.sql` via triggers `trg_block_update` / `trg_block_delete`.

## 5.5 Proveniência obrigatória
Toda informação armazenada indica: origem, momento, transformação, versão, responsável. **Já implementado** na classe `Provenance` de `src/core/schema_models.py`.

---

# 6. Camadas da Arquitetura

```text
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

Cada camada conhece apenas a camada imediatamente inferior. Core e Infraestrutura são camadas logicamente distintas, mesmo que fisicamente coexistam na mesma instância PostgreSQL (a coluna `embedding` vive na mesma tabela `core_records` por eficiência — ver `infra/init/postgres_init.sql`).

---

# 7. Estado Canônico (Core)

| Elemento | Onde já está especificado/implementado |
|---|---|
| **7.1 Corpus normalizado** | `docs/PARSER_SPECIFICATION.md` §6 |
| **7.2 Metadados** | `content` em `CoreRecord` (`src/core/schema_models.py`) |
| **7.3 Entidades** | `docs/ONTOLOGY.md` §2 |
| **7.4 Relações** | `docs/ONTOLOGY.md` §4 |
| **7.5 Eventos** | `docs/ONTOLOGY.md` §3 |
| **7.6 Ontologia** | `docs/ONTOLOGY.md` (fonte única — ver correção na Seção 13) |
| **7.7 Proveniência** | `Provenance` em `src/core/schema_models.py` |
| **7.8 Versionamento** | `previous_version_id` + triggers Postgres |
| **7.9 Scores de confiança** | `confidence` em `CoreRecord`/`Entity`/`Event`/`Relation` |
| **7.10 Inferências persistidas** | Apenas `Hypothesis.status == "revised"` (aprovada) integra o Core permanentemente |

**A Linha do Tempo nunca é armazenada.** É sempre: `query temporal + agregação de eventos + ordenamento`.

---

# 8. Infraestrutura (camada separada do Core)

- **Embeddings** — `pgvector`, coluna `embedding VECTOR(1536)` (já em `infra/init/postgres_init.sql`).
- **Índices** — `idx_core_records_timestamp`, `idx_core_records_source`, `idx_core_records_type` (já criados) + futuro índice vetorial (`ivfflat`/`hnsw`) e full-text (`tsvector`).
- **Cache** — resultados de queries frequentes, TTL curto, nunca fonte de verdade.
- **Materialized Views** — pré-cálculos de agregação temporal, regeneráveis a qualquer momento.

---

# 9. O que NÃO pertence ao Core

- Atlas, RIS, Matrizes, Dossiês, Linha do Tempo, Relatórios, Painéis, Dashboards;
- Respostas de LLM, prompts, sessões temporárias, caches descartáveis;
- Documentos de governança do legado V8.x (referência de normalização apenas — Seção 16);
- **Notas do vault Obsidian** (ver 9.1);
- Regras/config do Continue (`.continue/`) — são ferramenta de desenvolvimento, não conhecimento do usuário.

## 9.1 Papel do Obsidian na arquitetura
O vault Obsidian (`ALC 2.0/.obsidian`) é um **visualizador local do Product Engine**, nunca uma camada de armazenamento canônico. Toda nota Markdown dentro do vault que representa um produto (Atlas, Dossiê, Timeline) deve ser tratada como **saída regenerável**, nunca editada manualmente como se fosse fonte de verdade — isso violaria o Princípio 5.1 (Reprodutibilidade). Ver Seção 20 para a integração técnica recomendada (pasta `products/` dedicada + plugin Local REST API).

---

# 10. Motores e Serviços

Motores transformam dados (produzem novo estado no Core). Serviços Centrais orquestram (leem o Core, sem alterá-lo).

## 10.1 Motor de Ingestão
Importa fontes de `raw/`, normaliza, versiona. Especificado em `docs/PARSER_SPECIFICATION.md`. Toda fonte implementa `BaseParser.parse(path) -> List[CoreRecord]` (a criar em `src/parser/base.py`).

## 10.2 Motor de Consolidação
Resolve identidade entre fontes diferentes antes do enriquecimento. Especificado em `docs/CORE_ENGINE_SPECIFICATION.md` §5 (merge / separate / quarantine, `confidence >= 0.85` para merge automático). Módulo alvo: `src/core/consolidation.py`.

## 10.3 Motor de Enriquecimento
Extrai entidades/eventos usando `docs/ONTOLOGY.md`; separa observação de inferência (`docs/PARSER_SPECIFICATION.md` §8–10, `docs/CORE_ENGINE_SPECIFICATION.md` §12).

## 10.4 Motor de Evidências
Ponte obrigatória entre dados brutos e hipóteses. Contrato formal: `Evidence` (Seção 12.5). Módulo alvo: `src/core/evidence_engine.py`.

## 10.5 Motor Temporal
Reconstrói sequência/períodos a partir de eventos brutos (`docs/CORE_ENGINE_SPECIFICATION.md` §7).

## 10.6 Motor Semântico
Embeddings, busca híbrida, recuperação contextual — consome a Infraestrutura (Seção 8).

## 10.7 Motor de Hipóteses
Formula hipótese + rival + confiança, sempre a partir do Motor de Evidências. Contrato já especificado em `docs/HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md`; falta o modelo Pydantic (Seção 12.6).

## 10.8 Product Engine (antes "Motor de Geração")
Especificado em `docs/PRODUCT_LAYER_SPECIFICATION.md` e `docs/PRODUCT_GENERATION_ENGINE.md`. Módulo alvo: `src/products/`.

## 10.9 Serviços Centrais — Query Engine (orquestrador, não motor)
Unifica PostgreSQL + Neo4j + busca semântica (`by_entity`, `by_time`, `by_relation`, `semantic_search`). Responde em 3 camadas: Factual / Structural / Derived. Módulo alvo: `src/query/`. Especificado em `docs/QUERY_ENGINE_SPECIFICATION.md` e `docs/ALC 2.0 BOOTSTRAP PROMPT.md`.

---

# 11. Contratos (cidadãos de primeira classe da arquitetura)

## 11.1–11.4 `CoreRecord`, `Entity`, `Event`, `Relation` — já implementados
Em `src/core/schema_models.py`.

## 11.5 `Evidence` — falta implementar

```python
class Evidence(BaseModel):
    id: str
    origin: str
    core_record_id: str
    weight: float
    confidence: float
    reason: str
    supports: Optional[str] = None
    contradicts: Optional[str] = None
    generated_at: datetime
```

## 11.6 `Hypothesis` — especificado em Markdown, falta Pydantic

```python
class RivalHypothesis(BaseModel):
    statement: str
    why_considered: str
    why_not_preferred: str

class RevisionEntry(BaseModel):
    date: datetime
    change: str
    trigger: str

class Hypothesis(BaseModel):
    hypothesis_id: str
    created_at: datetime
    schema_version: str = "1.0"
    statement: str
    confidence_score: float
    confidence_basis: str
    supporting_evidence: List[Evidence] = []
    rival_hypothesis: RivalHypothesis
    overinterpretation_risk: str
    overinterpretation_notes: Optional[str] = None
    limitations: List[str] = []
    revision_history: List[RevisionEntry] = []
    status: str
```

**Regra dura**: nenhum `Hypothesis` pode existir sem `rival_hypothesis` preenchido.

---

# 12. Ontologia

`docs/ONTOLOGY.md` é a fonte canônica única. **Correção crítica**: `docs/DATA_DICTIONARY.md` foi reduzido a um índice de referência que aponta para `ONTOLOGY.md` (ver arquivo corrigido entregue nesta revisão) — ele não deve mais ser editado como fonte independente.

---

# 13. Invariantes Metodológicos

Rastreabilidade completa; Auditabilidade; Separação evidência/inferência; Hipótese + rival obrigatórias; Confiança explícita; Privacidade radical/corpus local; Não-oracularidade; Revisão contínua; Append-only; Reprodutibilidade; Determinismo; Idempotência.

---

# 14. Ingestão de novas fontes = comportamento contínuo

Toda nova fonte segue: **Ingestão → Consolidação → Enriquecimento → Core**. Ver `docs/CORPUS_INGESTION_STATUS.md` (mantido sincronizado com o estado real do código a cada mudança).

---

# 15. Stack Técnico Decidido

| Camada | Tecnologia | Status real |
|---|---|---|
| Metadados relacionais | PostgreSQL + pgvector | Rodando via `infra/docker-compose.yml` |
| Grafo de conhecimento | Neo4j Community + APOC | Rodando |
| Contrato de dados | Pydantic v2 | `CoreRecord`/`Entity`/`Event`/`Relation` OK; `Evidence`/`Hypothesis` faltam |
| Ontologia | Documento formal | `docs/ONTOLOGY.md` — única fonte após correção da Seção 12 |
| Parser | Python + Pydantic | Apenas exploratório (`scripts/export_check_daylio.py`); `BaseParser` não existe em `src/parser/` (pasta vazia) |
| Embeddings/busca híbrida | pgvector + índice futuro | Não iniciado |
| Agentes/IA (dev) | Continue (VS Code) | Instalado — nota: projeto adquirido pela Cursor em jun/2026, v2.0.0 é release final, mas 100% funcional e local-first |
| Agentes/IA (runtime) | A decidir — ver Seção 21 | Não iniciado |
| Vault de visualização | Obsidian | Instalado — vault duplicado encontrado, ver Seção 20.1 |
| Governança de mudanças | `docs/GOVERNANCE_LOG.md` | Existe, agora com entradas atualizadas |

---

# 16. Classificação do Legado (V8.x e anteriores)

- **converges_to_alc20_core**: mapas de cobertura temporal, marcos agregados, protocolos com dados estruturados → referência de normalização válida.
- **bridge_document**: notas de apoio, projetos paralelos (ex.: DPC) → amostra de corpus real para testar parser.
- **legacy_or_ephemeral**: binários, bibliotecas → descartar.
- **Daylio**: já aprovado tecnicamente no legado, raw já presente em `raw/daylio/daylio_export_2026_07_02.csv` → primeira fonte real a ingerir.
- **ChatGPT (OpenAI export)**: raw já presente em `raw/openai_exports/TecnoResgate99-OpenAI-export.zip` → alta prioridade conforme `docs/CORPUS_INGESTION_STATUS.md`.
- **Google Keep**: já validado amostralmente no legado → segunda fonte prioritária (raw ainda não staged em `raw/google_keep/`).

---

# 17. Tabela de Convergência (Blueprint ↔ Arquivos Reais do Projeto)

| Seção do Blueprint | Arquivo(s) reais | Status |
|---|---|---|
| Core / Contratos base | `src/core/schema_models.py`, `src/core/db_persister.py` | OK (inclui `src/core/db_persister.py`) |
| Append-only | `infra/init/postgres_init.sql` | OK |
| Ontologia | `docs/ONTOLOGY.md` | OK (após correção do `DATA_DICTIONARY.md`) |
| Motor de Ingestão | `docs/PARSER_SPECIFICATION.md`; `src/parser/` (`base.py`, `daylio_parser.py`, `chatgpt_parser.py`, `google_keep_parser.py`); `src/ingest_daylio.py` | Implementado (`src/parser/`, `src/ingest_daylio.py`) |
| Motor de Consolidação | `docs/CORE_ENGINE_SPECIFICATION.md` §5 | Especificado; sem módulo próprio ainda |
| Motor de Enriquecimento | `docs/PARSER_SPECIFICATION.md` §8–10 | Especificado |
| Motor de Evidências | — | Ausente (nem contrato, nem código) |
| Motor Temporal | `docs/CORE_ENGINE_SPECIFICATION.md` §7 | Especificado |
| Motor Semântico | Coluna `embedding` em `postgres_init.sql` | Infra pronta; motor não implementado |
| Query Engine | `docs/QUERY_ENGINE_SPECIFICATION.md` | Especificado; `src/query/` vazio |
| Motor de Hipóteses | `docs/HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md` | Especificado; falta Pydantic |
| Product Engine | `docs/PRODUCT_LAYER_SPECIFICATION.md`, `docs/PRODUCT_GENERATION_ENGINE.md` | Especificado; `src/products/` vazio |
| Governança | `docs/GOVERNANCE_LOG.md` | Atualizado nesta revisão |
| Status de ingestão | `docs/CORPUS_INGESTION_STATUS.md` | Atualizado nesta revisão |
| Testes automatizados | `tests/` | `tests/test_schema.py` com `assert`s reais (revisão 2026-07-08) |
| API/Web multiusuário | `docs/SECURITY_AND_API_SPECIFICATION.md`, `docs/FRONTEND___UI_SPECIFICATION.md` | **Fora do escopo das Fases -1 a 8** — especificação de uma camada futura opcional, não implementar sem virar fase própria no `ROADMAP.md` |

---

# 18. Estrutura Real do Repositório (auditada em 2026-07-07)

```text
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
│       └── postgres_init.sql
├── raw/                        ← corpus bruto por fonte (nunca commitar)
│   ├── browsers/       (vazio)
│   ├── daylio/         (daylio_export_2026_07_02.csv)
│   ├── facebook/       (vazio)
│   ├── google_keep/    (vazio)
│   ├── openai_exports/ (TecnoResgate99-OpenAI-export.zip)
│   └── whatsapp/       (vazio)
├── scripts/            ← scripts exploratórios/manuais, não o pipeline oficial
├── snapshot/
│   └── 01-tree.md
├── src/
│   ├── core/           ← schema_models.py (contratos Pydantic)
│   ├── parser/         (vazio — Fase 1)
│   ├── products/       (vazio — Fase 8)
│   └── query/          (vazio — Fase 6)
├── tests/              (vazio — pytest real ainda não existe)
└── venv/               ← nunca commitar
```

## 18.1 Itens de limpeza obrigatórios (ver ROADMAP.md Fase 0)
1. **Apagar** `ALC 2.0/ALC 2.0/` inteira (vault Obsidian duplicado, criado por engano).
2. **Apagar** `infra/infra/` inteira (contém uma cópia redundante de `init/postgres_init.sql`).
3. Mover `scripts/test_schema.py` para `tests/test_schema.py` e reescrevê-lo como teste `pytest` real (hoje é apenas um script que imprime JSON, não faz `assert`).

---

# 19. Mapeamento Objetivos Expandidos V8.1 → Arquitetura ALC 2.0

## 19.1 Eixos de Descoberta (herdados de `02_ALC_OBJETIVO_FINAL_EXPANDIDO_V8_1_MEMORIA_SEMANTICA.txt`)

| Eixo (V8.1) | Como o ALC 2.0 entrega |
|---|---|
| 1. Cronologia e fases | Motor Temporal + `QueryEngine.by_time` |
| 2. Temas recorrentes | Motor Semântico (embeddings) + `QueryEngine.semantic_search` |
| 3. Padrões emocionais textuais | Motor de Enriquecimento (tipo `OBSERVATION`) + Motor de Hipóteses (sempre com `overinterpretation_risk`) |
| 4. Padrões relacionais | `ONTOLOGY.md` tipo `PERSON` + Motor de Consolidação (evita duplicar a mesma pessoa) |
| 5. Memória e narrativa de si | Product Engine, template `dossie_tematico_v1` |
| 6. Criatividade, poesia e linguagem | Motor Semântico + tipo de entidade `CONCEPT` |
| 7. Tomada de decisão e projetos | `ONTOLOGY.md` tipo `PROJECT` (`status: active/paused/completed/abandoned`) |
| 8. Relação com tecnologia e IAs | `ONTOLOGY.md` tipo `TOOL` + `relation_type: USED_BY` |
| 9. Autorregulação | Motor de Hipóteses + Product Engine (dossiê de autorregulação) |
| 10. Hipóteses longitudinais integradas | Motor de Evidências → Motor de Hipóteses (pipeline completo) |

## 19.2 Produtos Finais Possíveis (herdados do mesmo documento)

| Produto (V8.1) | Template equivalente no Product Engine |
|---|---|
| 1. Atlas Longitudinal V1 | `template_id: atlas_v1` |
| 2. Linha do Tempo | `template_id: timeline_v1` |
| 3. Matriz Longitudinal de Padrões | `template_id: matriz_padroes_v1` |
| 4. Mapa de Autorregulação | `template_id: mapa_autorregulacao_v1` |
| 5. Dossiês de Hipóteses | `template_id: dossie_tematico_v1` |
| 6. Antologia comentada de criatividade | `template_id: antologia_criatividade_v1` (futuro) |
| 7. Painel Local de Consulta | Vault Obsidian + Dataview (Seção 20) |
| 8. Memória Semântica Local/RAG | Motor Semântico (Fase 5) |
| 9. Engine de Autoconhecimento | Query Engine + Motor de Hipóteses combinados |
| 10. Guia de Consulta Futura | Este próprio conjunto de documentos (`BLUEPRINT.md` + `ROADMAP.md` + `docs/`) |

---

# 20. Obsidian como Camada de Visualização (não-canônica)

## 20.1 Higiene do vault
Antes de qualquer integração: resolver o item 18.1 (apagar vault duplicado). O vault oficial é `ALC 2.0/.obsidian`.

## 20.2 Estrutura recomendada dentro do vault
```text
ALC 2.0/
├── products/            ← saída do Product Engine (Markdown gerado, regenerável)
│   ├── atlas/
│   ├── dossies/
│   └── timelines/
└── docs/                ← os specs (podem ser abertos e navegados no Obsidian também)
```
A pasta `products/` deve ser tratada como cache visual: se apagada, o Product Engine a recria integralmente a partir do Core.

## 20.3 Plugins recomendados
- **Dataview** (community plugin) — permite consultar o frontmatter YAML dos Markdown gerados pelo Product Engine (ex.: `confidence_score`, `overinterpretation_risk`) como se fosse um banco de dados, direto no Obsidian. Cada produto gerado deve incluir frontmatter YAML com esses campos para isso funcionar.
- **Local REST API** (community plugin, `coddingtonbear/obsidian-local-rest-api`) — expõe um servidor REST/MCP local (porta 27123/27124) que permite ao Product Engine **escrever diretamente** os arquivos gerados na pasta `products/` do vault, sem precisar manipular arquivos manualmente. Também permite que um agente LLM (via MCP) leia o vault diretamente.

Ver `README.md` para os passos de instalação e configuração.

---

# 21. Agente LLM em Runtime (distinto do Continue)

O Continue é ferramenta de **desenvolvimento** (ajuda a escrever o código do ALC 2.0). O sistema, quando concluído, também precisa de um agente LLM em **runtime** para: (a) assistir o Motor de Enriquecimento (extração de entidades), e (b) formular hipóteses no Motor de Hipóteses. Essas são funções distintas e podem usar modelos diferentes — ver `README.md` Seção "Hardware e escolha de modelos" para a recomendação detalhada, dado que a máquina (Ryzen 5 5600G / 16GB RAM, sem GPU dedicada) tem RAM compartilhada com Postgres+Neo4j rodando em Docker.
