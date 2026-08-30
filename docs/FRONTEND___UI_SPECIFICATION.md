# ALC 2.0 FRONTEND & UI SPECIFICATION

> **Nota de escopo (checkpoint 2026-08-29):** `G-MVP-EXPLORER-00` aprovou o
> **ALC Explorer V0** como milestone local, single-user e read-only, após o
> fechamento de `G-MVP-VERSION-01`. V0 não exige antecipar o Query Engine
> completo: ele pode renderizar somente o que primitives/read services factuais
> atuais demonstram. O front-end/API completo e a Product Layer continuam
> futuros e incrementais; Obsidian permanece camada não-canônica de
> visualização de produtos regeneráveis. Esta especificação não transforma sua
> totalidade em requisito imediato.

> **Arquitetura V0 canonicalizada (Slice 0, 2026-08-29):** FastAPI + Jinja2 +
> CSS vanilla; sem React/Vue/Next/Streamlit/Django/Node, framework JS, CDN ou
> runtime externo. O boundary é `PostgreSQL -> CoreRecordReader/read primitives
> -> ExplorerReadService -> FastAPI routes -> Jinja templates`; SQL fica somente
> no read layer. V0 é PostgreSQL-only, usa conexão read-only por request, bind
> default `127.0.0.1`, apenas GET/HEAD e nenhuma API JSON separada. As três
> telas são Overview, Browse Records e Record Detail; lineage só aparece quando
> `previous_version_id` persistido existir. Isto não cria frontend neste Slice.

> **Checkpoint de implementação V0 (Slice 5, 2026-08-29):** Slices 1–5 foram
> concluídos e validados contra PostgreSQL local em sessão read-only e HTTP
> `127.0.0.1`; Overview, Browse, Detail, lookup por `source_id` e lineage
> persistido funcionam sem Neo4j e sem API JSON. As seções futuras de
> Structural/Derived/confidence permanecem futuras.

Este documento define o contrato evolutivo de interface (UI). V0 é factual e
read-only; as regras de Structural/Derived e de um front-end completo passam a
valer somente quando os motores que as sustentam existirem.

========================================================
## 1. PRINCÍPIO FUNDAMENTAL DO FRONT-END (DUMB UI)
========================================================
O Explorer/front-end do ALC 2.0 NÃO calcula, NÃO cruza dados, NÃO gera
deduções lógicas e NÃO armazena estado persistente da verdade. Ele é um
consumidor de estados reconstruídos: V0 consome primitives/read services
factuais existentes; agregação, structural, evidence, semantic e inferência
somente aparecem quando os respectivos motores/Query Engine as fornecerem. A
UI apenas renderiza o que lhe é entregue.

========================================================
## 2. CONSUMO DE CAMADAS DE RESPOSTA (API CONTRACT FUTURO)
========================================================
O contrato completo do Query Engine prevê três camadas
(`QUERY_ENGINE_SPECIFICATION.md` §10). A interface deve renderizá-las de forma
visualmente distinta quando estiverem disponíveis; V0 renderiza apenas a camada
factual demonstrada.

### 2.1 Factual Layer (Dados Brutos e Evidências)
Exibição sólida, componentes primários (ex.: Cards, Tabelas). Informações desta camada devem ser apresentadas como verdades registradas, sempre acompanhadas de um atalho (link/ícone) para o `CoreRecord` original (Provenance).

### 2.2 Structural Layer (Conexões e Grafo)
Elementos de navegação, breadcrumbs, tags de relacionamento (ex.: "Associado a", "Parte de"). Devem servir como âncoras navegáveis que disparam novas Entity Queries ou Relational Queries.

### 2.3 Derived Layer (Padrões e Inferências)
Painéis secundários, tooltips, áreas de insights, gráficos agregados. Devem SEMPRE carregar um aviso visual (ex.: ícone de lâmpada, cor neutra/desbotada, badge "Gerado") indicando que é uma agregação/`Hypothesis`, não um fato cru.

========================================================
## 3. UI GUIADA POR CONFIANÇA (CONFIDENCE MAPPING FUTURO)
========================================================
O Core envia um atributo de `confidence` (0.0 a 1.0) para entidades, eventos e relações. A interface é OBRIGADA a refletir essa incerteza na tela.

- **Confidence 1.0** (Evidência Direta): texto opaco (100%), estilo normal, marcação de verificação permitida.
- **Confidence 0.7** (Forte Correlação): texto opaco, mas requer ícone de contexto ou badge indicando "Conexão Inferida".
- **Confidence 0.5** (Inferência Contextual): opacidade reduzida (ex.: 70%), bordas tracejadas em grafos ou timelines, aviso flutuante "Baixa Certeza".
- **Confidence < 0.5** (Incerteza): oculto por padrão sob um botão "Expandir dados de baixa relevância/certeza".

========================================================
## 4. ONTOLOGY-DRIVEN COMPONENTS (FUTURO)
========================================================
O sistema de design do front-end deve mapear os componentes diretamente para a ontologia do ALC 2.0 (`ONTOLOGY.md`). Não construir telas arbitrárias; construir módulos baseados em tipos:

- `[PersonCard]`: deve renderizar obrigatoriamente `known_aliases`, `primary_role` e `relationship_context`.
- `[ProjectTimeline]`: deve mapear e colorir blocos com base no `status` (`active`, `paused`, `completed`, `abandoned`).
- `[EventNode]`: todo componente visual de evento (`INTERACTION`, `CREATION`, `DECISION`) deve explicitar visualmente a temporalidade (`start_time`).

========================================================
## 5. REGRAS DE ERRO E AUSÊNCIA DE DADOS
========================================================
Se uma query retornar vazia, o front-end JAMAIS deve renderizar componentes genéricos de "erro de carregamento" (ex.: "404 Not Found").

Mensagem padrão OBRIGATÓRIA: **"Ausência de evidência no Core para esta consulta ou período."** O sistema relata a ausência de registro, não uma falha técnica.

========================================================
FIM DO DOCUMENTO
