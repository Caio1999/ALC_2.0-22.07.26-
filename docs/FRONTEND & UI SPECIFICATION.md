ALC 2.0 FRONTEND & UI SPECIFICATION

Este documento define o contrato de interface (UI) e as regras arquiteturais para o desenvolvimento de qualquer aplicação front-end (Product Layer) que consuma os dados do ALC 2.0.
Se você é uma IA gerando código front-end para este projeto, você DEVE seguir estas regras estritamente.

========================================================
1. PRINCÍPIO FUNDAMENTAL DO FRONT-END (DUMB UI)
========================================================
O front-end do ALC 2.0 NÃO calcula, NÃO cruza dados, NÃO gera deduções lógicas e NÃO armazena estado persistente da verdade. 
Ele é um consumidor de estados reconstruídos. Toda a lógica de agregação e inferência ocorre exclusivamente no Query Engine. O front-end apenas renderiza o que lhe é entregue.

========================================================
2. CONSUMO DE CAMADAS DE RESPOSTA (API CONTRACT)
========================================================
Toda resposta entregue ao front-end pelo Query Engine virá dividida em três camadas. A interface deve renderizá-las de forma visualmente distinta:

2.1 FACTUAL LAYER (Dados Brutos e Evidências)
- Renderização: Exibição sólida, componentes primários (ex: Cards, Tabelas).
- Regra Visual: Informações desta camada devem ser apresentadas como verdades registradas, sempre acompanhadas de um atalho (link/ícone) para o CoreRecord original (Provenance).

2.2 STRUCTURAL LAYER (Conexões e Grafo)
- Renderização: Elementos de navegação, breadcrumbs, tags de relacionamento (ex: "Associado a", "Parte de").
- Regra Visual: Devem servir como âncoras navegáveis que disparam novas Entity Queries ou Relational Queries.

2.3 DERIVED LAYER (Padrões e Inferências)
- Renderização: Painéis secundários, tooltips, áreas de insights, gráficos agregados.
- Regra Visual: Devem SEMPRE carregar um aviso visual (ex: ícone de lâmpada, cor neutra/desbotada, badge "Gerado") para indicar que é uma agregação ou padrão inferido, não um fato cru.

========================================================
3. UI GUIADA POR CONFIANÇA (CONFIDENCE MAPPING)
========================================================
O Core envia um atributo de `confidence` (0.0 a 1.0) para entidades, eventos e relações. A interface é OBRIGADA a refletir essa incerteza na tela.
Regras de Design System:
- CONFIDENCE 1.0 (Evidência Direta): Texto opaco (100%), estilo normal, marcação de verificação permitida.
- CONFIDENCE 0.7 (Forte Correlação): Texto opaco, mas requer ícone de contexto ou badge indicando "Conexão Inferida".
- CONFIDENCE 0.5 (Inferência Contextual): Opacidade reduzida (ex: 70%), bordas tracejadas em grafos ou timelines, acompanhado de aviso flutuante "Baixa Certeza".
- CONFIDENCE < 0.5 (Incerteza): O front-end deve ocultar por padrão sob um botão "Expandir dados de baixa relevância/certeza".

========================================================
4. ONTOLOGY-DRIVEN COMPONENTS
========================================================
O sistema de design do front-end deve mapear os componentes diretamente para a ONTOLOGIA do ALC 2.0. Não construa telas arbitrárias; construa módulos baseados em tipos:

- [PersonCard]: Deve renderizar obrigatoriamente os metadados `known_aliases`, `primary_role` e `relationship_context`.
- [ProjectTimeline]: Deve mapear e colorir blocos com base no `status` (active, paused, completed, abandoned).
- [EventNode]: Todo componente visual de evento (Interaction, Creation, Decision) deve explicitar visualmente a temporalidade (start_time).

========================================================
5. REGRAS DE ERRO E AUSÊNCIA DE DADOS
========================================================
Se uma Query retornar vazia, o front-end JAMAIS deve renderizar componentes genéricos de "erro de carregamento" (ex: "404 Not Found"). 
A mensagem padrão OBRIGATÓRIA na UI deve ser: "Ausência de evidência no Core para esta consulta ou período." O sistema relata a ausência de registro, não uma falha técnica.

========================================================
FIM DO DOCUMENTO