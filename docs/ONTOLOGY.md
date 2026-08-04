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
- Nota de aplicação (ver §6): construtos de análise psicológica/comportamental recorrentes (ex.: arquétipos junguianos, crenças, valores, vieses) usam este tipo, com `domain` indicando o quadro teórico (ex.: `psicologia_junguiana`, `valores_pessoais`) — nunca um novo tipo de entidade dedicado.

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
- `TRANSFORMATION` — Mudança de estado de entidade (inclui processos de cura, integração, crescimento ou transformação psicológica — ver §6; nunca modelados como entidade separada).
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

========================================================
## 6. CONVENÇÃO DE APLICAÇÃO — CONSTRUTOS DE ANÁLISE PSICOLÓGICA/COMPORTAMENTAL
========================================================
Esta seção resolve a divergência crítica registrada em `docs/GOVERNANCE_LOG.md`
(2026-07-18): `src/core/enrichment.py` define, no `ENRICHMENT_SYSTEM_PROMPT`,
uma taxonomia própria de ~55 tipos de entidade e ~70 tipos de relação de
inspiração junguiana (`SHADOW`, `ANIMA_ANIMUS`, `ARCHETYPE`, `COMPLEX`,
`TRANSCENDS`, `HEALS`, etc.), divergente desta Ontologia e não corrigida
até a revisão de 2026-07-18.

**Decisão**: nenhum desses tipos é adicionado a `§2` ou `§4`. O conteúdo
analítico que eles pretendiam capturar é representado com os tipos já
existentes, conforme a tabela abaixo — a Ontologia permanece com 9 tipos
de entidade e 10 tipos de relação, consistente com o que
`DATA_DICTIONARY.md` e `PARSER_SPECIFICATION.md` §8/§10 já assumem como
fonte única.

| Categoria do prompt divergente | Exemplos | Representação correta nesta Ontologia |
|---|---|---|
| Construtos teóricos persistentes | `SHADOW`, `PERSONA`, `ANIMA_ANIMUS`, `ARCHETYPE`, `COMPLEX`, `SELF`, `EGO`, `SYMBOL`, `METAPHOR`, `NARRATIVE`, `INTERPRETATION` | `CONCEPT`, com `domain` = quadro teórico (ex.: `psicologia_junguiana`) — ver nota em §2 |
| Processos de mudança de estado | `TRANSFORMATION`, `HEALING`, `GROWTH`, `INTEGRATION`, `WHOLENESS` | Evento `TRANSFORMATION` (§3) — ver nota em §3 |
| Ações/decisões repetidas | `HABIT`, `ROUTINE`, `DECISION`, `COMMITMENT`, `RITUAL` | Evento `BEHAVIOR` ou `DECISION` (§3, já existentes) |
| Estados mentais vagos/isolados | `FEAR`, `NEED`, `DESIRE`, `INSIGHT`, `QUESTION` | Atributo de evento `OBSERVATION`, nunca entidade primária (regra já existente em §5) |
| Nuance de relação | `HEALS`, `WOUNDS`, `PROJECTS_ONTO`, `MIRRORS`, `RESONATES_WITH` e demais tipos de relação arquetípica | `RELATES_TO` ou `CAUSES` (alta confiança, `PARSER_SPECIFICATION.md` §10), com a nuance textual preservada em `evidence_text`/`raw_text` (`PARSER_SPECIFICATION.md` §11) — nunca um novo tipo de relação |

**Padrões em si nunca são entidades ou tipos novos.**
`QUERY_ENGINE_SPECIFICATION.md` §9 já estabelece que trajetórias, ciclos
comportamentais e padrões repetitivos são reconstruções da Camada
Derivada — "isso é derivado, nunca armazenado". Um tipo `PATTERN` (ou
qualquer variante) violaria esse princípio do mesmo modo que os tipos
junguianos violavam §5: um padrão vive como objeto `Hypothesis` derivado
de múltiplos `CONCEPT`/eventos já registrados (com confiança e hipóteses
rivais), nunca como rótulo fixado no momento da extração — fixá-lo cedo
demais o torna estático exatamente onde ele precisa ser revisável.

**Proibição explícita**: `HYPOTHESIS_ENTITY` e `EVIDENCE_ENTITY` não devem
ser criados como tipos de entidade sob nenhuma circunstância — colidem
diretamente com os objetos `Hypothesis`/`Evidence` do Core
(`QUERY_ENGINE_SPECIFICATION.md` §10.3, `BLUEPRINT.md` §7.3). No momento
desta revisão, os contratos Pydantic `Evidence`/`Hypothesis` ainda **não
estão implementados** (`BLUEPRINT.md`, tabela de contratos de dados) — o
que reforça, e não enfraquece, a proibição: criar entidades com esse nome
antes de o contrato real existir tornaria a colisão de nomenclatura ainda
mais difícil de detectar quando ele for implementado.

**Limitação em aberto**: reconhecimento de padrão longitudinal (ex.: "esta
sequência de observações associadas ao `CONCEPT` `Sombra` sugere um padrão
recorrente") pertence à Camada Derivada do Query Engine
(`QUERY_ENGINE_SPECIFICATION.md` §10.3) e só pode ser formalizada como
objeto `Hypothesis` quando esse contrato Pydantic existir. Até lá, a
extração (`src/core/enrichment.py`) deve se limitar a gravar as entidades
`CONCEPT` e as relações `RELATES_TO`/`CAUSES` correspondentes, sem
sintetizar o padrão em si — a síntese depende da Camada Derivada existir.
