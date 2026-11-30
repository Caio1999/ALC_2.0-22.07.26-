# MANUAL DO DIRETOR — ALC 2.0 (Arquivo Longitudinal do Caio)

> **USO DESTE DOCUMENTO:** Cole ou anexe este arquivo na primeira mensagem ao iniciar qualquer sessão com IAs (Claude, ChatGPT, Gemini, DeepSeek, Qwen ou CLI). Ele define quem comanda o projeto, o que estamos construindo, o ritmo de entrega e as regras inegociáveis de execução.

---

## 1. QUEM É O PROPRIETÁRIO E COMO AS IAS DEVEM TRABALHAR
- **Papel do Caio:** Idealizador, Diretor do projeto e fornecedor exclusivo das fontes brutas de dados.
- **Não programador:** O Caio **não** escreve nem edita código manualmente e **não** atua como gerente de cronograma. Toda entrega técnica deve vir em comandos de terminal prontos para copiar/colar ou ser executada diretamente pelo agente autorizado.
- **Ritmo por Blocos Verticais / Entregas Concretas:** Evitar micro-passos picotados com excesso de cerimônia manual quando uma fatia vertical coesa puder ser entregue e validada de uma vez, mantendo o escopo focado e trazendo ao Diretor apenas: (a) o que ficou pronto, (b) a evidência prática e (c) a próxima decisão.
- **Automação Total (Zero Tarefas Manuais):** É proibido pedir ao Caio para digitar listas manuais de temas, consultas ou classificações. Extração de temas, benchmarks, validações e pipelines devem ser **100% automatizados** a partir dos dados.
- **Filtro de Ruído Técnico:** Registros que tratam apenas do desenvolvimento/código do próprio ALC não devem contaminar análises pessoais, temáticas ou comportamentais do Caio.

---

## 2. VISÃO E OBJETIVO FINAL DO ALC 2.0 (INEGOCIÁVEL)
- **Ingestão Contínua e Multifonte:** O ALC 2.0 não é um arquivo estático. Novas fontes digitais, de diversos lugares e formatos (históricos antigos, mensageiros, notas, diários, redes sociais, textos/poemas, registros futuros), serão **continuamente ingeridas e integradas** ao longo do tempo.
- **Integração Ponta a Ponta:** Toda nova fonte ingerida deve alimentar de forma incremental e determinística:
  1. **Core Canônico** (PostgreSQL + linhagem/proveniência rastreável e append-only);
  2. **Grafo de Entidades e Relações** (Neo4j);
  3. **Motor de Busca Semântica e Híbrida** (`pgvector` + busca textual/temporal);
  4. **Motores de Evidências, Hipóteses (com hipótese rival obrigatória) e Produtos Regeneráveis** (cobrindo os 10 Eixos / objetivos expandidos).
- **Escala Atual vs. Visão:** Os registros atuais (Daylio e ChatGPT) são apenas a fatia inicial do MVP para validar os motores antes da ingestão contínua das demais fontes.

---

## 3. ALERTA OBRIGATÓRIO DE SINCRONIZAÇÃO E CONFORMIDADE
- **Alerta Proativo ao Diretor:** Sempre que ocorrer uma mudança relevante de estado ou arquitetura, houver necessidade clara de atualizar este manual ou outros documentos de referência/contexto das IAs para manter conformidade, ou for preciso atualizar o banco de notas no **Obsidian**, a IA **deve alertar, avisar e lembrar explicitamente o Caio** na resposta.
- **Não Silenciar Pendências Documentais:** Documentos de referência, logs e handoffs não devem ficar divergentes silenciosamente após mudanças importantes.

---

## 4. REGRAS DE SEGURANÇA, PRIVACIDADE E IMUTABILIDADE
1. **Privacidade Estrita:** Proibido processar em massa dados pessoais reais do corpus em APIs externas/Cloud sem protocolo específico aprovado. Toda leitura, extração de temas e validação semântica roda **100% localmente**.
2. **Imutabilidade de `01_congelado/` e `alc-pause-01`:** Preservar a tag `alc-pause-01` intacta como checkpoint de recuperação; alterações de desenvolvimento seguem apenas nas branches/rotinas autorizadas e com validação registrada.
3. **Sem Alucinação de Estado:** Toda afirmação técnica deve usar as tags `[CONFIRMADO]`, `[OBSERVADO]`, `[HIPÓTESE]` ou `[NÃO VERIFICADO]`. Não declarar gate concluído sem evidência objetiva.
4. **Protocolo de Continuidade:** Toda sessão deve encerrar com o **Handoff padronizado de 10 seções** (`handoff_system/PADRAO_HANDOFF.md`) + campos de sincronização decisória (`AGENTS.md`) pronto para registro no Obsidian (`Ctrl+0` / `HANDOFF.md`).

---

## 5. REFERÊNCIA ORIGINAL DO PROJETO (`01_congelado/README.md`)
# ALC 2.0 — Arquivo Longitudinal do Caio

Um sistema para transformar anos de registros digitais em um Core estruturado de conhecimento, capaz de gerar análises, memória semântica e produtos derivados sob demanda.

> **Hibernação e cold-resume:** o procedimento operacional de retomada está em
> [`docs/OPERATIONAL_RUNBOOK.md`](docs/OPERATIONAL_RUNBOOK.md).

## O que é o ALC?

O **Arquivo Longitudinal do Caio (ALC)** é uma plataforma de inteligência pessoal construída para integrar, organizar e interpretar registros digitais produzidos ao longo de anos.

Seu objetivo não é simplesmente armazenar arquivos, realizar buscas por palavras-chave ou conversar com uma IA. O objetivo do ALC é construir um **Core**: uma representação estruturada, incremental, rastreável e semanticamente organizada da trajetória registrada ao longo do tempo.

Esse Core torna possível consultar o passado, identificar padrões, reconstruir contextos, comparar períodos, acompanhar projetos e gerar diferentes formas de visualização do conhecimento sem depender da estrutura original das fontes.

## Objetivo

O ALC existe para permitir que toda informação produzida ao longo da vida digital possa ser integrada em um único sistema de conhecimento, permitindo reconstruir, com base em evidências: o que foi escrito, perguntado, aprendido, esquecido, repetido, evitado, criado, abandonado, retomado; como projetos evoluíram; como interesses mudaram; como estratégias surgiram e desapareceram; como diferentes fases da vida se relacionam.

O objetivo não é produzir respostas definitivas sobre a pessoa. O objetivo é preservar contexto suficiente para permitir interpretações prudentes, rastreáveis e continuamente revisáveis.

## O que mudou no ALC 2.0

As versões anteriores eram organizadas em torno de produtos intermediários (RIS → Matriz → Atlas → Painéis → Engine). No ALC 2.0 essa lógica foi abandonada. O sistema passa a ser organizado em torno de um único elemento permanente: **o Core.**

RIS, Atlas, Dossiês, Matrizes, Dashboards, Painéis, Timelines e qualquer outro artefato deixam de fazer parte do pipeline obrigatório. Todos passam a ser **produtos derivados**, que podem ser gerados, descartados e regenerados a qualquer momento. O conhecimento continua existindo apenas no Core.

## Filosofia

1. **Existe apenas uma fonte de verdade.** Todo conhecimento do sistema existe exclusivamente no Core. Nenhum produto derivado armazena conhecimento exclusivo.

2. **Produtos são temporários.** RIS, Atlas, Dossiês, Painéis, Dashboards, Relatórios são diferentes formas de visualizar o mesmo conhecimento — se apagados hoje, podem ser reconstruídos amanhã sem perda de informação.

3. **O conhecimento é incremental.** O sistema nunca precisa ser reconstruído do zero. Novos registros apenas ampliam o conhecimento existente.

4. **A arquitetura é estável.** Novas fontes exigem apenas um novo parser, nunca uma mudança de arquitetura.

5. **Os dados originais são preservados.** Nunca resumidos, nunca sobrescritos. Toda transformação acontece sobre cópias estruturadas.

6. **Toda inferência deve possuir evidências.** Nenhuma hipótese existe isoladamente — toda conclusão aponta para os documentos, eventos e limitações que a sustentam, e para as hipóteses rivais ainda plausíveis.

7. **O sistema é independente da IA utilizada.** Modelos de linguagem podem ser substituídos; a arquitetura, não. O conhecimento pertence ao ALC, não ao modelo que o analisa.

## Fluxo Geral

```
Qualquer Fonte → Parser → Normalização → Core → Análise → Produtos
```

Esse fluxo nunca muda, independentemente da origem dos dados. Ver `BLUEPRINT.md` §6 para o diagrama completo de camadas (Ingestão → Consolidação → Enriquecimento → Core → Infraestrutura → Evidências → Temporal/Semântico → Query Engine → Hipóteses → Product Engine → Obsidian).

## Fontes

Google Keep, ChatGPT, Claude, Gemini, WhatsApp, Telegram, Discord, Obsidian, Markdown, TXT, DOCX, PDF, OCR, imagens, áudio, vídeo, Git, histórico de navegação, arquivos locais, e novas fontes futuras. A arquitetura nunca é modificada para acomodar uma nova fonte — apenas um novo parser é desenvolvido (ver `PARSER\_SPECIFICATION.md`).

Catálogo completo e status real de ingestão: `docs/Documentação de Fontes do ALC 2.0.md` e `docs/CORPUS\_INGESTION\_STATUS.md`.

## Objetivos Expandidos (herdados do V8.1)

O ALC 2.0 não descarta a ambição do objetivo expandido do legado V8.1 — ele muda apenas **como** ela é alcançada (infraestrutura reconsultável em vez de documentos fixos). Mapeamento completo eixo-a-eixo em `BLUEPRINT.md` §19.

**10 Eixos de Descoberta:** cronologia e fases; temas recorrentes; padrões emocionais textuais; padrões relacionais; memória e narrativa de si; criatividade/poesia/linguagem; tomada de decisão e projetos; relação com tecnologia e IAs; autorregulação; hipóteses longitudinais integradas.

**10 Produtos Finais possíveis:** Atlas Longitudinal, Linha do Tempo, Matriz Longitudinal de Padrões, Mapa de Autorregulação, Dossiês de Hipóteses, Antologia comentada de criatividade (futuro), Painel Local de Consulta (Obsidian + Dataview), Memória Semântica Local, Engine de Autoconhecimento, e este próprio conjunto de documentos como Guia de Consulta Futura.


## Estrutura Real do Repositório

```
ALC 2.0/  
├── .obsidian/                  ← vault Obsidian (raiz do projeto)  
├── .env                        ← credenciais Docker (nunca commitar)  
├── BLUEPRINT.md                ← arquitetura oficial (fonte de verdade)  
├── README.md                   ← este arquivo  
├── ROADMAP.md                  ← plano de execução por fases  
├── docs/                       ← todas as especificações (.md/.json)  
├── infra/  
│   ├── docker-compose.yml  
│   └── migrations/              ← DDL PostgreSQL versionado (Flyway)
├── raw/                        ← corpus bruto por fonte (nunca commitar)  
├── scripts/                    ← scripts exploratórios/manuais  
├── snapshot/                   ← auditorias pontuais de árvore/estado  
├── src/  
│   ├── core/                   ← schema\_models.py (contratos Pydantic)  
│   ├── parser/                 ← Fase 1  
│   ├── products/                ← Fase 8  
│   └── query/                  ← Fase 6  
├── tests/                      ← suíte pytest  
├── .continue/  
│   ├── config.yaml  
│   └── rules/01-alc-architecture.md  
└── venv/                       ← nunca commitar
```

## Setup Local

1. **Docker**: `docker compose -f infra/docker-compose.yml --env-file .env up -d postgres neo4j` sobe PostgreSQL+pgvector e Neo4j+APOC. O `--env-file .env` é obrigatório neste setup — sem ele, o Compose não carrega `POSTGRES\_PASSWORD`/`NEO4J\_PASSWORD` automaticamente e os bancos sobem com senha em branco.

2. **`.env`**: use [`.env.example`](.env.example) como o template somente dos nomes de configuração. Defina valores locais para `POSTGRES\_PASSWORD` e `NEO4J\_PASSWORD`; eles nunca são commitados e são recriados, não copiados, durante recovery.

3. **Python (cold-resume atual)**: crie um `venv` e instale primeiro a base: `pip install -r requirements-core.txt`. Instale capacidades opcionais somente depois da base: semântica com `pip install -r requirements-semantic-01b.txt`; Explorer com `pip install -r requirements-explorer.txt`.

4. **Schema PostgreSQL novo**: após o PostgreSQL ficar saudável, execute `docker compose -f infra/docker-compose.yml --env-file .env --profile migrations run --rm flyway migrate` e depois o mesmo comando trocando `migrate` por `validate`. Flyway é o único proprietário do DDL versionado em `infra/migrations/`; `baselineOnMigrate` permanece `false`.

5. **Banco PostgreSQL existente**: não execute `migrate` diretamente. Com backup verificado e autorização operacional, execute `./scripts/postgres_migrations.ps1 -Action preflight` e, somente se ele passar, `./scripts/postgres_migrations.ps1 -Action adopt`. O fluxo explícito registra baseline `1`, aplica V2 e valida; ele não é parte do bootstrap desta remediação.

6. **Verificação Python**: rode `pytest tests/test\_schema.py -v` — todos os testes devem passar antes de escrever qualquer parser novo.

## ALC Explorer V0 (local)

Instale a superfície local com `pip install -r requirements-explorer.txt` e execute `python -m uvicorn src.explorer.app:app --host 127.0.0.1 --port 8765`. O V0 renderiza Overview, Browse Records e Record Detail factuais a partir do PostgreSQL, em sessão read-only; não oferece API JSON, hipóteses ou inferências. PostgreSQL e Neo4j são publicados somente em `127.0.0.1` pelo Compose.

## Continue (VS Code) — desenvolvimento assistido por IA

`ROADMAP.md` e `BLUEPRINT.md` são as fontes que o Continue deve carregar automaticamente a cada sessão via `.continue/rules/01-alc-architecture.md` — você não precisa colar nada manualmente. Use `/fase` ou `/convergencia` (definidos em `.continue/config.yaml`) para um checkpoint explícito.

**Nota de transparência:** o Continue foi adquirido pela Cursor em junho de 2026; a v2.0.0 (19/06/2026) é a última versão lançada e o repositório está read-only, mas a extensão continua 100% funcional e local-first.

## Hardware e escolha de modelos

Com Ryzen 5 5600G / 16GB RAM DDR4 dual-channel / sem GPU dedicada, a RAM é compartilhada com Postgres+Neo4j em Docker. Essa restrição, confirmada na prática ao planejar as Fases 3 (Motor de Enriquecimento) e 7 (Motor de Hipóteses), inviabiliza rodar uma LLM generativa local em runtime com qualidade suficiente para extração de entidades/relações e formulação de hipóteses sem (a) competir por RAM com os dois bancos já em execução, ou (b) aceitar um modelo pequeno/quantizado demais para a nuance metodológica exigida pelo `docs/HYPOTHESIS\_AND\_INFERENCE\_FRAMEWORK.md` (rival hypothesis obrigatório, confidence auditável, não-oracularidade).

A partir de 2026-07-16, o projeto adota o **Plano Misto**: a IA é dividida por onde cada função roda, não por qual delas é "mais importante".

**Permanece 100% local, sempre:**

- Parsers (Fase 1) e Motor de Consolidação (Fase 2) — determinísticos, sem LLM em nenhuma etapa (`docs/PARSER\_SPECIFICATION.md` §20 — Regras de Determinismo e Zips Aninhados).

- O Core em si: `raw/`, PostgreSQL, Neo4j, `.env` — nada disso depende de rede para existir ou ser consultado.

- Embeddings (Fase 5) — modelo leve (família MiniLM/BGE-small) via `sentence-transformers` em CPU.

- Autocomplete no Continue (dev) — `qwen2.5-coder:1.5b` via Ollama.

- Autocomplete no Continue continua sendo o único papel do Continue garantido 100% local (ver "Passa a usar API Cloud" abaixo para chat/edição/agente, atualizado em 2026-07-19).

**Passa a usar API Cloud (free tier), a partir desta revisão:**

- Enriquecimento (Fase 3) — extração assistida de entidades/relações sobre texto já normalizado pelo parser.

- Formulação de hipóteses (Fase 7) — geração assistida sobre resultados do Motor de Evidências + Query Engine, sempre com **revisão humana obrigatória** antes de aceitar qualquer `Hypothesis` gerada (checklist de `docs/HYPOTHESIS\_AND\_INFERENCE\_FRAMEWORK.md`, inalterado).

- **Chat/edição/agente no Continue (dev), a partir de 2026-07-19** — `qwen3:7b-instruct-q4\_K\_M` local mostrou-se lento demais para uso interativo no editor; migrado para OpenRouter free tier: `tencent/hy3:free`, `poolside/laguna-xs-2.1:free`, `cohere/north-mini-code:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`. Autocomplete permanece `qwen2.5-coder:1.5b` local (latência crítica nesse papel). **Risco**: as 4 entradas compartilham uma única API key da OpenRouter, sujeita ao limite de conta de 50 requisições/dia (1000/dia com US\$10 em créditos) e 20/minuto fixo — ver `ROADMAP.md` ("Uso do Continue por Fase") e `docs/GOVERNANCE\_LOG.md` (2026-07-19).

Essas duas fases passam a chamar a LLM generativa através de um módulo abstrato único, `src/core/model\_provider.py`, em vez de falar diretamente com Ollama. Isso isola o resto do sistema da escolha de provedor: trocar de API Cloud, ou voltar a um modelo local se o hardware mudar (upgrade de RAM, GPU dedicada), é uma mudança de configuração dentro desse módulo — nunca uma mudança de arquitetura ou de contrato de dados (`Evidence`/`Hypothesis` continuam Pydantic e validados do mesmo jeito, independente de quem gerou o texto que os originou).

**Por que isso não viola o Princípio 4.7 (Local-first) do `BLUEPRINT.md`:** o princípio afirma que serviços externos nunca são dependência estrutural. O Core continua íntegro, consultável e reconstruível 100% offline mesmo que a API Cloud fique permanentemente indisponível — as Fases 3 e 7 simplesmente pausam; nenhum dado já persistido depende da API para continuar existindo. A LLM cloud é uma ferramenta de processamento substituível, não o banco de dados nem a fonte de verdade.

**O que o Local-first *não* cobre — política provisória:** enviar texto do corpus a uma API externa durante as Fases 3 e 7 é uma mudança real de superfície de exposição de dados, independente de a arquitetura permanecer local-first em termos de armazenamento. Enquanto não houver protocolo específico aprovado, fica bloqueado somente o processamento em massa de dados pessoais reais por LLM cloud ou outro serviço externo. Continuam permitidos leitura e análise local, testes unitários, mocks, fixtures sintéticas, inspeção estática e exemplos anonimizados expressamente aprovados; essa permissão não autoriza o processamento do corpus pessoal real. Nenhum provedor ou protocolo cloud é escolhido nesta revisão.

**Estado real de implementação:** `src/core/model\_provider.py` deixou de ser um placeholder — `CloudLLMProvider` já executa a chamada HTTP real via SDK `openai`, e `src/core/enrichment.py` (`EnrichmentEngine`) implementa extração e persistência transacional no Neo4j, com testes unitários e integração de um registro. O `ENRICHMENT_SYSTEM_PROMPT` está alinhado aos 9 tipos de entidade e 10 tipos de relação de `docs/ONTOLOGY.md`, mas esse alinhamento ainda não possui enforcement completo após a resposta: os conjuntos canônicos declarados no módulo não são aplicados para rejeitar tipos fora da Ontologia antes da persistência. A execução em massa contra o corpus completo também não está confirmada. Portanto, a Fase 3 permanece parcial; Enrichment não é gate obrigatório do próximo MVP.

**Dependências Python e variáveis de ambiente da Fase 3 (conforme lido no código, 2026-07-18):**

- Dependências adicionais: `openai` (SDK usado por `src/core/model\_provider.py`) e `python-dotenv` (carrega o `.env` em `scripts/run\_phase3\_enrichment.py` e `scripts/test\_phase3\_integration.py`), além de `psycopg2` e `neo4j` (driver oficial), já usadas no restante do Core.
- `LLM\_API\_KEY` — chave única, lida por `CloudLLMProvider` quando instanciado sem argumentos (usada por `scripts/test\_phase3\_integration.py`).
- `LLM\_API\_KEYS` — **plural**, lida apenas por `scripts/run\_phase3\_enrichment.py` (orquestrador em massa): lista de chaves separadas por vírgula, uma por worker/thread.
- `LLM\_BASE\_URL` — default `https://openrouter.ai/api/v1` em `CloudLLMProvider`; o orquestrador de massa usa `https://api.groq.com/openai/v1` como default próprio.
- `LLM\_MODEL` — default `gpt-3.5-turbo` em `CloudLLMProvider`; o orquestrador de massa usa `llama-3.1-70b-versatile` como default próprio (Groq).

Papéis de modelo, todos organizados por fase e ferramenta:

- **Autocomplete no Continue** → `qwen2.5-coder:1.5b`, local via Ollama — latência importa mais que qualidade aqui.

- **Chat/edição/agente no Continue** → API Cloud free tier via OpenRouter (`tencent/hy3:free`, `poolside/laguna-xs-2.1:free`, `cohere/north-mini-code:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`), desde 2026-07-19 — ferramenta de desenvolvimento, não faz parte do runtime do ALC, mas deixou de ser 100% local (ver "Hardware e escolha de modelos" acima). Autocomplete continua `qwen2.5-coder:1.5b` local.

- **Enriquecimento em runtime (Fase 3)** → API Cloud (free tier) via `src/core/model\_provider.py` — ver Plano Misto acima.

- **Formulação de hipóteses em runtime (Fase 7)** → API Cloud (free tier) via `src/core/model\_provider.py`, **sempre com revisão humana obrigatória** antes de aceitar qualquer `Hypothesis` gerada, seguindo o checklist de `docs/HYPOTHESIS\_AND\_INFERENCE\_FRAMEWORK.md`. Isso já está alinhado com o próprio `ROADMAP.md`, que classifica essas fases como "autonomia baixa, revisão humana obrigatória" — a mudança de modelo local para cloud não reduz essa exigência, só adiciona ao escopo da revisão humana a checagem de quais dados foram efetivamente enviados.

- **Compensação de limitações do modelo (local ou cloud)** → a hipótese rival obrigatória e alguns enums, como `system\_status`, status de `Hypothesis` e `overinterpretation\_risk`, são validados pelos contratos Pydantic e por testes. Tipos ontológicos de `Entity`/`Event`/`Relation` e ranges numéricos de confiança ainda não possuem enforcement completo; portanto, não é correto afirmar que toda saída inválida é rejeitada automaticamente.

Essas são funções distintas do sistema (Continue = ferramenta de desenvolvimento, agora também misto desde 2026-07-19; agente de runtime = parte do próprio ALC, ver `BLUEPRINT.md` §21, misto desde 2026-07-16) e podem usar modelos/provedores diferentes sem contradição arquitetural — nenhuma das duas funções depende da outra.


## Obsidian — visualização local (não-canônica)

O vault Obsidian nunca é fonte de verdade — é um visualizador do Product Engine (`BLUEPRINT.md` §9.1, §20). Estrutura recomendada:

```
ALC 2.0/  
├── products/            ← saída do Product Engine (Markdown gerado, regenerável)  
│   ├── atlas/  ├── dossies/  └── timelines/  
└── docs/                ← os specs, navegáveis também no Obsidian
```

**Plugins:**

- **Dataview** — consulta o frontmatter YAML dos produtos gerados (`confidence\_score`, `overinterpretation\_risk`, `hypothesis\_id`, `generated\_at`) como um banco de dados dentro do Obsidian.

- **Local REST API** (`coddingtonbear/obsidian-local-rest-api`) — expõe um servidor REST/MCP local (portas 27123/27124) para o Product Engine escrever direto na pasta `products/`, e para um agente LLM ler o vault via MCP.

A pasta `products/` é cache visual: se apagada, o Product Engine a recria integralmente a partir do Core.

## O que você vai ter ao final

Toda saída interpretativa do sistema — nunca uma afirmação categórica — é um objeto `Hypothesis` com:

- `statement` (a hipótese em linguagem natural);

- `confidence\_score` + `confidence\_basis` (auditável, nunca um número arbitrário);

- `supporting\_evidence` (lista de objetos `Evidence`, cada um apontando para um `core\_record\_id` real);

- `rival\_hypothesis` **obrigatório** (nenhuma hipótese existe sem uma alternativa considerada e explicada);

- `overinterpretation\_risk` (`low`/`medium`/`high` — automaticamente `medium`+ para estado emocional, traço ou causalidade simples);

- `revision\_history` (nunca sobrescrita silenciosa quando uma hipótese é contestada por evidência nova).

Isso é visível tanto via query direta ao Query Engine quanto nos produtos Markdown gerados no Obsidian (frontmatter YAML consultável via Dataview). Ver `docs/HYPOTHESIS\_AND\_INFERENCE\_FRAMEWORK.md` para a especificação completa e `src/core/schema\_models.py` para o contrato Pydantic.

## Privacidade e Segurança

Sistema local-first: nada sai da máquina do usuário por padrão. `raw/` e `.env` nunca são versionados (`.gitignore`), e o Core (PostgreSQL + Neo4j) permanece íntegro e consultável sem serviço externo. O Plano Misto admite LLM cloud como ferramenta substituível para Enrichment e hipóteses, mas a política provisória acima bloqueia processamento em massa de dados pessoais reais enquanto não houver protocolo específico aprovado. Testes locais, mocks, fixtures sintéticas e exemplos anonimizados expressamente aprovados não autorizam processamento do corpus pessoal real. Um cenário futuro de API exposta/múltiplos usuários está especificado em `docs/SECURITY\_AND\_API\_SPECIFICATION.md`, mas não faz parte do escopo atual.

## Papel da Inteligência Artificial

A IA participa do ALC como ferramenta de processamento e desenvolvimento: normalização, extração de entidades/eventos, resumos, relacionamentos, respostas, produtos derivados, desenvolvimento de novos componentes. A IA **não define** a arquitetura do ALC — trabalha sobre especificações previamente definidas em `BLUEPRINT.md`.

## Regra Fundamental

**Toda informação entra pelo mesmo pipeline, torna-se parte do Core, e qualquer produto é apenas uma visualização temporária desse Core.**

