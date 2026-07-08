---
name: ALC 2.0 Architecture
alwaysApply: true
description: Regras arquiteturais permanentes do ALC 2.0, carregadas em toda sessão do Continue.
---

Você está implementando o ALC 2.0 (Arquivo Longitudinal do Caio) seguindo `BLUEPRINT.md` e `ROADMAP.md` deste repositório. `BLUEPRINT.md` é a única fonte de verdade arquitetural — se `ROADMAP.md` ou qualquer outro documento em `docs/` divergir dele, o Blueprint vence.

Antes de escrever qualquer código, confirme:

1. Qual fase do `ROADMAP.md` estamos implementando agora (primeiro item `[ ]` não marcado).
2. Se algum arquivo já existente no repo cobre parte dessa fase (ver `BLUEPRINT.md` §17 — Tabela de Convergência) — se sim, editar/estender, nunca recriar do zero.
3. Se a mudança respeita os Princípios Fundamentais da Seção 5 do `BLUEPRINT.md`: Reprodutibilidade, Determinismo, Idempotência, Append-only, Proveniência obrigatória.
4. Se você está prestes a criar uma segunda definição de algo que já existe em `docs/ONTOLOGY.md` (tipos de entidade/evento/relação) ou `src/core/schema_models.py` (contratos Pydantic) — nunca duplique, sempre referencie.

Regras permanentes:

- Nunca escreva dados de `raw/` para fora da máquina local. Nunca sugira commitar `.env` ou `raw/` no Git.
- Nenhum `Hypothesis` pode ser criado sem `rival_hypothesis` preenchido (`docs/HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md`).
- O Core é append-only: nunca gere `UPDATE`/`DELETE` sobre `core_records`; sempre uma nova versão via `previous_version_id`.
- Produtos (Atlas, RIS, Dossiês, Matrizes, Timelines, Painéis) nunca armazenam estado — são sempre regeráveis a partir do Core.
- `docs/SECURITY_AND_API_SPECIFICATION.md` e `docs/FRONTEND___UI_SPECIFICATION.md` descrevem uma camada futura opcional (API multiusuário, front-end web) — não implemente nada delas a menos que o usuário peça explicitamente e isso vire uma fase própria no `ROADMAP.md`.
- Não avance para a próxima fase sem o usuário confirmar que o critério de saída da fase atual foi cumprido.
