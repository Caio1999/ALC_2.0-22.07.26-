ALC 2.0 CORE ENGINE SPECIFICATION 

Este documento define o funcionamento interno do Core Engine do ALC. 

O Core Engine é a camada responsável por transformar CoreRecords em um sistema coerente de conhecimento longitudinal, estruturado, rastreável e consultável. 

Ele não realiza ingestão. Ele não realiza parsing. 

Ele não gera produtos finais diretamente. 

Ele é responsável por organizar, conectar, consolidar e permitir interpretação estruturada do conhecimento. 

======================================================== 

## 1. DEFINIÇÃO DO CORE ENGINE 

======================================================== 

O Core Engine é o sistema responsável por: 

- armazenar CoreRecords de forma estruturada 

- manter consistência global do conhecimento 

- construir e manter relações entre entidades e eventos 

- garantir integridade temporal e semântica 

- permitir consultas estruturadas e longitudinais 

- alimentar camadas de análise e geração de produtos 

O Core Engine é a única camada que "entende o todo". 

======================================================== 2. PRINCÍPIO FUNDAMENTAL ======================================================== 

O Core Engine não cria conhecimento. 

Ele organiza conhecimento existente. 

Toda informação no sistema deve ser rastreável até um CoreRecord originado pelo parser. 

Nenhuma inferência pode substituir evidência. 

======================================================== 

## 3. ESTRUTURA DO CORE 

======================================================== O Core é composto por três camadas lógicas: 

3.1 CORE STORAGE LAYER Armazenamento bruto dos CoreRecords 

- append-only 

- imutável 

- versionado 

- indexado por id, timestamp e source 

## 3.2 CORE RELATION LAYER 

Rede de relações entre: 

- entidades 

- eventos 

- documentos 

- observações 

Forma um grafo dinâmico. 

## 3.3 CORE SEMANTIC LAYER 

Camada derivada que permite: 

- agregação - clustering 

- análise temporal 

- reconstrução de trajetórias 

- inferências com confidence 

======================================================== 4. IMUTABILIDADE E VERSIONAMENTO 

======================================================== 

CoreRecords são imutáveis. 

Qualquer atualização gera: 

- novo CoreRecord 

- link para versão anterior via: 

previous_version_id 

Nenhuma sobrescrita é permitida. 

======================================================== 5. ENTITY RESOLUTION (DEDUPLICAÇÃO) ======================================================== O Core Engine deve manter identidade consistente de entidades. 

Processo: 

1. detecção de entidade similar 

2. comparação por: 

- nome - aliases - contexto - embeddings (opcional) 

3. cálculo de similaridade 

4. decisão: 

- merge (mesma entidade) - separate (entidade distinta) - quarantine (incerto) Regras: 

- nunca apagar entidades 

- nunca fundir sem confidence >= 0.85 - merges devem ser rastreáveis ======================================================== 6. EVENT RESOLUTION ======================================================== Eventos podem ser: - únicos - compostos - derivados O Core Engine deve: - ordenar eventos temporalmente - agrupar eventos relacionados - detectar continuidade de ações - identificar interrupções e retomadas Eventos nunca são removidos. ======================================================== 7. TEMPORAL ENGINE ======================================================== O tempo é eixo primário do Core. O sistema deve suportar: - ordenação absoluta (timestamp) - ordenação relativa (antes/depois) - reconstrução de linha do tempo - janelas temporais - análise de períodos Nenhum dado existe sem contexto temporal. ======================================================== 8. GRAPH ENGINE ======================================================== 

O Core Engine mantém um grafo de conhecimento: 

Nodes: - entities - events - documents Edges: - relations - temporal links - causal links (quando aplicável) - co-occurrence links Cada edge contém: - type - weight - confidence - evidence pointer ======================================================== 9. CONSISTENCY ENGINE ======================================================== Responsável por garantir: - ausência de duplicação lógica - consistência de entidades - consistência temporal - consistência de relações Qualquer inconsistência gera: - flag de revisão - ou quarantine lógico ======================================================== 10. QUERY LAYER (READ PATH) ======================================================== O Core Engine deve suportar consultas: - por entidade - por tempo - por evento - por documento - por relação - por combinação híbrida Consultas nunca alteram o Core. 

======================================================== 

## 11. AGGREGATION ENGINE 

======================================================== 

Permite construir visões internas: 

- clusters de eventos 

- agrupamento de entidades 

- trajetórias de comportamento 

- padrões recorrentes 

- ciclos temporais 

Importante: 

Agregações são derivadas, nunca persistentes como verdade absoluta. 

======================================================== 12. INFERENCE RULES 

======================================================== 

Inferências são permitidas apenas se: 

- houver base em CoreRecords 

- houver confidence explícito 

- forem rastreáveis 

- não substituírem dados originais 

Tipos de inferência: 

- probabilística 

- contextual 

- estrutural 

Nunca: 

- substituir fatos 

- criar entidades sem evidência 

- alterar eventos originais 

======================================================== 

## 13. MEMORY LAYERS (LONGITUDINAL VIEW) 

======================================================== 

O Core Engine permite reconstrução da "memória do sistema": 

- histórico de entidades 

- evolução de relações - mudança de comportamento ao longo do tempo - persistência de padrões 

Essa camada não armazena dados novos. Ela reorganiza dados existentes. 

======================================================== 14. PERFORMANCE MODEL ======================================================== 

O Core Engine deve ser: 

- append-only optimized - index-driven - incremental - cache-friendly Reprocessamento completo do Core deve ser evitado. ======================================================== 15. FAILURE MODES 

======================================================== Falhas possíveis: - entidade duplicada não resolvida - relação inconsistente - evento órfão - timestamp ausente ou inválido Resposta padrão: 

- não quebrar sistema - marcar inconsistente - permitir correção incremental ======================================================== 16. OUTPUT LAYER (FOR PRODUCTS) O Core Engine não gera produtos diretamente. Ele fornece dados para: 

- RIS - Atlas - dashboards - timelines - search engines - agents Todos os produtos são views derivadas. 

======================================================== 17. REGRA FUNDAMENTAL O Core Engine não interpreta o mundo. 

Ele mantém coerência estrutural do mundo já registrado. 

A interpretação pertence às camadas analíticas e aos produtos derivados. 

======================================================== 

## 18. OBJETIVO FINAL 

Permitir que qualquer conjunto de CoreRecords evolua para: 

- sistema de memória longitudinal 

- grafo de conhecimento pessoal 

- base de análise temporal 

- motor de consulta semântica 

- gerador de produtos derivados 

Sem perda de rastreabilidade. 

Sem duplicação de verdade. 

Sem divergência de fontes. 

======================================================== FIM DO DOCUMENTO 

