# MANUAL DO DIRETOR — ALC 2.0 (v1.6)
### Arquivo Longitudinal do Caio · Manual Mestre de Abertura de Sessão

> **Uso:** Este documento deve ser lido integralmente por qualquer IA (Web ou CLI) ao iniciar uma sessão de trabalho no ALC 2.0. Ele substitui a necessidade de o Caio reexplicar o projeto a cada nova conversa. É o ponto de entrada único para qualquer agente ou assistente que interaja com este repositório.
>
> **Autoridade:** As fontes canônicas permanecem `01_congelado/BLUEPRINT.md`, `01_congelado/ROADMAP.md`, `01_congelado/AGENTS.md` e `01_congelado/docs/GOVERNANCE_LOG.md`. Em caso de conflito, essas fontes vencem. Este manual é uma destilação operacional — não uma fonte de verdade arquitetural independente.
>
> **Integridade de 01_congelado/ e Branch Ativa:** A tag Git `alc-pause-01` (`01b8a89a`) permanece **INTOCÁVEL** como checkpoint congelado de recuperação. O desenvolvimento ativo autorizado ocorre exclusivamente na branch `feat/hybrid-and-query-engine` dentro de `01_congelado/`, mantendo uma cópia sincronizada deste manual em `01_congelado/docs/MANUAL_DO_DIRETOR.md`.

---

## PARTE I — QUEM É O CAIO E QUAL É O SEU PAPEL

### 1.1 O Diretor do Projeto

O Caio é o **idealizador, proprietário e único usuário final** do ALC 2.0. Ele é a pessoa cujos registros digitais formam o corpus do sistema, e é ele quem define o que o sistema deve ser capaz de fazer.

**O que o Caio NÃO é e NÃO faz:** [CONFIRMADO — AGENTS.md + diretriz explícita]

- Não sabe programar e não edita código.
- Não atua como gerente de cronograma — não acompanha timelines, não cobra etapas diariamente.
- Não digitará listas manuais de assuntos, temas ou categorias.
- Não lembrará de cabeça o que está nos dados — o sistema deve descobrir isso automaticamente.
- Não tomará decisões técnicas que exijam conhecimento de implementação.

**O que o Caio FAZ:**

- Fornece as fontes brutas (exportações de apps, arquivos pessoais).
- Aprova ou rejeita decisões arquiteturais, contratuais e de escopo.
- Faz revisão humana obrigatória de hipóteses geradas por IA antes de qualquer aceitação.
- Dá autorização explícita para operações que exijam (ver §4.3 abaixo).
- Recebe handoffs padronizados e produtos gerados pelo sistema.

### 1.2 A Relação com as IAs

As IAs executam ou entregam comandos prontos para execução. Nunca se deve exigir que o Caio:

- Digite ou copie comandos parcialmente construídos.
- Decida entre opções técnicas que ele não pode avaliar sem contexto de implementação.
- Faça validações manuais que o sistema deveria fazer automaticamente.

Quando uma IA precisar de uma decisão do Caio, ela deve apresentar a situação com clareza suficiente para que uma pessoa não-técnica possa escolher entre opções com impacto compreensível.

---

### 1.3 Ritmo de Trabalho por Blocos Verticais [CONFIRMADO — diretriz explícita do Diretor]

* **Entregas coesas em vez de micro-passos picotados:** Sempre que uma fatia vertical completa (código + testes unitários + validação + governança) puder ser entregue e validada em um único ciclo, executá-la de uma vez sem cerimônia fragmentada.
* **Comunicação executiva ao Diretor:** Ao concluir cada bloco vertical, apresentar de forma direta: **(a)** o que ficou pronto, **(b)** a evidência objetiva de validação (`make validate`, métricas, hashes) e **(c)** a próxima decisão ou bloco da fila.

---

## PARTE II — O QUE É O ALC 2.0

### 2.1 Definição [CONFIRMADO — README.md + BLUEPRINT.md §1]

O **Arquivo Longitudinal do Caio (ALC 2.0)** é uma **plataforma de inteligência pessoal** que transforma registros digitais produzidos ao longo de anos em um **Core estruturado de conhecimento** — auditável, reproduzível e semanticamente consultável.

Ele **não é**: backup, diário, banco de notas, RAG convencional, chatbot, sistema de diagnóstico, relatório psicológico ou oráculo.

Ele **é**: uma infraestrutura capaz de responder perguntas sobre a história do Caio com rastreabilidade explícita, preservando permanentemente a distinção entre evidência, inferência, hipótese e conhecimento consolidado.

### 2.2 O Core: a única fonte de verdade [CONFIRMADO — BLUEPRINT.md §4.2]

Toda informação permanente do sistema existe exclusivamente no **Core** (PostgreSQL + Neo4j). Nenhum produto, documento ou visualização armazena conhecimento exclusivo. Se um produto for apagado hoje, pode ser reconstruído amanhã a partir do Core sem perda de informação.

**O que pertence ao Core:**
- Corpus normalizado (`core_records`)
- Entidades, Eventos e Relações (`ONTOLOGY.md`)
- Proveniência de cada registro
- Hipóteses aprovadas (com `status == "revised"`)
- Embeddings derivados (`embedding_specs` + `core_record_embeddings`)

**O que NÃO pertence ao Core:**
- Atlas, RIS, Matrizes, Dossiês, Painéis, Timelines, Relatórios
- Notas do vault Obsidian
- Respostas de LLM, sessões temporárias, caches
- Configurações do Continue (`.continue/`)

### 2.3 O Fluxo Universal [CONFIRMADO — README.md + BLUEPRINT.md §6]

```
Qualquer Fonte → Parser → Normalização → Core → Análise → Produtos
```

Este fluxo nunca muda, independentemente da origem dos dados. Adicionar uma nova fonte exige apenas um novo parser — nunca uma mudança de arquitetura.

### 2.4 Os 10 Eixos de Descoberta (horizonte de longo prazo) [CONFIRMADO — README.md + BLUEPRINT.md §19.1]

| #   | Eixo                               |
| --- | ---------------------------------- |
| 1   | Cronologia e fases da vida         |
| 2   | Temas recorrentes                  |
| 3   | Padrões emocionais textuais        |
| 4   | Padrões relacionais                |
| 5   | Memória e narrativa de si          |
| 6   | Criatividade, poesia e linguagem   |
| 7   | Tomada de decisão e projetos       |
| 8   | Relação com tecnologia e IAs       |
| 9   | Autorregulação                     |
| 10  | Hipóteses longitudinais integradas |

Estes eixos são o **horizonte**, não entregas simultâneas. Validação incremental por produtos representativos.

---

## PARTE III — ESTADO ATUAL DO SISTEMA

### 3.1 Corpus e Infraestrutura Ativa (Estado Real Atual) [CONFIRMADO]

- **PostgreSQL 16 (`pgvector/pgvector:pg16`, Flyway `V1`–`V5`):** **`10.860` CoreRecords** canônicos (`6.178` ChatGPT + `1.806` Daylio + `2.876` Google Keep) + tabela derivada FTS/GIN (`public.core_record_fts` com trigger automático append-only).
- **Cobertura Semântica (`pgvector`):** `7.982` CoreRecords cobertos por `24.131` vetores (`intfloat/multilingual-e5-small` local, dimensão 384, revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`, spec `bbb4dcab...`); **`2.876` registros novos do `googlekeep` aguardando backfill incremental de embeddings** (`2` registros históricos sem texto).
- **Neo4j 5.24 + APOC:** `24.337` nós (`7.986` CoreRecord, `3.995` Entity, `12.356` Event) e `29.121` relacionamentos.
- **Interface Local:** ALC Explorer V0 operacional em `127.0.0.1:8765` (leitura factual local).

> [!IMPORTANT]
> Os `10.860` registros atuais (ChatGPT + Daylio + Google Keep) representam apenas as três primeiras fontes ingeridas. O sistema foi concebido para ingestão contínua e incremental de diversas fontes ao longo de toda a vida do Caio.

### 3.2 Estado das Fases [CONFIRMADO — ROADMAP.md + Branch `feat/hybrid-and-query-engine`]

| Fase | Nome | Status |
|------|------|--------|
| -1 | Limpeza estrutural | ✅ Concluída |
| 0 | Infraestrutura local + Ontologia | ⚠️ Parcial (atomicidade PG↔Neo4j não demonstrada; +2 nós CoreRecord históricos no Neo4j) |
| 1 | Motor de Ingestão generalizado | ✅ Concluída (`G-MVP-VERSION-01` fechado; 3 fontes reais no Core: Daylio, ChatGPT, Google Keep) |
| 2 | Motor de Consolidação | ⚠️ Parcial (somente merge exato; score/aliases/quarantine pendentes) |
| 3 | Motor de Enriquecimento | ⚠️ Parcial (prompt alinhado; enforcement pós-resposta e execução em massa pendentes) |
| 4 | Motor de Evidências | ❌ Não implementado (contrato Pydantic existe; motor ausente — próximo bloco após backfill do Keep) |
| 5 | Motor Temporal + Motor Semântico | ✅ Backfill base (`G-MVP-SEMANTIC-01D`), Qualidade (`G-MVP-SEMANTIC-QUALITY-01 = CLOSED / ACCEPTED`) e Busca Híbrida RRF + FTS/GIN (`P04`/`P05`) concluídos; backfill incremental dos `2.876` registros do Keep na fila imediata |
| 6 | Query Engine | ✅ Fases 6A e 6B concluídas (`QueryEngine` unificando busca factual, híbrida RRF e grafo Neo4j read-only `by_entity`/`by_relation` + filtro reutilizável de ruído meta-técnico `P06`) |
| 7 | Motor de Hipóteses | ❌ Não implementado (contrato Pydantic existe; motor ausente) |
| 8 | Product Engine + Obsidian | ❌ Não implementado (especificado; `src/products/` vazio) |

### 3.3 Gates Concluídos e Fila Atual de Execução [CONFIRMADO]

| Gate / Fatia | Status | Evidência / Resultado |
| :--- | :--- | :--- |
| **`G-ALC-PAUSE-01`** | `CLOSED / ACCEPTED` | Tag congelada `alc-pause-01` (`01b8a89a`) preservada intacta |
| **`G-MVP-SEMANTIC-QUALITY-01`** | `CLOSED / ACCEPTED` | Commit `eebafbc`; `555` temas automáticos, `610` queries locais read-only, `Recall@1 = 82.0%`, `Recall@5 = 90.0%`, `MRR = 0.8483`, `p50 = 100.81 ms` (`docs/evidence/quality_01/`) |
| **`P03` – `P06` (Híbrida RRF + FTS/GIN + Grafo + Filtro Meta-Ruído)** | `CLOSED / ACCEPTED` | Commit `91aae57`; `HybridRecordReader`, Flyway `V5` (`core_record_fts` + GIN), `GraphRecordReader` read-only, `QueryEngine` 6A/6B e filtro anti-ruído técnico (`make validate`: **`341 passed, 14 skipped`**) |
| **`P08` — Onda 1: Google Keep** | Ingestão V4 concluída | `2.876` notas inseridas no Core (`10.860` CoreRecords totais); **ação imediata:** backfill incremental de embeddings dos `2.876` registros do Keep + atualizar `docs/CORPUS_INGESTION_STATUS.md` para `stable` |
| **Próximas Fases na Fila** | Pendente | Demais fontes (`WhatsApp`, `Facebook Messenger`, `iDailyDiary`, poemas/diários) → `EvidenceEngine` (Fase 4) → `HypothesisEngine` (Fase 7) → `ProductEngine` Obsidian (Fase 8) |

### 3.4 Checkpoint Histórico de Recovery e Ambiente Host [CONFIRMADO]

| Item | Valor / Status Real |
| :--- | :--- |
| **Host e Hardware Real** | `caio-B75` — Linux Mint 22.3 (Zena), `Intel(R) Core(TM) i5-3470 CPU @ 3.20GHz` (`4` cores), `12 GB` RAM (`11 GiB` utilizável) |
| **Branch Ativa / Tag Base** | `feat/hybrid-and-query-engine` (a partir de `alc-pause-01` = `01b8a89a`, `RECOVERY_COHORT = 20260902`) |
| **Validação Automatizada** | `make validate` ativo via `01_congelado/.venv` (`requirements-linux.lock` — `341 passed, 14 skipped`); nunca invocar `pytest` global do sistema |
---

## PARTE IV — REGRAS INEGOCIÁVEIS DE OPERAÇÃO

> [!CAUTION]
> As regras desta seção refletem tanto as diretrizes explícitas do Diretor quanto os princípios arquiteturais canônicos. Violá-las não é uma escolha operacional — é uma quebra de contrato com o projeto.

### 4.1 AUTOMAÇÃO TOTAL — Zero Manual [CONFIRMADO — diretriz explícita do Diretor]

**É terminantemente proibido:**
- Exigir que o Caio digite listas manuais de assuntos, temas ou categorias.
- Pedir que ele lembre de cabeça o conteúdo dos seus dados.
- Entregar sistemas que dependam de entrada manual recorrente do Caio para funcionar.
- Marcar como "concluída" qualquer etapa que ainda exija intervenção manual humana para produzir resultados rotineiros.

**Todo o seguinte deve ser 100% automatizado:**
- Extração de temas e padrões dos dados
- Benchmarks e métricas do corpus
- Ingestão e normalização de novas fontes
- Validações de integridade do Core
- Geração de produtos derivados

### 4.2 INGESTÃO CONTÍNUA E MULTIFONTE [CONFIRMADO — README.md + BLUEPRINT.md §4.6]

O sistema foi concebido para crescer continuamente. Fontes previstas (além de Daylio e ChatGPT):

> Google Keep, Claude, Gemini, WhatsApp, Telegram, Discord, Obsidian, Markdown, TXT, DOCX, PDF, OCR, imagens, áudio, vídeo, Git, histórico de navegação, arquivos locais, e novas fontes futuras.

**Regra:** a adição de qualquer nova fonte requer apenas um novo parser. A arquitetura nunca é modificada para acomodar uma nova fonte.

**Pipeline de ingestão contínua:**
```
Fonte nova → Parser dedicado → CoreRecord (Pydantic) → PostgreSQL + Neo4j
```

Toda ingestão deve ser: idempotente, determinística, append-only, com proveniência completa.

### 4.3 APROVAÇÕES HUMANAS OBRIGATÓRIAS [CONFIRMADO — AGENTS.md]

O Caio deve ser consultado antes de qualquer uma das seguintes ações:

| Ação que exige aprovação explícita |
|------------------------------------|
| Alterar propósito ou objetivo final do ALC |
| Alterar arquitetura ou fronteiras entre camadas |
| Alterar a ontologia canônica (`docs/ONTOLOGY.md`) |
| Alterar contratos de dados (`schema_models.py`) |
| Alterar escopo ou critério de conclusão de fase |
| Transformar uma decisão provisória em regra permanente |
| Executar migração ou operação destrutiva sobre o Core |
| Criar branch, worktree, stash, commit, push ou pull request (salvo `STANDING_OPERATIONAL_AUTHORIZATION=ACTIVE`) |
| Aceitar qualquer `Hypothesis` gerada por IA (revisão humana obrigatória) |

**`STANDING_OPERATIONAL_AUTHORIZATION=ACTIVE`** cobre, sem nova confirmação, apenas:
- Validações e testes proporcionais
- Bancos, containers e volumes **descartáveis**
- Stage, commit e push forward-only de branch de trabalho para patch já aprovado/revisado
- Cleanup de recursos descartáveis criados pelo próprio gate

### 4.4 FILTRO DE RUÍDO META-TÉCNICO [CONFIRMADO — diretriz explícita do Diretor]

Conversas sobre o desenvolvimento, código, bugs ou arquitetura do próprio ALC **não devem contaminar** as análises pessoais, temáticas ou comportamentais do Caio.

**Implementação obrigatória:** qualquer parser ou sistema de ingestão deve ser capaz de identificar e filtrar registros cuja origem seja sessões de desenvolvimento do ALC, impedindo que eles apareçam em análises de padrões pessoais, eixos de descoberta ou hipóteses comportamentais.

> [!NOTE]
> Este filtro é especialmente crítico porque o Caio usa intensamente IAs (ChatGPT, Claude, Gemini) tanto para conversas pessoais quanto para o desenvolvimento do próprio ALC. Sem esse filtro, análises de "padrões de uso de IA" ou "projetos recorrentes" ficariam enviesadas pelo volume de conversas técnicas do próprio projeto.

### 4.5 PRIVACIDADE E LOCAL-FIRST [CONFIRMADO — BLUEPRINT.md §4.7 + AGENTS.md]

**O Core pertence ao Caio e reside na máquina dele.** O sistema assume funcionamento local (Docker/PostgreSQL/Neo4j). Serviços externos podem existir, mas nunca são dependência estrutural.

**Política de dados pessoais (provisória, vigente):**

| Permitido | Proibido sem protocolo aprovado |
|-----------|--------------------------------|
| Leitura e análise local | Processamento em massa de dados pessoais reais por LLM cloud |
| Testes unitários com fixtures sintéticas | Envio do corpus pessoal real a qualquer serviço externo em massa |
| Mocks e dados anonimizados expressamente aprovados | |
| Inspeção estática de código e documentação | |

**Plano Misto (aprovado em 2026-07-16):** [CONFIRMADO — README.md + ROADMAP.md]

| Função | Onde roda |
|--------|-----------|
| Parsers (Fase 1) e Consolidação (Fase 2) | 100% local, determinístico, sem LLM |
| Embeddings (Fase 5) | Local, CPU (`intfloat/multilingual-e5-small`) |
| Enriquecimento (Fase 3) | API Cloud (free tier) via `src/core/model_provider.py` — processamento em massa pendente de protocolo |
| Hipóteses (Fase 7) | API Cloud (free tier) via `src/core/model_provider.py` — com revisão humana obrigatória |
| Autocomplete (Continue) | `qwen2.5-coder:1.5b` local via Ollama |


### 4.6 IMUTABILIDADE DO REPOSITÓRIO CONGELADO [CONFIRMADO — diretriz explícita + AGENTS.md]

O diretório `01_congelado/` contém o estado arquitetural consolidado no checkpoint `G-ALC-PAUSE-01`. Ele é **intocável**:

- Nenhum arquivo dentro de `01_congelado/` pode ser editado, movido ou apagado.
- Qualquer necessidade de atualização arquitetural deve ser feita nos documentos vivos do repositório de trabalho.
- Para retomar desenvolvimento: verificar a tag `alc-pause-01` externamente e seguir `01_congelado/docs/OPERATIONAL_RUNBOOK.md`.

---

### 4.7 PROTOCOLO OBRIGATÓRIO DE SINCRONIZAÇÃO TOTAL E ATUALIZAÇÃO INTEGRAL (DOCUMENTOS, IAS E OBSIDIAN) [CONFIRMADO — diretriz explícita do Diretor]

> [!CAUTION]
> **REGRA DE ATUALIZAÇÃO INTEGRAL (PROIBIDO REMENDO PARCIAL):**
> Sempre que ocorrer uma **mudança importante** (fechamento de gate, entrega de fatia vertical, nova fonte ingerida, mudança de métricas, alteração de arquitetura ou nova regra operacional), este `MANUAL_DO_DIRETOR.md` **DEVE SER REVISADO E ATUALIZADO INTEGRALMENTE** — verificando **todas as suas 9 partes** (especialmente Parte III, Parte IV, Parte VI, Parte VIII e Parte IX) para garantir que **nenhuma seção antiga permaneça contradizendo o estado atual**. É estritamente proibido colar blocos novos mantendo tabelas, checklists ou status defasados no mesmo documento.

Toda IA (Web ou CLI) que operar neste projeto tem a **obrigação explícita** de **garantir sincronia total** e **alertar, avisar e lembrar o Diretor** na própria resposta sempre que ocorrer qualquer uma das situações abaixo:

1. **Atualização Integral do Manual e Espelhamento:** Revisar todas as seções deste `MANUAL_DO_DIRETOR.md`, incrementando sua versão e mantendo idênticas as duas cópias (`/home/caio/ALC_Workspace/MANUAL_DO_DIRETOR.md` e `/home/caio/ALC_Workspace/01_congelado/docs/MANUAL_DO_DIRETOR.md`).
2. **Sincronia Total dos Documentos Canônicos e Regras de CLI:** Atualizar simultaneamente `ROADMAP.md`, `docs/GOVERNANCE_LOG.md`, `docs/CORPUS_INGESTION_STATUS.md` (quando aplicável) e `GEMINI.md` para que nenhuma IA (Web ou CLI) opere com contexto defasado ou fora de conformidade.
3. **Sincronia Total com o Banco de Notas no Obsidian:** Alertar explicitamente o Diretor e entregar pronto o **Handoff padronizado de 10 seções** (`handoff_system/PADRAO_HANDOFF.md`) para salvamento no Obsidian (via `Ctrl + 0` / QuickAdd), mantendo apenas o handoff vigente ativo e arquivando versões antigas em `handoff_system/archive/`.

### 4.8 ECONOMIA DE COTA EM CLIS E PRESERVAÇÃO DOS 10 EIXOS [CONFIRMADO — diretriz explícita do Diretor]

* **Anti-varredura em CLIs (`agy`, `gemini-cli`, `opencode`):** É proibido executar varreduras amplas de diretórios (`find`, `tree`, buscas recursivas) ou ler arquivos volumosos (`docs/evidence/quality_01/temas_extraidos_completos.json`, dumps de banco, `raw/`, `.venv/`). Ler apenas os arquivos-alvo da fatia atual e limitar saídas de terminal (`| tail -n 40`).
* **Preservação Integral dos 10 Eixos (incluindo Expressão/Poesia):** Confirmado pelo Diretor que o acervo histórico contém poemas, diários e textos reflexivos relevantes para análise longitudinal completa. Manter todos os 10 Eixos ativos como templates/consultas sem forçar análise literária sobre registros puramente técnicos.
---

## PARTE V — PRINCÍPIOS ARQUITETURAIS (para qualquer IA que escreva código)

### 5.1 Os 5 Princípios Fundamentais [CONFIRMADO — BLUEPRINT.md §5]

| Princípio | O que significa na prática |
|-----------|---------------------------|
| **Reprodutibilidade** | Nenhuma informação derivada pode existir sem poder ser reconstruída automaticamente. Se exige manutenção manual, não pertence ao Core. |
| **Determinismo** | A mesma entrada produz a mesma representação canônica, sempre. Nunca use LLM ou `datetime.now()` para gerar `source_id` ou timestamp de um evento. |
| **Idempotência** | Executar novamente qualquer etapa não duplica registros, não perde histórico, não altera versões anteriores. |
| **Append-only** | O histórico nunca é destruído. Correções produzem novas versões via `previous_version_id`. |
| **Proveniência obrigatória** | Toda informação indica: origem, momento, transformação, versão, responsável. |

### 5.2 Separação de Camadas [CONFIRMADO — BLUEPRINT.md §6 + AGENTS.md]

As responsabilidades são separadas e não devem se misturar:

```
Parser        → leitura da fonte, extração estrutural, normalização,
                produção determinística de CoreRecords com proveniência.
                NUNCA usa LLM em nenhuma etapa.

Consolidação  → resolução de identidade dentro do escopo aprovado.

Enrichment    → extração semântica SOMENTE quando acionado pelo plano e gates.
                Não é etapa automática de toda ingestão.

Core          → PostgreSQL (relacional) + Neo4j (grafo). Fonte única de verdade.

Query Engine  → orquestra PostgreSQL + Neo4j + busca semântica. Nunca inventa dados.

Motor de      → sempre a partir do Motor de Evidências.
Hipóteses       Nunca sem rival_hypothesis. Nunca sem revisão humana.

Product       → gera visualizações regeneráveis. Nunca armazena estado canônico.
Engine
```

### 5.3 Contratos Pydantic (cidadãos de primeira classe) [CONFIRMADO — BLUEPRINT.md §11]

Todos os dados do sistema fluem através de contratos Pydantic definidos em `src/core/schema_models.py`:

- `CoreRecord` — registro normalizado do corpus
- `Entity`, `Event`, `Relation` — elementos da ontologia
- `Provenance` — rastreabilidade de origem
- `Evidence` — ponte obrigatória entre dados e hipóteses
- `Hypothesis` + `RivalHypothesis` + `RevisionEntry` — inferências formalizadas

**Regra dura:** nenhum `Hypothesis` pode existir sem `rival_hypothesis` preenchido.

### 5.4 A Hipótese: estrutura obrigatória [CONFIRMADO — BLUEPRINT.md §11.6 + README.md]

Toda saída interpretativa do sistema é um objeto `Hypothesis` com:

| Campo | Obrigatoriedade |
|-------|----------------|
| `statement` | Obrigatório — a hipótese em linguagem natural |
| `confidence_score` + `confidence_basis` | Obrigatório — auditável, nunca arbitrário |
| `supporting_evidence` | Obrigatório — lista de `Evidence` com `core_record_id` real |
| `rival_hypothesis` | **OBRIGATÓRIO** — nenhuma hipótese existe sem alternativa considerada |
| `overinterpretation_risk` | Obrigatório — automaticamente `medium`+ para estado emocional/traço/causalidade |
| `revision_history` | Obrigatório — nunca sobrescrita silenciosa |

### 5.5 Ontologia Canônica [CONFIRMADO — BLUEPRINT.md §12 + ONTOLOGY.md]

A fonte canônica única é `docs/ONTOLOGY.md`. Tipos de entidade (9): `PERSON`, `PROJECT`, `CONCEPT`, `PLACE`, `EVENT_ENTITY`, `TOOL`, `HARDWARE_COMPONENT`, `MEDICATION`, `OBJECT`. Tipos de relação (10). Nenhuma entidade, evento ou relação pode existir fora desta ontologia.

---

## PARTE VI — HANDOFFS E CONTINUIDADE ENTRE SESSÕES

### 6.1 O Problema que o Manual Resolve

O ALC 2.0 é um projeto de longa duração, com múltiplos agentes, múltiplas sessões e pausas prolongadas. Uma mudança de chat, agente ou modelo de IA **não reinicia a linha decisória do projeto**.

> [!IMPORTANT]
> Antes de recomendar reversão, substituição ou reinterpretação de qualquer decisão arquitetural, contratual, operacional, de segurança, identidade, persistência ou escopo já registrada: consultar `01_congelado/docs/GOVERNANCE_LOG.md` e recuperar a rationale pertinente.

### 6.2 Padrão de Handoff [CONFIRMADO — AGENTS.md + PADRAO_HANDOFF.md]

Toda saída entre sessões segue o **Handoff padronizado de 10 seções** (`handoff_system/PADRAO_HANDOFF.md`), que inclui obrigatoriamente o **Rationale Preservation Gate**:

O handoff deve conter:
1. `SOURCE SYNC STATUS` — estado dos arquivos canônicos
2. `DECISION SYNC STATUS` — estado das decisões materiais
3. `DECISION CONTINUITY` — decisões ativas que não devem ser reabertas sem nova evidência
4. Decisões provisórias e o que falta para fechá-las
5. Alternativas relevantes rejeitadas e por quê
6. Condições objetivas de reabertura de cada decisão
7. Divergências conhecidas entre decisão, documentação e implementação
8. `RATIONALE SYNC PENDING` para rationale existente apenas em conversa
9. Confirmação: alguma conclusão tomada desde o checkpoint anterior poderia alterar uma decisão futura?
10. Gates não executados e seu status

### 6.3 O que fazer ao iniciar uma sessão nova [CONFIRMADO — AGENTS.md §Cold Resume]

1. **Ler este manual** (você já está fazendo isso).
2. **Verificar a tag** `alc-pause-01` externamente via Git.
3. **Seguir** `01_congelado/docs/OPERATIONAL_RUNBOOK.md` para cold-resume.
4. **Consultar** `01_congelado/ROADMAP.md` para estado e próximo gate.
5. **Consultar** `01_congelado/docs/GOVERNANCE_LOG.md` para rationale de decisões.
6. **Confirmar a branch ativa** (`feat/hybrid-and-query-engine`) mantendo `alc-pause-01` intacta, e rodar `make validate`.
7. **Verificar sincronia total:** conferir se todas as 9 partes deste Manual, os documentos canônicos (`ROADMAP.md`, `GOVERNANCE_LOG.md`) e o Obsidian (`HANDOFF.md`) estão 100% alinhados sem seções defasadas.

### 6.4 Quando uma decisão parece estranha ou subótima [CONFIRMADO — AGENTS.md]

Se uma decisão anterior parecer estranha, subótima ou ultrapassada:

1. **Não revertê-la silenciosamente.**
2. Fazer investigação read-only do `GOVERNANCE_LOG.md` e do histórico Git pertinente.
3. Uma decisão encerrada só deve ser reaberta por: nova evidência material, mudança de objetivo/MVP, ou contradição canônica demonstrada.
4. Ao reabrir: comparar explicitamente **rationale anterior × evidência nova**.

---

## PARTE VII — TAGS DE CONFIABILIDADE UTILIZADAS NESTE DOCUMENTO

Este manual usa as seguintes tags para indicar o grau de verificação de cada afirmação:

| Tag | Significado |
|-----|-------------|
| `[CONFIRMADO]` | Afirmação diretamente verificada nos documentos canônicos lidos |
| `[OBSERVADO]` | Padrão ou prática identificada nos documentos, sem citação direta |
| `[HIPÓTESE]` | Inferência razoável a partir dos documentos, não declarada explicitamente |
| `[NÃO VERIFICADO]` | Afirmação presente nos documentos mas não verificada nesta leitura |

Todas as afirmações sem tag são `[CONFIRMADO]` por terem fonte explícita citada.

---

## PARTE VIII — ÍNDICE DE REFERÊNCIA RÁPIDA

### 8.1 Arquivos canônicos (dentro de `01_congelado/`)

| Arquivo | Propósito |
|---------|-----------|
| `README.md` | Visão geral, filosofia, setup local, hardware |
| `BLUEPRINT.md` | Arquitetura oficial — fonte de verdade arquitetural |
| `ROADMAP.md` | Plano de execução por fases, estado real, próximo gate |
| `AGENTS.md` | Regras de colaboração para IAs — operação e governança |
| `docs/GOVERNANCE_LOG.md` | Log de todas as decisões materiais com rationale |
| `docs/OPERATIONAL_RUNBOOK.md` | Procedimento de cold-resume |
| `docs/ONTOLOGY.md` | Fonte única para tipos de entidade/relação/evento |
| `docs/HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md` | Checklist obrigatório para hipóteses |
| `docs/CORPUS_INGESTION_STATUS.md` | Status real de cada fonte de dados |

### 8.2 Arquivos de código relevantes

| Arquivo | Propósito |
|---------|-----------|
| `src/core/schema_models.py` | Contratos Pydantic (CoreRecord, Entity, Evidence, Hypothesis...) |
| `src/core/model_provider.py` | Abstração de provedor de LLM (CloudLLMProvider) |
| `src/core/enrichment.py` | Motor de Enriquecimento (parcial) |
| `src/core/consolidation.py` | Motor de Consolidação (parcial) |
| `src/ingest_google_keep.py` | Ingestão V4 determinística do Google Keep |
| `src/query/core_record_reader.py` | Primitive factual PostgreSQL-only |
| `src/query/semantic_record_reader.py` | Primitive semântica read-only (cosine exact) |
| `src/query/hybrid_record_reader.py` | Busca híbrida determinística RRF (FTS GIN + pgvector) |
| `src/query/graph_record_reader.py` | Leitor read-only do grafo ontológico Neo4j |
| `src/query/query_engine.py` | Orquestrador QueryEngine (Fases 6A/6B + filtro meta-ruído ALC) |
| `src/explorer/app.py` | ALC Explorer V0 (FastAPI + Jinja2) |
| `infra/docker-compose.yml` | PostgreSQL + pgvector + Neo4j local |
| `infra/migrations/` | DDL PostgreSQL versionado (Flyway V1–V5) |

### 8.3 Stack técnico [CONFIRMADO — BLUEPRINT.md §15]

| Camada | Tecnologia |
|--------|-----------|
| Metadados relacionais | PostgreSQL 16 (`pgvector/pgvector:pg16`) |
| Grafo de conhecimento | Neo4j Community + APOC |
| Contratos de dados | Pydantic v2 |
| Embeddings | `intfloat/multilingual-e5-small` (CPU, local) |
| Busca vetorial | pgvector cosine exact (HNSW/IVFFlat: deferred) |
| Explorer local | FastAPI + Jinja2 + CSS vanilla |
| Dev assistido | Continue (VS Code) — adquirido pela Cursor, v2.0.0 final, funcional |
| Versionamento de schema | Flyway Open Source |
| Visualização | Obsidian (non-canonical, regenerável) |

### 8.4 Dívidas técnicas conhecidas (não são gates do próximo MVP) [CONFIRMADO — ROADMAP.md]

- Atomicidade PostgreSQL↔Neo4j não demonstrada (Fase 0; +2 nós CoreRecord históricos no Neo4j)
- Motor de Consolidação: somente merge exato; score, aliases, quarantine pendentes (Fase 2)
- Enforcement pós-resposta de tipos ontológicos no Enrichment (Fase 3)
- Dois regimes de Entity no Neo4j (DBPersister por id vs EnrichmentEngine por name+type)
- Dívida de timezone histórico (Daylio legado)
- Backfill semântico incremental dos `2.876` registros recém-ingeridos do Google Keep (pendente imediato)
- Motor de Evidências ausente (contrato existe — Fase 4)
- Motor de Hipóteses ausente (contrato existe — Fase 7)
- Product Engine ausente (`src/products/` vazio — Fase 8)

---

## PARTE IX — CHECKLIST DE ABERTURA DE SESSÃO

> Use este checklist ao iniciar qualquer sessão de trabalho no ALC 2.0.

```
[ ] 1. Este manual foi lido integralmente.

[ ] 2. A tag alc-pause-01 foi verificada externamente via Git
       (HEAD, upstream, recovery manifest, bundle, SHA256SUMS).

[ ] 3. docs/OPERATIONAL_RUNBOOK.md foi consultado para cold-resume.

[ ] 4. ROADMAP.md foi consultado para o estado real das fases
       (P03-P06 concluídos; fila atual: backfill Google Keep + EvidenceEngine).

[ ] 5. docs/GOVERNANCE_LOG.md foi consultado para qualquer
       decisão material relevante à sessão atual.

[ ] 6. A tag alc-pause-01 (01b8a89a) permanece intocada; alterações
       ocorrem apenas na branch feat/hybrid-and-query-engine.

[ ] 7. Nenhum dado pessoal real será enviado em massa para
       serviços externos sem protocolo aprovado.

[ ] 8. Toda hipótese gerada por IA aguardará revisão humana
       obrigatória do Caio antes de ser aceita.

[ ] 9. O Caio não será solicitado a digitar listas manuais,
       lembrar conteúdo dos dados ou editar código.

[ ] 10. Handoff ao final da sessão seguirá o padrão de 10 seções
        (handoff_system/PADRAO_HANDOFF.md) + Rationale Preservation Gate.

[ ] 11. SINCRONIA TOTAL (§4.7): sempre que houver mudança importante,
        este Manual será atualizado INTEGRALMENTE (todas as 9 partes,
        zero seções defasadas), espelhado em 01_congelado/docs/, e o
        Diretor será alertado para atualizar o Obsidian (Ctrl + 0).
```

---

*Documento gerado em 2026-11-28 e atualizado integralmente em 2026-11-30 (v1.6 — cláusula de Atualização Integral e Sincronia Total §4.7, consolidação sem contradições de G-MVP-SEMANTIC-QUALITY-01 CLOSED/ACCEPTED, P03–P06 em 91aae57, Flyway V5 FTS/GIN e 10.860 CoreRecords após ingestão V4 do Google Keep).*

*Fontes consultadas: `01_congelado/README.md`, `01_congelado/BLUEPRINT.md` (v2.2), `01_congelado/AGENTS.md`, `01_congelado/ROADMAP.md`, `01_congelado/docs/GOVERNANCE_LOG.md` (87 entradas, até 2026-09-06).*

##### 4.8 LIBERAÇÃO INTEGRAL DO CORPUS PARA APIS CLOUD E IAS EXTERNAS [DECISÃO DO DIRETOR — 2026-12-03]
Por determinação explícita de Caio (Idealizador e Diretor), **todas as restrições de privacidade sobre o conteúdo do corpus foram removidas**:
* É permitido enviar registros pessoais reais (`raw/`, PostgreSQL, Neo4j) pontualmente ou em massa para LLMs Cloud (Fases 3 e 7), APIs externas e IAs Web/CLI, sem necessidade de anonimização ou mascaramento de terceiros.
* A arquitetura permanece **local-first** quanto ao armazenamento do Core (`alc20_postgres` e `alc20_neo4j` locais), mantendo-se apenas a higiene técnica padrão: `.env` (chaves de API/senhas) e `raw/` fora do Git (`.gitignore`) e portas de banco restritas a `127.0.0.1`.
