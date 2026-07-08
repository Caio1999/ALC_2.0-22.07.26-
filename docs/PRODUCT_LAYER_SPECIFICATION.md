# ALC 2.0 PRODUCT LAYER SPECIFICATION

Este documento define a camada de produtos do ALC.

Produtos são interfaces derivadas do Core Engine. Eles NÃO armazenam dados próprios. Eles NÃO modificam o Core. Eles NÃO possuem verdade independente.

Todo produto é uma projeção do Core.

========================================================
## 1. PRINCÍPIO FUNDAMENTAL
========================================================
Produtos são views temporárias do Core. Se o Core for destruído, todos os produtos podem ser regenerados integralmente. Nenhum produto contém conhecimento exclusivo.

========================================================
## 2. DEFINIÇÃO DE PRODUTO
========================================================
Um produto é qualquer estrutura derivada do Core que organiza, visualiza ou interpreta dados para um propósito específico. Produtos podem ser: analíticos, visuais, narrativos, exploratórios, interativos.

Mecanismo técnico de geração: ver `PRODUCT_GENERATION_ENGINE.md` (templates declarativos, não código dedicado por produto).

========================================================
## 3. TIPOS DE PRODUTOS
========================================================
> Correção desta revisão: esta lista estava incompleta em relação ao mapeamento oficial do Blueprint §19.2 — faltavam Matriz de Padrões e Mapa de Autorregulação, que já existem como `template_id` no `PRODUCT_GENERATION_ENGINE.md`.

### 3.1 RIS (Research Intelligence System)
Produto analítico de investigação. Análise profunda de temas, exploração de entidades e eventos, síntese estruturada baseada no Core. Não contém dados próprios.

### 3.2 Atlas
Mapa estrutural do conhecimento. Visualização de entidades e relações, clusters semânticos, navegação no grafo do Core. `template_id: atlas_v1`.

### 3.3 Dossiê
Produto narrativo estruturado. Reconstrução detalhada de histórico de entidades, organização temporal de eventos, explicação contextual baseada no Core. `template_id: dossie_tematico_v1`.

### 3.4 Dashboard
Produto analítico quantitativo. Métricas derivadas do Core, contagem de eventos, frequência de entidades, padrões temporais.

### 3.5 Timeline
Produto temporal. Ordenação cronológica de eventos, reconstrução de sequência histórica, visualização de evolução. `template_id: timeline_v1`.

### 3.6 Mapa de Relações
Produto gráfico de grafo. Visualização de relações entre entidades, pesos e conexões, caminhos e clusters.

### 3.7 Matriz de Padrões *(antes ausente desta seção)*
Produto analítico de recorrência. Cruza tipos de entidade/evento ao longo do tempo para expor padrões repetidos, sempre lastreados em `Hypothesis` com `rival_hypothesis`. `template_id: matriz_padroes_v1`.

### 3.8 Mapa de Autorregulação *(antes ausente desta seção)*
Produto de apoio à reflexão informada — nunca prescritivo (ver trava metodológica em `HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md` §6). `template_id: mapa_autorregulacao_v1`.

========================================================
## 4. REGRAS GERAIS DOS PRODUTOS
========================================================
Todo produto deve: ser derivado exclusivamente do Core; ser regenerável a qualquer momento; não armazenar dados originais; respeitar confiança dos dados; manter rastreabilidade até `CoreRecords`.

========================================================
## 5. PIPELINE DE GERAÇÃO DE PRODUTOS
========================================================
1. Query no Core Engine
2. Extração de subgrafo relevante
3. Agregação de dados
4. Transformação para formato do produto
5. Renderização

Nenhum produto acessa fontes diretamente. Pipeline completo (incluindo `ProductTemplate`) em `PRODUCT_GENERATION_ENGINE.md`.

========================================================
## 6. ESTADO EFÊMERO DOS PRODUTOS
========================================================
Produtos são: não persistentes por padrão; regeneráveis sob demanda; cacheáveis opcionalmente. Cache nunca é fonte de verdade.

========================================================
## 7. PERSONALIZAÇÃO DE PRODUTOS
========================================================
Produtos podem variar conforme: tipo de query, nível de profundidade, período temporal, densidade de dados, nível de confiança. Mas não podem alterar o Core.

========================================================
## 8. CONSISTÊNCIA COM CORE ENGINE
========================================================
Todos os produtos devem respeitar: temporalidade do Core, confidence model, relações do grafo, ontologia definida (`ONTOLOGY.md`). Produtos não podem inventar entidades ou eventos.

========================================================
## 9. CAMADAS DE INTERPRETAÇÃO
========================================================
Produtos podem conter três níveis:

### 9.1 Factual
Dados diretamente do Core.

### 9.2 Derivado
Agregações e padrões. **Correção desta revisão**: todo conteúdo desta camada deve ser instanciado como objeto `Hypothesis` (`HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md`), nunca como texto interpretativo gerado ad-hoc — isso já era regra em `PRODUCT_GENERATION_ENGINE.md` §5, mas não estava explícito aqui.

### 9.3 Visual
Representação estruturada para leitura humana. Quando o produto é escrito no vault Obsidian, deve incluir frontmatter YAML (`confidence_score`, `overinterpretation_risk`, `hypothesis_id`, `generated_at`) para permitir consulta via plugin Dataview (Blueprint §20.3).

========================================================
## 10. REGRAS DE ERRO
========================================================
Se dados forem insuficientes: produto deve indicar ausência de evidência ("Ausência de evidência no Core para esta consulta"); não deve extrapolar; não deve preencher lacunas com suposições.

========================================================
## 11. VERSIONAMENTO DE PRODUTOS
========================================================
Produtos podem ter versões (v1, v2, v3...). Versões refletem apenas mudança de visualização, nunca mudança de verdade.

========================================================
## 12. PERFORMANCE
========================================================
Produtos podem ser: pré-calculados (cache), gerados on-demand, incrementalmente atualizados. Mas sempre derivados do Core.

========================================================
## 13. RELAÇÃO COM QUERY ENGINE
========================================================
Query Engine fornece: subgrafos, entidades relevantes, eventos filtrados, resultados de busca semântica (`QUERY_ENGINE_SPECIFICATION.md` §3.6). Product Layer transforma isso em: estrutura visual, narrativa, dashboard, mapa, relatório.

========================================================
## 14. REGRA FUNDAMENTAL
========================================================
Produtos não sabem o que é verdade. Eles apenas apresentam o que o Core já validou.

========================================================
## 15. OBJETIVO FINAL
========================================================
Permitir que o ALC funcione como: sistema de memória consultável, sistema de análise longitudinal, sistema de visualização de conhecimento, sistema de reconstrução narrativa — sem duplicar dados, sem criar verdades paralelas, sem quebrar rastreabilidade.
