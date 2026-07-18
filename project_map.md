# Project Map

Gerado automaticamente por `generate_project_map.py`.

## Estrutura

```text
ALC_2.0 - Clone/
├── .continue/
│   ├── mcpServers/
│   │   └── new-mcp-server.yaml
│   ├── rules/
│   │   ├── 01-alc-architecture.md
│   │   ├── 02-fase.md
│   │   └── 03-convergencia.md
│   ├── ALC_CONTEXT.md
│   └── config.yaml
├── .obsidian/
│   ├── app.json
│   ├── appearance.json
│   └── core-plugins.json
├── .qodo/
│   ├── agents/
│   └── workflows/
├── docs/
│   ├── ALC 2.0 BOOTSTRAP PROMPT.md
│   ├── CORE_ENGINE_SPECIFICATION.md
│   ├── CORPUS_INGESTION_STATUS.md
│   ├── DATA_DICTIONARY.md
│   ├── Documentação de Fontes do ALC 2.0.md
│   ├── Documento de Onboarding para IAs.md
│   ├── FRONTEND___UI_SPECIFICATION.md
│   ├── GOVERNANCE_LOG.md
│   ├── HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md
│   ├── ONTOLOGY.md
│   ├── OPERATIONAL_RUNBOOK.md
│   ├── PARSER_SPECIFICATION.md
│   ├── PRODUCT_GENERATION_ENGINE.md
│   ├── PRODUCT_LAYER_SPECIFICATION.md
│   ├── QUERY_ENGINE_SPECIFICATION.md
│   ├── SCHEMA - DATA CONTRACT.json
│   └── SECURITY_AND_API_SPECIFICATION.md
├── infra/
│   ├── init/
│   │   └── postgres_init.sql
│   ├── docker-compose.override.yml
│   └── docker-compose.yml
├── raw/
│   ├── daylio/
│   │   └── daylio_export_2026_07_02.csv
│   └── openai_exports/
│       └── TecnoResgate99-OpenAI-export.zip
├── scripts/
│   ├── __init__.py
│   ├── check_core_db.py
│   ├── consolidationcandidates.py
│   ├── corebaseline.py
│   ├── export_check_daylio.py
│   ├── marksourcestable.py
│   ├── runpostkeepcloseout.py
│   └── validate.py
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── consolidation.py
│   │   ├── db_connection.py
│   │   ├── db_persister.py
│   │   ├── model_provider.py
│   │   └── schema_models.py
│   ├── parser/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── chatgpt_parser.py
│   │   ├── daylio_parser.py
│   │   └── google_keep_parser.py
│   ├── __init__.py
│   ├── ingest_chatgpt.py
│   ├── ingest_daylio.py
│   └── ingest_google_keep.py
├── tests/
│   ├── test_daylio_parser.py
│   ├── test_google_keep_parser.py
│   └── test_schema.py
├── .env
├── .gitignore
├── .~lock.ROADMAP.md#
├── BLUEPRINT.md
├── conftest.py
├── count_jsons.py
├── generate_project_map.py
├── inspect_all_jsons.py
├── inspect_conversations.py
├── inspect_json.py
├── migrate_source_id.py
├── README.md
└── ROADMAP.md
```

## Estatísticas

- Diretórios: **18**
- Arquivos: **70**

### Arquivos por extensão

| Extensão | Quantidade |
|----------|-----------:|
| `(sem extensão)` | 2 |
| `.csv` | 1 |
| `.json` | 4 |
| `.md` | 23 |
| `.md#` | 1 |
| `.py` | 33 |
| `.sql` | 1 |
| `.yaml` | 2 |
| `.yml` | 2 |
| `.zip` | 1 |
