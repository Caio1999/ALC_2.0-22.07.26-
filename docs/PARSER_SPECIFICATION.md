# ALC 2.0 PARSER SPECIFICATION

Este documento define como qualquer fonte de informação digital deve ser convertida para o Core Schema do ALC.

Todo parser no sistema deve seguir estritamente esta especificação. Nenhuma exceção é permitida.

========================================================
## 1. OBJETIVO DO PARSER
========================================================
O parser tem uma única função: converter qualquer entrada não estruturada em um ou mais `CoreRecords` válidos conforme `SCHEMA - DATA CONTRACT.json`.

Ele NÃO deve:
- interpretar livremente;
- criar conhecimento novo sem evidência;
- alterar significado original;
- agregar dados de múltiplas fontes;
- gerar conclusões finais;
- substituir análise do Core.

========================================================
## 2. PRINCÍPIO FUNDAMENTAL
========================================================
Parsing é tradução estrutural, não interpretação.

`Entrada bruta → estrutura formal`

Nunca: `Entrada bruta → inferência → decisão`

========================================================
## 3. PIPELINE OBRIGATÓRIO DO PARSER
========================================================
Todo parser deve executar exatamente as seguintes etapas:

1. Ingestão
2. Detecção de tipo
3. Extração bruta
4. Normalização textual
5. Segmentação semântica
6. Extração de entidades
7. Extração de eventos
8. Identificação de relações
9. Construção de Core Records
10. Atribuição de proveniência
11. Cálculo de confidence
12. Validação de schema
13. Output

Nenhuma etapa pode ser removida.

========================================================
## 4. INGESTÃO
========================================================
Entrada pode ser: texto, arquivo, imagem, áudio, vídeo, JSON, HTML, PDF, OCR, chat export, log.

O parser deve converter tudo para um formato intermediário textual estruturado.

========================================================
## 5. DETECÇÃO DE TIPO
========================================================
O parser deve classificar a entrada em um dos tipos: `document`, `message`, `note`, `transcription`, `file`, `image`, `audio`, `video`, `code`, `event`, `observation`.

Se não puder classificar com confiança mínima de 0.7: `type = "observation"`.

========================================================
## 6. NORMALIZAÇÃO TEXTUAL
========================================================
**Remover:** formatação irrelevante, artefatos de encoding, duplicações visuais, ruído de OCR, metadados redundantes não estruturais.

**Preservar:** conteúdo semântico original, ordem temporal quando existir, identificadores internos relevantes.

========================================================
## 7. SEGMENTAÇÃO SEMÂNTICA
========================================================
Dividir o conteúdo em unidades: mensagens, parágrafos, eventos, decisões, ações, observações.

Cada unidade pode gerar um `CoreRecord` independente.

========================================================
## 8. EXTRAÇÃO DE ENTIDADES
========================================================
Tipos válidos: **ver `ONTOLOGY.md` §2** (`PERSON`, `PROJECT`, `ORGANIZATION`, `TOOL`, `HARDWARE_COMPONENT`, `CONCEPT`, `PLACE`, `MEDICATION`, `OBJECT`).

> Correção desta revisão: esta seção antes reenumerava os tipos de forma incompleta (faltava `HARDWARE_COMPONENT`) e com nomenclatura em minúsculas divergente de `ONTOLOGY.md`. Para nunca mais divergir, o Parser referencia a Ontologia em vez de copiá-la (mesmo princípio aplicado a `DATA_DICTIONARY.md`).

Regras:
- entidades devem ser normalizadas (deduplicação básica);
- nomes devem ser preservados como encontrados;
- aliases podem ser adicionados;
- não criar entidades sem evidência textual.

========================================================
## 9. EXTRAÇÃO DE EVENTOS
========================================================
Eventos devem ser criados apenas quando: há ação no tempo, há mudança de estado, há interação, há decisão, há consumo ou criação.

Tipos válidos: **ver `ONTOLOGY.md` §3**.

Eventos nunca podem ser inferidos sem evidência textual explícita.

========================================================
## 10. RELAÇÕES
========================================================
Criar relações apenas quando há conexão explícita ou altamente suportada.

Tipos válidos: **ver `ONTOLOGY.md` §4** (`ASSOCIATED_WITH`, `PART_OF`, `CREATED_BY`, `USED_BY`, `MENTIONED_IN`, `CAUSES`, `RELATES_TO`, e os tipos físico-espaciais `ASSEMBLED_WITH`, `LOCATED_INSIDE`, `DRIVEN_BY`).

> Correção desta revisão: esta seção usava `CREATED`/`USED` (sem `_BY`) e omitia `RELATES_TO` e os tipos físico-espaciais — uma segunda fonte de verdade divergente da Ontologia, violando o Princípio 5.2 (Determinismo). Corrigido por referência, não por nova enumeração.

`CAUSES` deve ser criada apenas com alta confiança.

========================================================
## 11. CORE RECORD GENERATION
========================================================
Cada unidade semântica gera um `CoreRecord` conforme `SCHEMA - DATA CONTRACT.json`.

Regras: nunca omitir `id`; sempre gerar `provenance` completa; sempre incluir `timestamp` (inferido se necessário); sempre calcular `confidence`; sempre preservar `raw_text`; `normalized_text` deve ser consistente.

========================================================
## 12. PROVENIÊNCIA
========================================================
Proveniência deve rastrear: fonte original, arquivo original, método de ingestão, timestamp de ingestão, `parser_version`.

Nenhum `CoreRecord` pode existir sem `provenance`.

========================================================
## 13. CONFIDENCE MODEL
========================================================
Escala: 0.0 a 1.0.

- `1.0` = explícito no texto
- `0.7` = forte evidência contextual
- `0.5` = inferência parcial
- `<0.5` = não permitido para entidades ou eventos críticos

========================================================
## 14. VALIDAÇÃO DE SCHEMA
========================================================
Todo `CoreRecord` deve passar por validação estrita. Deve conter: `id`, `type`, `source`, `timestamp`, `content`, `provenance`, `confidence`.

Se falhar: `REJECT RECORD` ou `QUARANTINE` (dependendo da implementação futura — ver `system_status: quarantine` em `schema_models.py`).

========================================================
## 15. ERROS DO PARSER
========================================================
Erros possíveis: tipo indefinido, dados corrompidos, OCR inválido, encoding inválido, ausência de timestamp, ausência de source.

Resposta padrão: não quebrar pipeline; registrar falha como `observation`.

========================================================
## 16. INCREMENTALIDADE
========================================================
Parser nunca reprocessa histórico completo. Ele processa apenas novos inputs ou delta changes.

========================================================
## 17. OUTPUT
========================================================
Output deve ser: lista de `CoreRecords` válidos, em formato JSON ou JSONL conforme implementação do Core.

========================================================
## 18. REGRA FINAL
========================================================
O parser não entende o mundo. Ele apenas estrutura o mundo. Interpretação pertence ao Core e às camadas analíticas. O parser é determinístico sempre que possível.

========================================================
## 19. ORQUESTRAÇÃO E TRANSACIONALIDADE
========================================================
O Parser processa inserções em banco duplo (PostgreSQL e Neo4j). Qualquer falha durante a execução de uma inserção no grafo (Neo4j) após o salvamento no cofre de registros (PostgreSQL) deve acionar um mecanismo de reversão (*rollback* ou *Two-Phase Commit*). Registros nunca devem existir em apenas um dos bancos se o seu processamento for interrompido.
