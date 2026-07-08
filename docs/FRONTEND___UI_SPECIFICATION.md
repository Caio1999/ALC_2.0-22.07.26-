# ALC 2.0 FRONTEND & UI SPECIFICATION

> **Nota de escopo (adicionada nesta revisão de convergência):** este
> documento especifica um **front-end web** consumindo uma API do Query
> Engine. Nenhuma fase do `ROADMAP.md` (Fases -1 a 8) inclui construir esse
> front-end ou a API que ele consumiria — o `BLUEPRINT.md` §20 define o
> **vault Obsidian + plugin Dataview** como a camada de visualização atual e
> suficiente (Markdown com frontmatter YAML, sem servidor web próprio). Trate
> este documento como **especificação para uma camada futura e opcional**;
> as regras de design abaixo (mapeamento de confidence, três camadas de
> resposta, ausência de evidência) continuam corretas e devem ser
> reaproveitadas se essa UI for construída algum dia — só não são um passo
> pendente do Roadmap atual.

Este documento define o contrato de interface (UI) e as regras arquiteturais para o desenvolvimento de uma eventual aplicação front-end (Product Layer) que consuma os dados do ALC 2.0.
Se você é uma IA gerando código front-end para este projeto, você DEVE seguir estas regras estritamente — e confirmar antes que essa camada foi de fato solicitada e adicionada ao `ROADMAP.md` como fase própria.

========================================================
## 1. PRINCÍPIO FUNDAMENTAL DO FRONT-END (DUMB UI)
========================================================
O front-end do ALC 2.0 NÃO calcula, NÃO cruza dados, NÃO gera deduções lógicas e NÃO armazena estado persistente da verdade.
Ele é um consumidor de estados reconstruídos. Toda a lógica de agregação e inferência ocorre exclusivamente no Query Engine. O front-end apenas renderiza o que lhe é entregue.

========================================================
## 2. CONSUMO DE CAMADAS DE RESPOSTA (API CONTRACT)
========================================================
Toda resposta entregue ao front-end pelo Query Engine viria dividida em três camadas (`QUERY_ENGINE_SPECIFICATION.md` §10). A interface deve renderizá-las de forma visualmente distinta:

### 2.1 Factual Layer (Dados Brutos e Evidências)
Exibição sólida, componentes primários (ex.: Cards, Tabelas). Informações desta camada devem ser apresentadas como verdades registradas, sempre acompanhadas de um atalho (link/ícone) para o `CoreRecord` original (Provenance).

### 2.2 Structural Layer (Conexões e Grafo)
Elementos de navegação, breadcrumbs, tags de relacionamento (ex.: "Associado a", "Parte de"). Devem servir como âncoras navegáveis que disparam novas Entity Queries ou Relational Queries.

### 2.3 Derived Layer (Padrões e Inferências)
Painéis secundários, tooltips, áreas de insights, gráficos agregados. Devem SEMPRE carregar um aviso visual (ex.: ícone de lâmpada, cor neutra/desbotada, badge "Gerado") indicando que é uma agregação/`Hypothesis`, não um fato cru.

========================================================
## 3. UI GUIADA POR CONFIANÇA (CONFIDENCE MAPPING)
========================================================
O Core envia um atributo de `confidence` (0.0 a 1.0) para entidades, eventos e relações. A interface é OBRIGADA a refletir essa incerteza na tela.

- **Confidence 1.0** (Evidência Direta): texto opaco (100%), estilo normal, marcação de verificação permitida.
- **Confidence 0.7** (Forte Correlação): texto opaco, mas requer ícone de contexto ou badge indicando "Conexão Inferida".
- **Confidence 0.5** (Inferência Contextual): opacidade reduzida (ex.: 70%), bordas tracejadas em grafos ou timelines, aviso flutuante "Baixa Certeza".
- **Confidence < 0.5** (Incerteza): oculto por padrão sob um botão "Expandir dados de baixa relevância/certeza".

========================================================
## 4. ONTOLOGY-DRIVEN COMPONENTS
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
