# ALC 2.0 PARSER SPECIFICATION

Este documento define como qualquer fonte de informação digital deve ser convertida para o Core Schema do ALC.

Todo parser no sistema deve seguir estritamente esta especificação. Nenhuma exceção é permitida.

========================================================

## 1. OBJETIVO DO PARSER

======================================================== O parser tem uma única função: converter qualquer entrada não estruturada em um ou mais `CoreRecords` válidos conforme `SCHEMA - DATA CONTRACT.json`.

Ele NÃO deve:

- interpretar livremente;

- criar conhecimento novo sem evidência;

- alterar significado original;

- agregar dados de múltiplas fontes;

- gerar conclusões finais;

- substituir análise do Core.

========================================================

## 2. PRINCÍPIO FUNDAMENTAL

======================================================== Parsing é tradução estrutural, não interpretação.

`Entrada bruta → estrutura formal`

Nunca: `Entrada bruta → inferência → decisão`

========================================================

## 3. PIPELINE OBRIGATÓRIO DO PARSER

======================================================== O pipeline end-to-end distribui responsabilidades entre camadas:

**Parser:** leitura da fonte, extração estrutural, normalização, construção de `CoreRecord`, atribuição de proveniência e confiança, validação e output.

**Consolidação:** resolução de identidade em camada separada, acionada conforme o fluxo e o escopo aprovados.

**Enrichment:** extração de entidades, eventos e relações semânticas quando acionado.

Enrichment não é obrigação automática de toda ingestão. A lista acima preserva as capacidades do pipeline completo, e §§8–10 permanecem requisitos do enriquecimento semântico sem exigir sua execução em cada ingestão. Nenhuma dessas definições autoriza uso de LLM para gerar identidade ou tempo canônico do Parser.

========================================================

## 4. INGESTÃO

======================================================== Entrada pode ser: texto, arquivo, imagem, áudio, vídeo, JSON, HTML, PDF, OCR, chat export, log.

O parser deve converter tudo para um formato intermediário textual estruturado.

========================================================

## 5. DETECÇÃO DE TIPO

======================================================== O parser deve classificar a entrada em um dos tipos: `document`, `message`, `note`, `transcription`, `file`, `image`, `audio`, `video`, `code`, `event`, `observation`.

Se não puder classificar com confiança mínima de 0.7: `type = "observation"`.

========================================================

## 6. NORMALIZAÇÃO TEXTUAL

======================================================== **Remover:** formatação irrelevante, artefatos de encoding, duplicações visuais, ruído de OCR, metadados redundantes não estruturais.

**Preservar:** conteúdo semântico original, ordem temporal quando existir, identificadores internos relevantes.

========================================================

## 7. SEGMENTAÇÃO SEMÂNTICA

======================================================== Dividir o conteúdo em unidades: mensagens, parágrafos, eventos, decisões, ações, observações.

Cada unidade pode gerar um `CoreRecord` independente.

========================================================

## 8. EXTRAÇÃO DE ENTIDADES

======================================================== Tipos válidos: **ver `ONTOLOGY.md` §2** (`PERSON`, `PROJECT`, `ORGANIZATION`, `TOOL`, `HARDWARE\\\_COMPONENT`, `CONCEPT`, `PLACE`, `MEDICATION`, `OBJECT`).

> Correção desta revisão: esta seção antes reenumerava os tipos de forma incompleta (faltava `HARDWARE\\\_COMPONENT`) e com nomenclatura em minúsculas divergente de `ONTOLOGY.md`. Para nunca mais divergir, o Parser referencia a Ontologia em vez de copiá-la (mesmo princípio aplicado a `DATA\\\_DICTIONARY.md`).

Regras:

- entidades devem ser normalizadas (deduplicação básica);

- nomes devem ser preservados como encontrados;

- aliases podem ser adicionados;

- não criar entidades sem evidência textual.

========================================================

## 9. EXTRAÇÃO DE EVENTOS

======================================================== Eventos devem ser criados apenas quando: há ação no tempo, há mudança de estado, há interação, há decisão, há consumo ou criação.

Tipos válidos: **ver `ONTOLOGY.md` §3**.

Eventos nunca podem ser inferidos sem evidência textual explícita.

========================================================

## 10. RELAÇÕES

======================================================== Criar relações apenas quando há conexão explícita ou altamente suportada.

Tipos válidos: **ver `ONTOLOGY.md` §4** (`ASSOCIATED\\\_WITH`, `PART\\\_OF`, `CREATED\\\_BY`, `USED\\\_BY`, `MENTIONED\\\_IN`, `CAUSES`, `RELATES\\\_TO`, e os tipos físico-espaciais `ASSEMBLED\\\_WITH`, `LOCATED\\\_INSIDE`, `DRIVEN\\\_BY`).

> Correção desta revisão: esta seção usava `CREATED`/`USED` (sem `\\\_BY`) e omitia `RELATES\\\_TO` e os tipos físico-espaciais — uma segunda fonte de verdade divergente da Ontologia, violando o Princípio 5.2 (Determinismo). Corrigido por referência, não por nova enumeração.

`CAUSES` deve ser criada apenas com alta confiança.

========================================================

## 11. CORE RECORD GENERATION

======================================================== Cada unidade semântica gera um `CoreRecord` conforme `SCHEMA - DATA CONTRACT.json`.

Regras: nunca omitir `id`; sempre gerar `provenance` completa; sempre incluir `timestamp` (inferido se necessário); sempre calcular `confidence`; sempre preservar `raw\\\_text`; `normalized\\\_text` deve ser consistente.

========================================================

## 12. PROVENIÊNCIA

======================================================== Proveniência deve rastrear: fonte original, arquivo original, método de ingestão, timestamp de ingestão, `parser\\\_version`.

Nenhum `CoreRecord` pode existir sem `provenance`.

========================================================

## 13. CONFIDENCE MODEL

======================================================== Escala: 0.0 a 1.0.

- `1.0` = explícito no texto

- `0.7` = forte evidência contextual

- `0.5` = inferência parcial

- `\\\<0.5` = não permitido para entidades ou eventos críticos

========================================================

## 14. VALIDAÇÃO DE SCHEMA

======================================================== Todo `CoreRecord` deve passar por validação estrita. Deve conter: `id`, `type`, `source`, `timestamp`, `content`, `provenance`, `confidence`.

Se falhar: `REJECT RECORD` ou `QUARANTINE` (dependendo da implementação futura — ver `system\\\_status: quarantine` em `schema\\\_models.py`).

========================================================

## 15. ERROS DO PARSER

======================================================== Erros possíveis: tipo indefinido, dados corrompidos, OCR inválido, encoding inválido, ausência de timestamp, ausência de source.

Resposta padrão: não quebrar pipeline; registrar falha como `observation`.

========================================================

## 16. INCREMENTALIDADE

======================================================== Parser nunca reprocessa histórico completo. Ele processa apenas novos inputs ou delta changes.

========================================================

## 17. OUTPUT

======================================================== Output deve ser: lista de `CoreRecords` válidos, em formato JSON ou JSONL conforme implementação do Core.

========================================================

## 18. REGRA FINAL

======================================================== O parser não entende o mundo. Ele apenas estrutura o mundo. Interpretação pertence ao Core e às camadas analíticas. O parser é determinístico sempre que possível.

========================================================

## 19. ORQUESTRAÇÃO E TRANSACIONALIDADE

======================================================== O Parser processa inserções em banco duplo (PostgreSQL e Neo4j). Qualquer falha durante a execução de uma inserção no grafo (Neo4j) após o salvamento no cofre de registros (PostgreSQL) deve acionar um mecanismo de reversão (*rollback* ou *Two-Phase Commit*). Registros nunca devem existir em apenas um dos bancos se o seu processamento for interrompido.

========================================================

## 20. REGRAS DE DETERMINISMO E ZIPS ANINHADOS

========================================================

### 20.1 Proibição de fontes não-determinísticas de timestamp e ID

Nenhum parser pode usar `datetime.now()`, `time.time()` sem argumento de origem, ou qualquer chamada de LLM para gerar:

- o `timestamp` de um evento ou `CoreRecord`;

- o `source\\\_id` usado na deduplicação (`UNIQUE (source\\\_id)` em `core\\\_records`).

Motivo (Blueprint §5.2 — Determinismo): a mesma entrada bruta deve sempre produzir o mesmo `CoreRecord`. Um `source\\\_id` ou `timestamp` gerado a partir do relógio de execução do parser — em vez de um valor derivado deterministicamente da própria entrada — quebra a idempotência da reingestão e corrompe a linha do tempo do Core de forma silenciosa. Foi exatamente esse o modo de falha identificado em `src/parser/chatgpt\\\_parser.py` nesta revisão (ver `docs/GOVERNANCE\\\_LOG.md`, 2026-07-16): o campo `create\\\_time` do export OpenAI é um Unix timestamp (`float`, epoch UTC), e o parser tentava interpretá-lo como string ISO 8601; a falha de parsing acionava um `except` que atribuía `datetime.now()` como fallback, fazendo com que toda mensagem processada em uma mesma execução recebesse timestamps artificialmente próximos entre si e desconectados do momento real da conversa.

**Correção aplicada:** `datetime.fromtimestamp(t, tz=timezone.utc)`, onde `t` é o valor float de `create\\\_time` lido diretamente do JSON de export, sem fallback silencioso. Se `create\\\_time` estiver ausente ou não for conversível, o registro correspondente deve ser desviado para `type = "observation"` com `confidence \\\< 0.5`, conforme §6 e §15 desta especificação — falha de timestamp é um erro de parser documentado, nunca uma licença para inventar um valor.

`source\\\_id` segue a mesma regra: deve ser derivado deterministicamente de um identificador presente na própria entrada (ex.: `message.id` do JSON da OpenAI, ou hash de conteúdo quando a fonte não fornece ID nativo) — nunca de `uuid4()` sem seed, do timestamp de execução, ou de saída de LLM.

### 20.2 Estrutura de exportação da OpenAI — ZIPs aninhados

O export completo de uma conta OpenAI (`raw/openai\\\_exports/\\\*.zip`) não contém um único JSON no nível raiz. O parser deve assumir e tratar nativamente uma estrutura de ZIP aninhado, na qual o arquivo `.zip` de nível superior contém um ou mais arquivos `conversations-\\\*.json` (nome sufixado por data/hash, variável entre exports), possivelmente dentro de subpastas adicionais geradas pelo exportador da OpenAI.

O parser (`src/parser/chatgpt\\\_parser.py`) deve:

1. Abrir o ZIP de nível superior sem assumir nome fixo de entrada;

2. Localizar todo arquivo cujo nome siga o padrão `conversations-\\\*.json` (glob, não nome exato), em qualquer profundidade dentro do ZIP;

3. Tratar múltiplos arquivos `conversations-\\\*.json` no mesmo export como fontes concorrentes válidas, não como erro — a OpenAI particiona exports grandes em mais de um arquivo;

4. Preservar o nome do arquivo de origem na `provenance` de cada `CoreRecord` gerado (`Provenance.source\\\_file`), para rastreabilidade em caso de reprocessamento parcial.

Esta seção formaliza um comportamento que já estava implementado em `chatgpt\\\_parser.py`, mas que não estava documentado nesta especificação — a mesma classe de divergência entre código e documento já corrigida em `ONTOLOGY.md`/`PARSER\\\_SPECIFICATION.md` §8–10 na revisão de 2026-07-08.

