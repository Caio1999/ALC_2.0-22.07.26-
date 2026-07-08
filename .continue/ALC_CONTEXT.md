# ALC 2.0 — Contexto para o Continue

## Estado atual

- Fase 0 CONCLUÍDA: Docker (Postgres+Neo4j), schema Pydantic, parsers Daylio e ChatGPT

- 7984 registros no Core (1806 Daylio + 6178 ChatGPT)

- Próximo item pendente no ROADMAP: Motor de Consolidação (Fase 2) OU ingerir 3ª fonte

## Regras que nunca podem ser violadas

1. Core é append-only — nunca UPDATE/DELETE em core\_records

2. Toda Hypothesis precisa de rival\_hypothesis (obrigatório)

3. Tipos de entidade/evento/relação vêm APENAS de ONTOLOGY.md — nunca reenumerar

4. Produtos (Atlas, RIS, Dossiê) são funções geradoras, nunca arquivos fixos

5. raw/ e .env nunca vão para o Git

6. docker compose sempre precisa de --env-file .env

## Arquivos centrais

- BLUEPRINT.md: arquitetura oficial (fonte de verdade absoluta)

- ROADMAP.md: fases e critérios de saída

- src/core/schema\_models.py: contratos Pydantic (CoreRecord, Hypothesis, Evidence)

- docs/ONTOLOGY.md: única fonte de tipos de entidade/evento/relação

- src/parser/base.py: interface BaseParser que todo parser implementa

## Próximas tarefas possíveis (escolher uma)

A) Ingerir Google Keep (precisaria do Takeout.zip em raw/google\_keep/) B) Fase 2: Motor de Consolidação (src/core/consolidation.py) C) Fase 6: Query Engine (src/query/)

