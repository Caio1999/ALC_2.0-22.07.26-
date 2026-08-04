# Project Map

Gerado automaticamente por `generate_project_map.py`.

## Estrutura

```text
ALC_2.0 - 22.07.26/
├── .continue/
│   ├── agents/
│   │   └── new-config.yaml
│   ├── mcpServers/
│   │   └── custom-code-rag.yaml
│   ├── rules/
│   │   └── 01-alc-architecture.md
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
├── scripts/
│   ├── __init__.py
│   ├── check_core_db.py
│   ├── consolidationcandidates.py
│   ├── corebaseline.py
│   ├── export_check_daylio.py
│   ├── marksourcestable.py
│   ├── run_phase3_enrichment.py
│   ├── runpostkeepcloseout.py
│   ├── test_phase3_integration.py
│   └── validate.py
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── consolidation.py
│   │   ├── db_connection.py
│   │   ├── db_persister.py
│   │   ├── enrichment.py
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
│   ├── test_enrichment.py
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
├── README - Copia (2).txt
├── README - Copia.md
├── README.md
└── ROADMAP.md
```

## Estatísticas

- Diretórios: **17**
- Arquivos: **72**

### Arquivos por extensão

| Extensão | Quantidade |
|----------|-----------:|
| `(sem extensão)` | 2 |
| `.json` | 4 |
| `.md` | 21 |
| `.md#` | 1 |
| `.py` | 37 |
| `.sql` | 1 |
| `.txt` | 1 |
| `.yaml` | 3 |
| `.yml` | 2 |
