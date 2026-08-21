# ALC 2.0 QUERY ENGINE SPECIFICATION

Este documento define o funcionamento do Query Engine do ALC.

O Query Engine é a camada responsável por transformar o Core em respostas estruturadas, trajetórias, padrões e reconstruções de conhecimento.

Ele NÃO altera dados. Ele NÃO ingere dados. Ele NÃO cria novos `CoreRecords`. Ele apenas navega, interpreta e projeta o Core.

========================================================
## 1. PRINCÍPIO FUNDAMENTAL
========================================================
O Query Engine não responde perguntas. Ele reconstrói estados do Core.

Toda resposta é derivada diretamente de: `CoreRecords`, relações, eventos, entidades, estrutura temporal e embeddings semânticos (ver Seção 3.6).

Nenhuma resposta pode existir sem rastreabilidade.

========================================================
## 2. MODELO DE CONSULTA
========================================================
Toda query no ALC é composta por até 5 dimensões:

- **2.1 Entidades** — Quem está envolvido?
- **2.2 Tempo** — Quando ocorreu?
- **2.3 Eventos** — O que aconteceu?
- **2.4 Relações** — Como isso se conecta ao resto do sistema?
- **2.5 Significado** — O que é semanticamente parecido, mesmo sem menção literal? (ver Seção 3.6)

========================================================
## 3. TIPOS DE QUERIES
========================================================
> Nomenclatura de implementação (Blueprint §10.9, módulo `src/query/`): cada tipo abaixo corresponde a um método público do `QueryEngine`.

### 3.1 Entity Query — `QueryEngine.by_entity(...)`
Consulta centrada em entidades. Exemplo: "todas as interações envolvendo X"; "histórico de entidade Y".

### 3.2 Event Query — parte de `QueryEngine.by_time(...)` / `by_relation(...)`
Consulta centrada em eventos. Exemplo: "eventos de decisão entre 2023–2025"; "sequência de interações".

### 3.3 Temporal Query — `QueryEngine.by_time(...)`
Consulta baseada em tempo. Exemplo: "o que aconteceu em março de 2024"; "evolução ao longo de 2 anos".

### 3.4 Relational Query — `QueryEngine.by_relation(...)`
Consulta baseada em conexões no grafo. Exemplo: "como X se conecta com Y"; "quais entidades influenciam Z".

### 3.5 Hybrid Query
Combinação de múltiplas dimensões. Exemplo: "como o uso de substância X evoluiu em períodos de estresse social".

### 3.6 Semantic Query — `QueryEngine.semantic_search(...)` *(antes ausente desta especificação)*
Consulta por similaridade de significado, não por menção literal de entidade/tempo/relação. Usa os embeddings gerados no Motor Semântico (Blueprint §10.6) e armazenados na coluna `embedding` (`pgvector`, `infra/migrations/V1__initial_core_schema.sql`).

- Entrada: texto livre ou vetor de consulta.
- Execução: `similarity search` (`ivfflat`/`hnsw`, a definir na Fase 5 do `ROADMAP.md`) sobre `content.normalized_text`.
- Combinável com filtros das demais dimensões (busca híbrida full-text + vetorial) — é o que torna uma Hybrid Query (3.5) possível na prática.
- Resultado sempre aponta para `core_record_id`, nunca gera texto solto sem referência.

========================================================
## 4. QUERY RESOLUTION PIPELINE
========================================================
Toda query passa por:

1. **Parse Intent** — identificação do tipo de consulta (incluindo se é semântica).
2. **Entity Resolution** — mapeamento de termos → entidades do Core.
3. **Temporal Resolution** — mapeamento de períodos.
4. **Graph Traversal** — exploração de relações no Core Engine.
5. **Semantic Retrieval** — busca vetorial via `pgvector`, quando a query envolve a Seção 3.6.
6. **Event Aggregation** — construção de sequência de eventos relevantes.
7. **Context Reconstruction** — reconstrução de estado coerente.
8. **Output Generation** — formatação da resposta.

========================================================
## 5. GRAPH TRAVERSAL RULES
========================================================
O Query Engine navega o Core como um grafo. Regras: nunca atravessar nós sem relação explícita ou inferível; priorizar edges com maior confidence; limitar profundidade por relevância; evitar loops semânticos; manter rastreabilidade de caminho.

========================================================
## 6. TEMPORAL RECONSTRUCTION
========================================================
O sistema pode reconstruir estados passados do Core: estado de entidades em determinado momento, relações válidas naquele período, eventos ocorridos antes/depois. Tempo não é apenas filtro — é dimensão ativa do grafo.

========================================================
## 7. CONFIDENCE WEIGHTING
========================================================
Toda resposta deve considerar confidence:
- `1.0` → evidência direta
- `0.7` → forte correlação
- `0.5` → inferência contextual
- `<0.5` → não deve influenciar resposta principal

Respostas devem priorizar caminhos de alta confiança.

========================================================
## 8. INFERENCE RULES
========================================================
Inferências são permitidas apenas quando: baseadas em múltiplos `CoreRecords`; rastreáveis no grafo ou na busca semântica; não contradizem evidências existentes.

Tipos permitidos: padrão, correlação, estrutura temporal, similaridade semântica.

Nunca permitido: criação de fatos novos; substituição de eventos; redefinição de entidades.

========================================================
## 9. MEMORY RECONSTRUCTION
========================================================
O Query Engine pode reconstruir memória longitudinal: trajetória de entidades, evolução de eventos, ciclos comportamentais, padrões repetitivos. Isso é derivado, nunca armazenado.

========================================================
## 10. ANSWER FORMATION MODEL
========================================================
Respostas devem ser construídas em três camadas:

- **10.1 Factual Layer** — baseado diretamente em `CoreRecords`.
- **10.2 Structural Layer** — conexões entre entidades e eventos.
- **10.3 Derived Layer** — padrões e interpretações, sempre representados como objeto `Hypothesis` (ver `HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md`), nunca como texto interpretativo solto.

========================================================
## 11. CONTRADICTION HANDLING
========================================================
Quando há conflito no Core: não escolher uma verdade absoluta; apresentar múltiplas versões; priorizar por confidence e evidência; manter rastreabilidade.

========================================================
## 12. OUTPUT RULES
========================================================
Toda resposta deve: ser rastreável ao Core; respeitar temporalidade; indicar incerteza quando existir; evitar extrapolação sem evidência.

========================================================
## 13. QUERY OPTIMIZATION
========================================================
O Query Engine deve: reduzir escopo quando possível; priorizar subgrafos relevantes; evitar varredura total do Core; usar índices temporais, de entidade e vetoriais (`idx_core_records_timestamp`, `idx_core_records_source`, `idx_core_records_type`, futuro índice `ivfflat`/`hnsw`).

========================================================
## 14. FAILURE MODES
========================================================
Falhas comuns: entidade não encontrada; ausência de eventos relevantes; baixa conectividade no grafo; nenhum resultado acima do limiar de similaridade semântica.

Resposta padrão: declarar "Ausência de evidência no Core para esta consulta"; sugerir reconstrução parcial; nunca inventar dados.

========================================================
## 15. REGRA FUNDAMENTAL
========================================================
O Query Engine não interpreta o mundo livremente. Ele reconstrói estados consistentes do mundo registrado.

========================================================
## 16. OBJETIVO FINAL
========================================================
Permitir que o ALC funcione como: memória consultável; grafo temporal de conhecimento; motor de busca semântica; sistema de reconstrução de contexto; motor de análise longitudinal — sem perder rastreabilidade, sem quebrar consistência, sem criar fatos artificiais.
