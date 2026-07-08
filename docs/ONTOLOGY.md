# ALC 2.0 ONTOLOGY

Este documento define a ontologia formal do ALC 2.0.
A ontologia estabelece o conjunto de entidades, eventos, relações e categorias semanticamente válidas dentro do sistema.

Este é o **único** documento que define tipos de entidade/evento/relação. `DATA_DICTIONARY.md` é apenas um índice que aponta para cá — nunca deve ser editado como fonte independente (Blueprint §12).

========================================================
## 1. PRINCÍPIO FUNDAMENTAL
========================================================
O ALC representa o mundo como: ENTIDADES, EVENTOS, RELAÇÕES, DOCUMENTOS.
Nenhum conceito fora dessa estrutura pode existir no Core sem mapeamento ontológico.

========================================================
## 2. ENTIDADES (ENTITY LAYER) E METADADOS OBRIGATÓRIOS
========================================================
Entidades são objetos persistentes no tempo. Toda entidade extraída deve conter, além do seu ID e Nome, os seguintes atributos mínimos baseados em seu tipo:

**PERSON** (Indivíduos humanos)
- Atributos esperados: `known_aliases` (lista), `primary_role` (string), `relationship_context` (string — ex: profissional, pessoal).

**PROJECT** (Iniciativas com continuidade temporal)
- Atributos esperados: `status` (active, paused, completed, abandoned), `start_date` (ISO8601 ou inferido), `core_objective` (string).

**ORGANIZATION** (Estruturas coletivas)
- Atributos esperados: `industry_or_domain` (string), `association_type` (employer, service_provider, community).

**TOOL** (Software, sistemas, instrumentos)
- Atributos esperados: `tool_category` (string — ex: CAD, AI, Web_Builder), `primary_use_case` (string).

**HARDWARE_COMPONENT** (Peças, eletrônicos e elementos estruturais)
- Atributos esperados: `technical_specification` (string), `component_status` (string), `parent_assembly` (string).

**CONCEPT** (Abstrações cognitivas e ideias)
- Atributos esperados: `domain` (string — ex: filosofia, engenharia, design), `definition_context` (string).

**PLACE** (Locais físicos ou virtuais)
- Atributos esperados: `location_type` (physical, virtual), `geo_context` (string — opcional).

**MEDICATION** (Substâncias)
- Atributos esperados: `substance_class` (string), `usage_context` (string).

**OBJECT** (Itens físicos ou digitais)
- Atributos esperados: `object_category` (string), `state` (string).

========================================================
## 3. EVENTOS (EVENT LAYER)
========================================================
Eventos representam mudanças no tempo. Um evento sempre envolve: ação, transformação, interação, decisão ou ocorrência.

**Tipos de eventos canônicos:**
- `INTERACTION` — Comunicação entre entidades.
- `CREATION` — Criação de algo novo (documento, ideia, projeto).
- `CONSUMPTION` — Uso ou consumo de recurso/conteúdo.
- `DECISION` — Escolha explícita ou implícita.
- `BEHAVIOR` — Padrões repetidos de ação.
- `TRANSFORMATION` — Mudança de estado de entidade.
- `OBSERVATION` — Registro de percepção sem ação direta.

========================================================
## 4. RELAÇÕES (RELATION LAYER)
========================================================
Relações conectam entidades e eventos. Devem obedecer uma direção clara (`from` → `to`).

**Tipos gerais:** `ASSOCIATED_WITH`, `PART_OF`, `CREATED_BY`, `USED_BY`, `MENTIONED_IN`, `CAUSES`, `RELATES_TO`.
**Tipos físicos e espaciais:** `ASSEMBLED_WITH`, `LOCATED_INSIDE`, `DRIVEN_BY`.

> Qualquer especificação em outro documento (ex.: `PARSER_SPECIFICATION.md`) que enumere tipos de relação deve referenciar esta lista, nunca redefini-la com nomes diferentes (ex.: `CREATED` sem `_BY`) — isso quebra o Princípio 5.2 (Determinismo).

========================================================
## 5. REGRAS DE IDENTIDADE E CONSISTÊNCIA GLOBAL
========================================================
- Uma entidade deve ser considerada a mesma se mantém identidade semântica e aliases compatíveis.
- Nenhuma entidade, evento ou relação pode existir fora desta ontologia.
- Emoções isoladas ou estados mentais vagos NÃO são entidades primárias (são atributos ou eventos de `OBSERVATION`).
