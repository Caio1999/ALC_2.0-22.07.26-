# Project Map

Gerado automaticamente por `generate_project_map.py`.

## Estrutura

```text
ALC 2.0/
├── .continue/
│   ├── rules/
│   │   ├── 01-alc-architecture.md
│   │   ├── 02-fase.md
│   │   └── 03-convergencia.md
│   ├── ALC_CONTEXT.md
│   └── config.yaml
├── .obsidian/
│   ├── app.json
│   ├── appearance.json
│   ├── core-plugins.json
│   └── workspace.json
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
│   ├── browsers/
│   ├── daylio/
│   │   └── daylio_export_2026_07_02.csv
│   ├── facebook/
│   ├── google_keep/
│   │   └── Keep/
│   │       ├── !!! XD.html
│   │       ├── !!! XD.json
│   │       ├── !!!.html
│   │       ├── !!!.json
│   │       ├── 01.09.20 - Terça.html
│   │       ├── 01.09.20 - Terça.json
│   │       ├── 01_01_21 - Maju.._.html
│   │       ├── 01_01_21 - Maju.._.json
│   │       ├── 01_01_22 - Sábado.html
│   │       ├── 01_01_22 - Sábado.json
│   │       ├── 01_02 - Segunda.html
│   │       ├── 01_02 - Segunda.json
│   │       ├── 01_02_2022 - Terça.html
│   │       ├── 01_02_2022 - Terça.json
│   │       ├── 01_03 - Segunda(1).html
│   │       ├── 01_03 - Segunda(1).json
│   │       ├── 01_03 - Segunda.html
│   │       ├── 01_03 - Segunda.json
│   │       ├── 01_03_2022 - Terça.html
│   │       ├── 01_03_2022 - Terça.json
│   │       ├── 01_04 - Quinta.html
│   │       ├── 01_04 - Quinta.json
│   │       ├── 01_04_2022 - Sexta.html
│   │       ├── 01_04_2022 - Sexta.json
│   │       ├── 01_05 - Sábado (Feriado).html
│   │       ├── 01_05 - Sábado (Feriado).json
│   │       ├── 01_05_2022 - Domingo.html
│   │       ├── 01_05_2022 - Domingo.json
│   │       ├── 01_06 - Terça.html
│   │       ├── 01_06 - Terça.json
│   │       ├── 01_06_2022 - Quarta.html
│   │       ├── 01_06_2022 - Quarta.json
│   │       ├── 01_07 - Quinta.html
│   │       ├── 01_07 - Quinta.json
│   │       ├── 01_07.html
│   │       ├── 01_07.json
│   │       ├── 01_08 - Domingo.html
│   │       ├── 01_08 - Domingo.json
│   │       ├── 01_09 - Quarta.html
│   │       ├── 01_09 - Quarta.json
│   │       ├── 01_10 - Sexta.html
│   │       ├── 01_10 - Sexta.json
│   │       ├── 01_10_.html
│   │       ├── 01_10_.json
│   │       ├── 01_11 - Segunda.html
│   │       ├── 01_11 - Segunda.json
│   │       ├── 01_12 - Quarta.html
│   │       ├── 01_12 - Quarta.json
│   │       ├── 01_12 - Terça.html
│   │       ├── 01_12 - Terça.json
│   │       ├── 02.09.20 - Quarta.html
│   │       ├── 02.09.20 - Quarta.json
│   │       ├── 02_01_2021 - Domingo.html
│   │       ├── 02_01_2021 - Domingo.json
│   │       ├── 02_02 - Terça_.html
│   │       ├── 02_02 - Terça_.json
│   │       ├── 02_02_2022 - Quarta.html
│   │       ├── 02_02_2022 - Quarta.json
│   │       ├── 02_03 - Terça.html
│   │       ├── 02_03 - Terça.json
│   │       ├── 02_03.html
│   │       ├── 02_03.json
│   │       ├── 02_03_2022 - Quarta.html
│   │       ├── 02_03_2022 - Quarta.json
│   │       ├── 02_04 - Sexta.html
│   │       ├── 02_04 - Sexta.json
│   │       ├── 02_04_2022 - Sábado.html
│   │       ├── 02_04_2022 - Sábado.json
│   │       ├── 02_04_2024_.html
│   │       ├── 02_04_2024_.json
│   │       ├── 02_05 - Domingo.html
│   │       ├── 02_05 - Domingo.json
│   │       ├── 02_05_2022 - Segunda.html
│   │       ├── 02_05_2022 - Segunda.json
│   │       ├── 02_06 - Quarta(1).html
│   │       ├── 02_06 - Quarta(1).json
│   │       ├── 02_06 - Quarta.html
│   │       ├── 02_06 - Quarta.json
│   │       ├── 02_06_2022 - Quinta.html
│   │       ├── 02_06_2022 - Quinta.json
│   │       ├── 02_07 - Sexta.html
│   │       ├── 02_07 - Sexta.json
│   │       ├── 02_07.html
│   │       ├── 02_07.json
│   │       ├── 02_08 - Segunda.html
│   │       ├── 02_08 - Segunda.json
│   │       ├── 02_08(1).html
│   │       ├── 02_08(1).json
│   │       ├── 02_08.html
│   │       ├── 02_08.json
│   │       ├── 02_08_21.html
│   │       ├── 02_08_21.json
│   │       ├── 02_09 - Quinta.html
│   │       ├── 02_09 - Quinta.json
│   │       ├── 02_09.html
│   │       ├── 02_09.json
│   │       ├── 02_10 - Sábado.html
│   │       ├── 02_10 - Sábado.json
│   │       ├── 02_11 - Segunda (Feriado).html
│   │       ├── 02_11 - Segunda (Feriado).json
│   │       ├── 02_11 - Terça (Feriado).html
│   │       ├── 02_11 - Terça (Feriado).json
│   │       ├── 02_12 - Planos_.html
│   │       ├── 02_12 - Planos_.json
│   │       ├── 02_12 - Quarta.html
│   │       ├── 02_12 - Quarta.json
│   │       ├── 02_12 - Quinta.html
│   │       ├── 02_12 - Quinta.json
│   │       ├── 02_12!!! - Quinta.html
│   │       ├── 02_12!!! - Quinta.json
│   │       ├── 02_12(1).html
│   │       ├── 02_12(1).json
│   │       ├── 02_12.html
│   │       ├── 02_12.json
│   │       ├── 03.09.20 - Quinta.html
│   │       ├── 03.09.20 - Quinta.json
│   │       ├── 03_01_2021 - Domingo.html
│   │       ├── 03_01_2021 - Domingo.json
│   │       ├── 03_01_22.html
│   │       ├── 03_01_22.json
│   │       ├── 03_02 - Quarta(1).html
│   │       ├── 03_02 - Quarta(1).json
│   │       ├── 03_02 - Quarta.html
│   │       ├── 03_02 - Quarta.json
│   │       ├── 03_02_2022 - Quinta.html
│   │       ├── 03_02_2022 - Quinta.json
│   │       ├── 03_03_2022 - Quinta.html
│   │       ├── 03_03_2022 - Quinta.json
│   │       ├── 03_04 - Sábado.html
│   │       ├── 03_04 - Sábado.json
│   │       ├── 03_04_2022 - Domingo.html
│   │       ├── 03_04_2022 - Domingo.json
│   │       ├── 03_05 - Segunda (Lembrete).html
│   │       ├── 03_05 - Segunda (Lembrete).json
│   │       ├── 03_05 - Segunda.html
│   │       ├── 03_05 - Segunda.json
│   │       ├── 03_05_2022 - Terça.html
│   │       ├── 03_05_2022 - Terça.json
│   │       ├── 03_06 - Quinta.html
│   │       ├── 03_06 - Quinta.json
│   │       ├── 03_06_2022 - Sexta.html
│   │       ├── 03_06_2022 - Sexta.json
│   │       ├── 03_07 - Sábado.html
│   │       ├── 03_07 - Sábado.json
│   │       ├── 03_08 - Terça.html
│   │       ├── 03_08 - Terça.json
│   │       ├── 03_09 - Sexta(1).html
│   │       ├── 03_09 - Sexta(1).json
│   │       ├── 03_09 - Sexta.html
│   │       ├── 03_09 - Sexta.json
│   │       ├── 03_10 - Domingo.html
│   │       ├── 03_10 - Domingo.json
│   │       ├── 03_10 - Sábado.html
│   │       ├── 03_10 - Sábado.json
│   │       ├── 03_10_2025_.html
│   │       ├── 03_10_2025_.json
│   │       ├── 03_11 - Quarta_.html
│   │       ├── 03_11 - Quarta_.json
│   │       ├── 03_11_2022.html
│   │       ├── 03_11_2022.json
│   │       ├── 03_12 - Quinta(1).html
│   │       ├── 03_12 - Quinta(1).json
│   │       ├── 03_12 - Quinta.html
│   │       ├── 03_12 - Quinta.json
│   │       ├── 03_12 - Sexta.html
│   │       ├── 03_12 - Sexta.json
│   │       ├── 04_01 - Segunda.html
│   │       ├── 04_01 - Segunda.json
│   │       ├── 04_01_21 - Segunda(1).html
│   │       ├── 04_01_21 - Segunda(1).json
│   │       ├── 04_01_21 - Segunda.html
│   │       ├── 04_01_21 - Segunda.json
│   │       ├── 04_01_21 - Terça.html
│   │       ├── 04_01_21 - Terça.json
│   │       ├── 04_02 - Quinta(1).html
│   │       ├── 04_02 - Quinta(1).json
│   │       ├── 04_02 - Quinta.html
│   │       ├── 04_02 - Quinta.json
│   │       ├── 04_02_2022 - Sexta.html
│   │       ├── 04_02_2022 - Sexta.json
│   │       ├── 04_03_2022 - Sexta.html
│   │       ├── 04_03_2022 - Sexta.json
│   │       ├── 04_04 - Domingo.html
│   │       ├── 04_04 - Domingo.json
│   │       ├── 04_04_2022 - Segunda.html
│   │       ├── 04_04_2022 - Segunda.json
│   │       ├── 04_05 - Terça (Planos Futuros).html
│   │       ├── 04_05 - Terça (Planos Futuros).json
│   │       ├── 04_05 - Terça.html
│   │       ├── 04_05 - Terça.json
│   │       ├── 04_05.html
│   │       ├── 04_05.json
│   │       ├── 04_05_2022 - Quarta.html
│   │       ├── 04_05_2022 - Quarta.json
│   │       ├── 04_06 - Sexta.html
│   │       ├── 04_06 - Sexta.json
│   │       ├── 04_06.html
│   │       ├── 04_06.json
│   │       ├── 04_06_2022 - Sábado_.html
│   │       ├── 04_06_2022 - Sábado_.json
│   │       ├── 04_07 - Domingo.html
│   │       ├── 04_07 - Domingo.json
│   │       ├── 04_08 - Quarta.html
│   │       ├── 04_08 - Quarta.json
│   │       ├── 04_09 - Sábado.html
│   │       ├── 04_09 - Sábado.json
│   │       ├── 04_09_20 - Sexta.html
│   │       ├── 04_09_20 - Sexta.json
│   │       ├── 04_10 - Domingo.html
│   │       ├── 04_10 - Domingo.json
│   │       ├── 04_10 - Segunda.html
│   │       ├── 04_10 - Segunda.json
│   │       ├── 04_11 - Quinta.html
│   │       ├── 04_11 - Quinta.json
│   │       ├── 04_12 - Sexta_.html
│   │       ├── 04_12 - Sexta_.json
│   │       ├── 04_12 - Sábado.html
│   │       ├── 04_12 - Sábado.json
│   │       ├── 04_12.html
│   │       ├── 04_12.json
│   │       ├── 05_01 - Terça (FOCUS)_.html
│   │       ├── 05_01 - Terça (FOCUS)_.json
│   │       ├── 05_01_21.html
│   │       ├── 05_01_21.json
│   │       ├── 05_01_22 - Quarta.html
│   │       ├── 05_01_22 - Quarta.json
│   │       ├── 05_02 - Sexta.html
│   │       ├── 05_02 - Sexta.json
│   │       ├── 05_02_2022 - Sábado.html
│   │       ├── 05_02_2022 - Sábado.json
│   │       ├── 05_03 - Sexta.html
│   │       ├── 05_03 - Sexta.json
│   │       ├── 05_03_2022 - Sábado.html
│   │       ├── 05_03_2022 - Sábado.json
│   │       ├── 05_04 - Segunda_.html
│   │       ├── 05_04 - Segunda_.json
│   │       ├── 05_04_2022 - Terça.html
│   │       ├── 05_04_2022 - Terça.json
│   │       ├── 05_05 - Quarta.html
│   │       ├── 05_05 - Quarta.json
│   │       ├── 05_05_2022 - Quinta.html
│   │       ├── 05_05_2022 - Quinta.json
│   │       ├── 05_06 - Sábado.html
│   │       ├── 05_06 - Sábado.json
│   │       ├── 05_06_2022 - Domingo_.html
│   │       ├── 05_06_2022 - Domingo_.json
│   │       ├── 05_07 - Segunda.html
│   │       ├── 05_07 - Segunda.json
│   │       ├── 05_08 - Quinta.html
│   │       ├── 05_08 - Quinta.json
│   │       ├── 05_08.html
│   │       ├── 05_08.json
│   │       ├── 05_09 - Domingo.html
│   │       ├── 05_09 - Domingo.json
│   │       ├── 05_09_20 - Sábado.html
│   │       ├── 05_09_20 - Sábado.json
│   │       ├── 05_10 -Terça.html
│   │       ├── 05_10 -Terça.json
│   │       ├── 05_11 - Sexta.html
│   │       ├── 05_11 - Sexta.json
│   │       ├── 05_11 at night time.html
│   │       ├── 05_11 at night time.json
│   │       ├── 05_11.html
│   │       ├── 05_11.json
│   │       ├── 05_11_20.html
│   │       ├── 05_11_20.json
│   │       ├── 05_12 - Domingo.html
│   │       ├── 05_12 - Domingo.json
│   │       ├── 05_12 - Sábado.html
│   │       ├── 05_12 - Sábado.json
│   │       ├── 06_01 - Quarta.html
│   │       ├── 06_01 - Quarta.json
│   │       ├── 06_01_22 - Quinta(1).html
│   │       ├── 06_01_22 - Quinta(1).json
│   │       ├── 06_01_22 - Quinta.html
│   │       ├── 06_01_22 - Quinta.json
│   │       ├── 06_02 - Sábado(1).html
│   │       ├── 06_02 - Sábado(1).json
│   │       ├── 06_02 - Sábado(2).html
│   │       ├── 06_02 - Sábado(2).json
│   │       ├── 06_02 - Sábado.html
│   │       ├── 06_02 - Sábado.json
│   │       ├── 06_02_2022 - Domingo.html
│   │       ├── 06_02_2022 - Domingo.json
│   │       ├── 06_03 - Sábado.html
│   │       ├── 06_03 - Sábado.json
│   │       ├── 06_03_2022 - Domingo.html
│   │       ├── 06_03_2022 - Domingo.json
│   │       ├── 06_04 - Terça.html
│   │       ├── 06_04 - Terça.json
│   │       ├── 06_04_2022 - Quarta.html
│   │       ├── 06_04_2022 - Quarta.json
│   │       ├── 06_05 - Quinta.html
│   │       ├── 06_05 - Quinta.json
│   │       ├── 06_05_2022 - Sexta.html
│   │       ├── 06_05_2022 - Sexta.json
│   │       ├── 06_06 - Domingo.html
│   │       ├── 06_06 - Domingo.json
│   │       ├── 06_06_2022 - Segunda_.html
│   │       ├── 06_06_2022 - Segunda_.json
│   │       ├── 06_07 - Terça.html
│   │       ├── 06_07 - Terça.json
│   │       ├── 06_08 - Sexta.html
│   │       ├── 06_08 - Sexta.json
│   │       ├── 06_09 - Segunda.html
│   │       ├── 06_09 - Segunda.json
│   │       ├── 06_09_20 - Domingo.html
│   │       ├── 06_09_20 - Domingo.json
│   │       ├── 06_10 - Quarta.html
│   │       ├── 06_10 - Quarta.json
│   │       ├── 06_10.html
│   │       ├── 06_10.json
│   │       ├── 06_11 - Sábado.html
│   │       ├── 06_11 - Sábado.json
│   │       ├── 06_11_20.html
│   │       ├── 06_11_20.json
│   │       ├── 06_12 - Domingo.html
│   │       ├── 06_12 - Domingo.json
│   │       ├── 06_12 - Segunda.html
│   │       ├── 06_12 - Segunda.json
│   │       ├── 06_12.html
│   │       ├── 06_12.json
│   │       ├── 07_01 - Quinta(1).html
│   │       ├── 07_01 - Quinta(1).json
│   │       ├── 07_01 - Quinta.html
│   │       ├── 07_01 - Quinta.json
│   │       ├── 07_01.html
│   │       ├── 07_01.json
│   │       ├── 07_01_22 - Sexta.html
│   │       ├── 07_01_22 - Sexta.json
│   │       ├── 07_02 - Domingo.html
│   │       ├── 07_02 - Domingo.json
│   │       ├── 07_02_2022 - Segunda.html
│   │       ├── 07_02_2022 - Segunda.json
│   │       ├── 07_02_2024_.html
│   │       ├── 07_02_2024_.json
│   │       ├── 07_03 - Domingo(1).html
│   │       ├── 07_03 - Domingo(1).json
│   │       ├── 07_03 - Domingo.html
│   │       ├── 07_03 - Domingo.json
│   │       ├── 07_03_2022 - Segunda.html
│   │       ├── 07_03_2022 - Segunda.json
│   │       ├── 07_04 - Quarta.html
│   │       ├── 07_04 - Quarta.json
│   │       ├── 07_04_2022 - Quinta.html
│   │       ├── 07_04_2022 - Quinta.json
│   │       ├── 07_05 - Sexta.html
│   │       ├── 07_05 - Sexta.json
│   │       ├── 07_05_2022 - Sábado.html
│   │       ├── 07_05_2022 - Sábado.json
│   │       ├── 07_06 - Segunda.html
│   │       ├── 07_06 - Segunda.json
│   │       ├── 07_06_2022 - Terça_.html
│   │       ├── 07_06_2022 - Terça_.json
│   │       ├── 07_07 - Quarta.html
│   │       ├── 07_07 - Quarta.json
│   │       ├── 07_08 - Sábado.html
│   │       ├── 07_08 - Sábado.json
│   │       ├── 07_09 - Terça (Feriado! XD).html
│   │       ├── 07_09 - Terça (Feriado! XD).json
│   │       ├── 07_09_20 - Segunda (Feriado!).html
│   │       ├── 07_09_20 - Segunda (Feriado!).json
│   │       ├── 07_10 - Quinta.html
│   │       ├── 07_10 - Quinta.json
│   │       ├── 07_11 - Domingo.html
│   │       ├── 07_11 - Domingo.json
│   │       ├── 07_11 - Sábado.html
│   │       ├── 07_11 - Sábado.json
│   │       ├── 07_11.html
│   │       ├── 07_11.json
│   │       ├── 07_12 - Terça.html
│   │       ├── 07_12 - Terça.json
│   │       ├── 08_01 - Sexta.html
│   │       ├── 08_01 - Sexta.json
│   │       ├── 08_01_2020.html
│   │       ├── 08_01_2020.json
│   │       ├── 08_01_2022 - Sábado.html
│   │       ├── 08_01_2022 - Sábado.json
│   │       ├── 08_02 - Segunda(1).html
│   │       ├── 08_02 - Segunda(1).json
│   │       ├── 08_02 - Segunda.html
│   │       ├── 08_02 - Segunda.json
│   │       ├── 08_02_2022 - Terça.html
│   │       ├── 08_02_2022 - Terça.json
│   │       ├── 08_03 - Segunda.html
│   │       ├── 08_03 - Segunda.json
│   │       ├── 08_03_20.html
│   │       ├── 08_03_20.json
│   │       ├── 08_03_2022 - Terça.html
│   │       ├── 08_03_2022 - Terça.json
│   │       ├── 08_04_2022 - Sexta.html
│   │       ├── 08_04_2022 - Sexta.json
│   │       ├── 08_05 - Sábado.html
│   │       ├── 08_05 - Sábado.json
│   │       ├── 08_05_2022 - Domingo.html
│   │       ├── 08_05_2022 - Domingo.json
│   │       ├── 08_06 - Terça_.html
│   │       ├── 08_06 - Terça_.json
│   │       ├── 08_06_2022 - Quarta_.html
│   │       ├── 08_06_2022 - Quarta_.json
│   │       ├── 08_07 - Quinta.html
│   │       ├── 08_07 - Quinta.json
│   │       ├── 08_08 - Domingo.html
│   │       ├── 08_08 - Domingo.json
│   │       ├── 08_09 - Quarta.html
│   │       ├── 08_09 - Quarta.json
│   │       ├── 08_09_20 - Terça.html
│   │       ├── 08_09_20 - Terça.json
│   │       ├── 08_10 - Segunda.html
│   │       ├── 08_10 - Segunda.json
│   │       ├── 08_10 - Sexta.html
│   │       ├── 08_10 - Sexta.json
│   │       ├── 08_10_22 - We did it!_.html
│   │       ├── 08_10_22 - We did it!_.json
│   │       ├── 08_11 - Domingo.html
│   │       ├── 08_11 - Domingo.json
│   │       ├── 08_12 - Quarta.html
│   │       ├── 08_12 - Quarta.json
│   │       ├── 08_12(1).html
│   │       ├── 08_12(1).json
│   │       ├── 08_12.html
│   │       ├── 08_12.json
│   │       ├── 09_01 - Sábado.html
│   │       ├── 09_01 - Sábado.json
│   │       ├── 09_01_2022 - Domingo.html
│   │       ├── 09_01_2022 - Domingo.json
│   │       ├── 09_02 - Terça.html
│   │       ├── 09_02 - Terça.json
│   │       ├── 09_02_2022 - Quarta.html
│   │       ├── 09_02_2022 - Quarta.json
│   │       ├── 09_02_2024 - O que houve_.html
│   │       ├── 09_02_2024 - O que houve_.json
│   │       ├── 09_03 - Terça.html
│   │       ├── 09_03 - Terça.json
│   │       ├── 09_03_2022 - Quarta.html
│   │       ├── 09_03_2022 - Quarta.json
│   │       ├── 09_04 - Sexta.html
│   │       ├── 09_04 - Sexta.json
│   │       ├── 09_04_2022 - Sábado.html
│   │       ├── 09_04_2022 - Sábado.json
│   │       ├── 09_05 - Domingo.html
│   │       ├── 09_05 - Domingo.json
│   │       ├── 09_05_2022 - Segunda.html
│   │       ├── 09_05_2022 - Segunda.json
│   │       ├── 09_06 - Quarta.html
│   │       ├── 09_06 - Quarta.json
│   │       ├── 09_06_2022 - Quinta.html
│   │       ├── 09_06_2022 - Quinta.json
│   │       ├── 09_07 - Sexta.html
│   │       ├── 09_07 - Sexta.json
│   │       ├── 09_08 - Segunda.html
│   │       ├── 09_08 - Segunda.json
│   │       ├── 09_09.html
│   │       ├── 09_09.json
│   │       ├── 09_09_20 - Quarta.html
│   │       ├── 09_09_20 - Quarta.json
│   │       ├── 09_09_21 - Quinta.html
│   │       ├── 09_09_21 - Quinta.json
│   │       ├── 09_10 - Sábado.html
│   │       ├── 09_10 - Sábado.json
│   │       ├── 09_10_2022 - We did it again_.html
│   │       ├── 09_10_2022 - We did it again_.json
│   │       ├── 09_10_21 - 1º Flora.html
│   │       ├── 09_10_21 - 1º Flora.json
│   │       ├── 09_11 - Terça.html
│   │       ├── 09_11 - Terça.json
│   │       ├── 09_12 - Quinta.html
│   │       ├── 09_12 - Quinta.json
│   │       ├── 09_12(1).html
│   │       ├── 09_12(1).json
│   │       ├── 09_12.html
│   │       ├── 09_12.json
│   │       ├── 1 Hambúrguer_.html
│   │       ├── 1 Hambúrguer_.json
│   │       ├── 1000 reais_.html
│   │       ├── 1000 reais_.json
│   │       ├── 10_01 - Domingo_.html
│   │       ├── 10_01 - Domingo_.json
│   │       ├── 10_01_2022 - Segunda.html
│   │       ├── 10_01_2022 - Segunda.json
│   │       ├── 10_02 - Quarta.html
│   │       ├── 10_02 - Quarta.json
│   │       ├── 10_02_2022 - Quinta.html
│   │       ├── 10_02_2022 - Quinta.json
│   │       ├── 10_03 - Quarta.html
│   │       ├── 10_03 - Quarta.json
│   │       ├── 10_03_2022 - Bupropiona (Aumento).html
│   │       ├── 10_03_2022 - Bupropiona (Aumento).json
│   │       ├── 10_03_2022 - Quinta.html
│   │       ├── 10_03_2022 - Quinta.json
│   │       ├── 10_04 - Sábado.html
│   │       ├── 10_04 - Sábado.json
│   │       ├── 10_04_2022 - Domingo.html
│   │       ├── 10_04_2022 - Domingo.json
│   │       ├── 10_05 - Planos_.html
│   │       ├── 10_05 - Planos_.json
│   │       ├── 10_05 - Segunda.html
│   │       ├── 10_05 - Segunda.json
│   │       ├── 10_05_2022 - Terça.html
│   │       ├── 10_05_2022 - Terça.json
│   │       ├── 10_06 - Quinta(1).html
│   │       ├── 10_06 - Quinta(1).json
│   │       ├── 10_06 - Quinta.html
│   │       ├── 10_06 - Quinta.json
│   │       ├── 10_06_2023.html
│   │       ├── 10_06_2023.json
│   │       ├── 10_07 - Sábado.html
│   │       ├── 10_07 - Sábado.json
│   │       ├── 10_08 - Terça.html
│   │       ├── 10_08 - Terça.json
│   │       ├── 10_08_21 - Poá.html
│   │       ├── 10_08_21 - Poá.json
│   │       ├── 10_09_20 - Quinta.html
│   │       ├── 10_09_20 - Quinta.json
│   │       ├── 10_09_21 - Sexta.html
│   │       ├── 10_09_21 - Sexta.json
│   │       ├── 10_10 - Domingo.html
│   │       ├── 10_10 - Domingo.json
│   │       ├── 10_11 - Quarta.html
│   │       ├── 10_11 - Quarta.json
│   │       ├── 10_11_20(1).html
│   │       ├── 10_11_20(1).json
│   │       ├── 10_11_20.html
│   │       ├── 10_11_20.json
│   │       ├── 10_11_2024_.html
│   │       ├── 10_11_2024_.json
│   │       ├── 10_12 - Quinta.html
│   │       ├── 10_12 - Quinta.json
│   │       ├── 10_12 - Sexta.html
│   │       ├── 10_12 - Sexta.json
│   │       ├── 11 alimentos que reduzem o colesterol.html
│   │       ├── 11 alimentos que reduzem o colesterol.json
│   │       ├── 11.08.20.html
│   │       ├── 11.08.20.json
│   │       ├── 11_01 - Segunda.html
│   │       ├── 11_01 - Segunda.json
│   │       ├── 11_01_2022 - Terça.html
│   │       ├── 11_01_2022 - Terça.json
│   │       ├── 11_02 - Quinta.html
│   │       ├── 11_02 - Quinta.json
│   │       ├── 11_02_2022 - Sexta.html
│   │       ├── 11_02_2022 - Sexta.json
│   │       ├── 11_03 - Quinta.html
│   │       ├── 11_03 - Quinta.json
│   │       ├── 11_03.html
│   │       ├── 11_03.json
│   │       ├── 11_03_2022 - Sexta.html
│   │       ├── 11_03_2022 - Sexta.json
│   │       ├── 11_03_21.html
│   │       ├── 11_03_21.json
│   │       ├── 11_04 - Domingo.html
│   │       ├── 11_04 - Domingo.json
│   │       ├── 11_04.html
│   │       ├── 11_04.json
│   │       ├── 11_04_2022 - Segunda.html
│   │       ├── 11_04_2022 - Segunda.json
│   │       ├── 11_05 - Terça.html
│   │       ├── 11_05 - Terça.json
│   │       ├── 11_05_2022 - Quarta.html
│   │       ├── 11_05_2022 - Quarta.json
│   │       ├── 11_06 - Sexta.html
│   │       ├── 11_06 - Sexta.json
│   │       ├── 11_07 - Domingo.html
│   │       ├── 11_07 - Domingo.json
│   │       ├── 11_07.html
│   │       ├── 11_07.json
│   │       ├── 11_07_22 - Atualizações.html
│   │       ├── 11_07_22 - Atualizações.json
│   │       ├── 11_08 - Quarta.html
│   │       ├── 11_08 - Quarta.json
│   │       ├── 11_08.html
│   │       ├── 11_08.json
│   │       ├── 11_08_22 - Nível 8 (de 1 à 10).html
│   │       ├── 11_08_22 - Nível 8 (de 1 à 10).json
│   │       ├── 11_09 - Sábado.html
│   │       ├── 11_09 - Sábado.json
│   │       ├── 11_10 - Domingo.html
│   │       ├── 11_10 - Domingo.json
│   │       ├── 11_10 - Segunda.html
│   │       ├── 11_10 - Segunda.json
│   │       ├── 11_11 - Quinta.html
│   │       ├── 11_11 - Quinta.json
│   │       ├── 11_12 - Sábado.html
│   │       ├── 11_12 - Sábado.json
│   │       ├── 11_12.html
│   │       ├── 11_12.json
│   │       ├── 12.08.20.html
│   │       ├── 12.08.20.json
│   │       ├── 12_01 - Terça.html
│   │       ├── 12_01 - Terça.json
│   │       ├── 12_01_2022 - Quarta.html
│   │       ├── 12_01_2022 - Quarta.json
│   │       ├── 12_02 - Sexta.html
│   │       ├── 12_02 - Sexta.json
│   │       ├── 12_02_2022 - Sábado.html
│   │       ├── 12_02_2022 - Sábado.json
│   │       ├── 12_03 - Sexta_.html
│   │       ├── 12_03 - Sexta_.json
│   │       ├── 12_03_2022 - Sábado.html
│   │       ├── 12_03_2022 - Sábado.json
│   │       ├── 12_04 - Segunda.html
│   │       ├── 12_04 - Segunda.json
│   │       ├── 12_04_2022 - Terça.html
│   │       ├── 12_04_2022 - Terça.json
│   │       ├── 12_05 - Quarta_.html
│   │       ├── 12_05 - Quarta_.json
│   │       ├── 12_05_2022 - Quinta.html
│   │       ├── 12_05_2022 - Quinta.json
│   │       ├── 12_06 - Sábado.html
│   │       ├── 12_06 - Sábado.json
│   │       ├── 12_07 - Segunda.html
│   │       ├── 12_07 - Segunda.json
│   │       ├── 12_08 - Quinta.html
│   │       ├── 12_08 - Quinta.json
│   │       ├── 12_09 - Domingo.html
│   │       ├── 12_09 - Domingo.json
│   │       ├── 12_09_20 - Sábado.html
│   │       ├── 12_09_20 - Sábado.json
│   │       ├── 12_10 - Segunda.html
│   │       ├── 12_10 - Segunda.json
│   │       ├── 12_10 - Terça (Feriado).html
│   │       ├── 12_10 - Terça (Feriado).json
│   │       ├── 12_10_2022.html
│   │       ├── 12_10_2022.json
│   │       ├── 12_11 - Sexta.html
│   │       ├── 12_11 - Sexta.json
│   │       ├── 12_11_20.html
│   │       ├── 12_11_20.json
│   │       ├── 12_11_21 - Friday.html
│   │       ├── 12_11_21 - Friday.json
│   │       ├── 12_12 - Domingo.html
│   │       ├── 12_12 - Domingo.json
│   │       ├── 13 filmes slasher não tão conhecidos que você prec.html
│   │       ├── 13 filmes slasher não tão conhecidos que você prec.json
│   │       ├── 13.08.20.html
│   │       ├── 13.08.20.json
│   │       ├── 13_01 - Quarta.html
│   │       ├── 13_01 - Quarta.json
│   │       ├── 13_01_2022 - Quinta.html
│   │       ├── 13_01_2022 - Quinta.json
│   │       ├── 13_02 - Sábado.html
│   │       ├── 13_02 - Sábado.json
│   │       ├── 13_02_2022 - Domingo.html
│   │       ├── 13_02_2022 - Domingo.json
│   │       ├── 13_03 - Sábado.html
│   │       ├── 13_03 - Sábado.json
│   │       ├── 13_03(1).html
│   │       ├── 13_03(1).json
│   │       ├── 13_03.html
│   │       ├── 13_03.json
│   │       ├── 13_03_2022 - Domingo.html
│   │       ├── 13_03_2022 - Domingo.json
│   │       ├── 13_04 - Terça.html
│   │       ├── 13_04 - Terça.json
│   │       ├── 13_04_2022 - Quarta.html
│   │       ├── 13_04_2022 - Quarta.json
│   │       ├── 13_05 - Quinta.html
│   │       ├── 13_05 - Quinta.json
│   │       ├── 13_05_2022 - Sexta.html
│   │       ├── 13_05_2022 - Sexta.json
│   │       ├── 13_06 - Domingo.html
│   │       ├── 13_06 - Domingo.json
│   │       ├── 13_06.html
│   │       ├── 13_06.json
│   │       ├── 13_07 - Terça.html
│   │       ├── 13_07 - Terça.json
│   │       ├── 13_08 - Sexta.html
│   │       ├── 13_08 - Sexta.json
│   │       ├── 13_09 - Segunda.html
│   │       ├── 13_09 - Segunda.json
│   │       ├── 13_09_20 - Domingo.html
│   │       ├── 13_09_20 - Domingo.json
│   │       ├── 13_09_21_.html
│   │       ├── 13_09_21_.json
│   │       ├── 13_10 - Quarta.html
│   │       ├── 13_10 - Quarta.json
│   │       ├── 13_11 - Sábado.html
│   │       ├── 13_11 - Sábado.json
│   │       ├── 13_12 - Domingo(1).html
│   │       ├── 13_12 - Domingo(1).json
│   │       ├── 13_12 - Domingo.html
│   │       ├── 13_12 - Domingo.json
│   │       ├── 13_12_2022.html
│   │       ├── 13_12_2022.json
│   │       ├── 13_12_20_.html
│   │       ├── 13_12_20_.json
│   │       ├── 13_12_21 - Segunda.html
│   │       ├── 13_12_21 - Segunda.json
│   │       ├── 14.04.23_.html
│   │       ├── 14.04.23_.json
│   │       ├── 14.08.20.html
│   │       ├── 14.08.20.json
│   │       ├── 1472599----74528--lop-3X4 ~ 1422254369 +_500_4 DIG.html
│   │       ├── 1472599----74528--lop-3X4 ~ 1422254369 +_500_4 DIG.json
│   │       ├── 14_01 - Quinta(1).html
│   │       ├── 14_01 - Quinta(1).json
│   │       ├── 14_01 - Quinta.html
│   │       ├── 14_01 - Quinta.json
│   │       ├── 14_01_2022 - Sexta.html
│   │       ├── 14_01_2022 - Sexta.json
│   │       ├── 14_02 - Domingo(1).html
│   │       ├── 14_02 - Domingo(1).json
│   │       ├── 14_02 - Domingo.html
│   │       ├── 14_02 - Domingo.json
│   │       ├── 14_02_2020.html
│   │       ├── 14_02_2020.json
│   │       ├── 14_02_2022 - Segunda.html
│   │       ├── 14_02_2022 - Segunda.json
│   │       ├── 14_03 - Domingo.html
│   │       ├── 14_03 - Domingo.json
│   │       ├── 14_03.html
│   │       ├── 14_03.json
│   │       ├── 14_03_2022 - Segunda.html
│   │       ├── 14_03_2022 - Segunda.json
│   │       ├── 14_04 - Quarta.html
│   │       ├── 14_04 - Quarta.json
│   │       ├── 14_04_2022 - Quinta.html
│   │       ├── 14_04_2022 - Quinta.json
│   │       ├── 14_05 - Sexta.html
│   │       ├── 14_05 - Sexta.json
│   │       ├── 14_05_2022 - Sábado.html
│   │       ├── 14_05_2022 - Sábado.json
│   │       ├── 14_06 - Segunda.html
│   │       ├── 14_06 - Segunda.json
│   │       ├── 14_06.html
│   │       ├── 14_06.json
│   │       ├── 14_07 - Quarta.html
│   │       ├── 14_07 - Quarta.json
│   │       ├── 14_08 - Sábado.html
│   │       ├── 14_08 - Sábado.json
│   │       ├── 14_09 - Terça.html
│   │       ├── 14_09 - Terça.json
│   │       ├── 14_09_20 - Segunda.html
│   │       ├── 14_09_20 - Segunda.json
│   │       ├── 14_10 - Quinta.html
│   │       ├── 14_10 - Quinta.json
│   │       ├── 14_10_2022_.html
│   │       ├── 14_10_2022_.json
│   │       ├── 14_11 - Domingo.html
│   │       ├── 14_11 - Domingo.json
│   │       ├── 14_11 - Sábado.html
│   │       ├── 14_11 - Sábado.json
│   │       ├── 14_11.html
│   │       ├── 14_11.json
│   │       ├── 14_12 - Segunda_.html
│   │       ├── 14_12 - Segunda_.json
│   │       ├── 14_12 - Terça.html
│   │       ├── 14_12 - Terça.json
│   │       ├── 14° Dia Do Mês_.html
│   │       ├── 14° Dia Do Mês_.json
│   │       ├── 15.08.2023.html
│   │       ├── 15.08.2023.json
│   │       ├── 15.08.html
│   │       ├── 15.08.json
│   │       ├── 1593135816249.41236354.png
│   │       ├── 1593135816283.1518824169.png
│   │       ├── 1593135816297.1367752723.png
│   │       ├── 1595570407139.630363280.png
│   │       ├── 1597388912326.1728060902.jpg
│   │       ├── 1597936852593.1232715804.png
│   │       ├── 1598020249161.427319734.png
│   │       ├── 1598020331068.224095632.png
│   │       ├── 1598020409159.1632331468.png
│   │       ├── 1598022181920.1265267036.png
│   │       ├── 1598022307294.1984223374.png
│   │       ├── 1599147779206.851390076.png
│   │       ├── 1599147790274.207080206.png
│   │       ├── 1599319165125.544515033.png
│   │       ├── 1599363270549.20743598.jpg
│   │       ├── 1599952725899.1051048332.png
│   │       ├── 15_01 - Sexta.html
│   │       ├── 15_01 - Sexta.json
│   │       ├── 15_01_2022 - Sábado.html
│   │       ├── 15_01_2022 - Sábado.json
│   │       ├── 15_02 - Segunda(1).html
│   │       ├── 15_02 - Segunda(1).json
│   │       ├── 15_02 - Segunda.html
│   │       ├── 15_02 - Segunda.json
│   │       ├── 15_02_2022 - Terça.html
│   │       ├── 15_02_2022 - Terça.json
│   │       ├── 15_03 - Segunda.html
│   │       ├── 15_03 - Segunda.json
│   │       ├── 15_03_2022 - Terça.html
│   │       ├── 15_03_2022 - Terça.json
│   │       ├── 15_04 - Quinta.html
│   │       ├── 15_04 - Quinta.json
│   │       ├── 15_04_2022 - Sexta.html
│   │       ├── 15_04_2022 - Sexta.json
│   │       ├── 15_05 - Sábado_.html
│   │       ├── 15_05 - Sábado_.json
│   │       ├── 15_05_2022 - Domingo.html
│   │       ├── 15_05_2022 - Domingo.json
│   │       ├── 15_06 - Terça.html
│   │       ├── 15_06 - Terça.json
│   │       ├── 15_06.html
│   │       ├── 15_06.json
│   │       ├── 15_07 - Quinta.html
│   │       ├── 15_07 - Quinta.json
│   │       ├── 15_07_22.html
│   │       ├── 15_07_22.json
│   │       ├── 15_08 - Domingo.html
│   │       ├── 15_08 - Domingo.json
│   │       ├── 15_09 - Quarta.html
│   │       ├── 15_09 - Quarta.json
│   │       ├── 15_10 - Sexta.html
│   │       ├── 15_10 - Sexta.json
│   │       ├── 15_11 - Domingo.html
│   │       ├── 15_11 - Domingo.json
│   │       ├── 15_11_20.html
│   │       ├── 15_11_20.json
│   │       ├── 15_11_22 - 20_15.html
│   │       ├── 15_11_22 - 20_15.json
│   │       ├── 15_12 - Quarta.html
│   │       ├── 15_12 - Quarta.json
│   │       ├── 16.08.20.html
│   │       ├── 16.08.20.json
│   │       ├── 1600528416533.1237425881.png
│   │       ├── 1601215727226.115140339.png
│   │       ├── 1604180768422.2054971726.jpg
│   │       ├── 1604180768455.2036238501.jpg
│   │       ├── 1606684500630.1333235569.png
│   │       ├── 1606684500692.2118767543.png
│   │       ├── 1606684500703.1273209285.png
│   │       ├── 1606684500712.845120842.png
│   │       ├── 1608009084686.336444339.png
│   │       ├── 1608095853143.1764816157.png
│   │       ├── 1608704501843.974937307.png
│   │       ├── 1609305380806.284622668.png
│   │       ├── 1609350503001.1598829862.png
│   │       ├── 1609350514408.2061183844.png
│   │       ├── 1609384356383.652265564.png
│   │       ├── 1609520587809.721846873.png
│   │       ├── 1610085778488.387301297.png
│   │       ├── 1610085783930.583265286.png
│   │       ├── 1610085790149.1046831027.png
│   │       ├── 1610085795592.1533592725.png
│   │       ├── 1610085804446.584654170.png
│   │       ├── 1610085816028.262198349.png
│   │       ├── 1611055474225.111966093.png
│   │       ├── 1611467046280.678854136.png
│   │       ├── 1611467181399.824489612.png
│   │       ├── 1611639120697.1926425192.png
│   │       ├── 1611639135965.1839451148.png
│   │       ├── 1611644681018.1317533993.jpg
│   │       ├── 1611891666276.7687555.png
│   │       ├── 1611891693832.1637544724.png
│   │       ├── 1611891840766.1892582364.png
│   │       ├── 1611892323277.2105810235.png
│   │       ├── 1611892364280.1513017033.png
│   │       ├── 1612121228461.259320356.png
│   │       ├── 1612140081189.1839325546.png
│   │       ├── 1612625870409.2074288646.png
│   │       ├── 1612924293949.1223844783.png
│   │       ├── 1613263427007.17643191.png
│   │       ├── 1613263855738.679392849.png
│   │       ├── 1613263875186.48313861.png
│   │       ├── 1613266415287.869074245.png
│   │       ├── 1613266702847.816694836.png
│   │       ├── 1613267209577.1535060100.png
│   │       ├── 1613267214531.527997097.png
│   │       ├── 1613714194848.2113221030.png
│   │       ├── 1614265318161.1097763866.png
│   │       ├── 1614265490502.581435498.png
│   │       ├── 1614266447773.563109155.png
│   │       ├── 1614322051407.964241543.png
│   │       ├── 1614481949380.1772592945.png
│   │       ├── 1614482054731.1477578720.png
│   │       ├── 1614482075975.293035677.png
│   │       ├── 1614482097285.743622245.png
│   │       ├── 1614482124343.2071059733.png
│   │       ├── 1614496834738.850358869.png
│   │       ├── 1614562134238.904702272.png
│   │       ├── 1614580101028.1129027455.png
│   │       ├── 1614582069267.130821302.png
│   │       ├── 1614837328376.1544017481.png
│   │       ├── 1614958245955.1363222058.png
│   │       ├── 1615086908207.1618152340.png
│   │       ├── 1615093447733.81034357.png
│   │       ├── 1615204442249.1778602873.png
│   │       ├── 1616129163105.1624129545.png
│   │       ├── 1616216691688.261792821.png
│   │       ├── 1616392604714.1435359858.png
│   │       ├── 1616392758064.1470562617.png
│   │       ├── 1616481841222.1761529806.png
│   │       ├── 1616482265289.2093534418.png
│   │       ├── 1616644024024.1155382630.png
│   │       ├── 1616830551796.166584354.png
│   │       ├── 1616873736547.820094738.png
│   │       ├── 1617178477762.904215733.png
│   │       ├── 1617349736167.522138785.png
│   │       ├── 1617778793648.392086164.png
│   │       ├── 1618804342303.1262863385.png
│   │       ├── 1621924198329.2115841910.png
│   │       ├── 1622958937303.1361183265.png
│   │       ├── 1625022183126.1620314017.jpg
│   │       ├── 1625022183175.1834049165.jpg
│   │       ├── 1625031954029.713862260.png
│   │       ├── 1625115307465.935020193.jpg
│   │       ├── 1625377568823.1219173944.png
│   │       ├── 1626401106246.1215556194.png
│   │       ├── 1626579125760.1650105369.png
│   │       ├── 1626932948945.1830135614.jpg
│   │       ├── 1627179796558.2074173935.png
│   │       ├── 1627260137349.588148274.png
│   │       ├── 1627348071320.616988398.png
│   │       ├── 1627950183208.209034638.png
│   │       ├── 1627950190106.1905014825.png
│   │       ├── 1628729764259.1631411596.png
│   │       ├── 1629076195612.1639490849.jpg
│   │       ├── 1629651205229.1975884950.png
│   │       ├── 1629730307143.1563999336.png
│   │       ├── 1629732974735.1274203673.png
│   │       ├── 1629732992264.689269304.png
│   │       ├── 1629896263708.1854141730.png
│   │       ├── 1630267721822.706270211.png
│   │       ├── 1630267823495.822716119.png
│   │       ├── 1630512125617.109741694.png
│   │       ├── 1630550821401.1852273134.png
│   │       ├── 1630635884653.1828315969.png
│   │       ├── 1630635927872.414164076.png
│   │       ├── 1630635947302.1054096962.png
│   │       ├── 1630636081075.1134898176.png
│   │       ├── 1630664584071.595146522.png
│   │       ├── 1630664604219.1585236958.png
│   │       ├── 1630778099434.512124764.jpg
│   │       ├── 1630980606128.1957686150.png
│   │       ├── 1631756981598.516623777.png
│   │       ├── 1631757003439.1978577595.png
│   │       ├── 1631757042190.1155161001.png
│   │       ├── 1631757094729.2058895227.png
│   │       ├── 1631757286377.484722745.png
│   │       ├── 1631757307848.1899380604.png
│   │       ├── 1631757419843.1362923042.png
│   │       ├── 1631881504573.1876600083.png
│   │       ├── 1632100904736.1218646295.png
│   │       ├── 1632101021100.1872794567.png
│   │       ├── 1632101029444.894651761.png
│   │       ├── 1632104208461.1406017034.png
│   │       ├── 1632185306182.798358382.png
│   │       ├── 1632240596625.652583098.png
│   │       ├── 1632240599310.423718937.png
│   │       ├── 1635506512687.1040955218.png
│   │       ├── 1635506546811.2117402769.png
│   │       ├── 1635506586002.932020823.png
│   │       ├── 1635506712484.7415865.png
│   │       ├── 1636764598060.623439531.png
│   │       ├── 1636922430400.1849894540.png
│   │       ├── 1636976891576.544751263.png
│   │       ├── 1637024353072.329587558.gif
│   │       ├── 1637027779015.1448065973.png
│   │       ├── 1637191235174.562999417.jpg
│   │       ├── 1637752592621.1275569487.png
│   │       ├── 1637894426341.435022661.png
│   │       ├── 1637894569126.467307212.png
│   │       ├── 1638144807503.746026341.png
│   │       ├── 1638362877110.854100107.png
│   │       ├── 1638362895200.299861359.png
│   │       ├── 1638406202146.1759456422.png
│   │       ├── 1638406236729.2001957635.png
│   │       ├── 1638443447798.1728823544.png
│   │       ├── 1638450510760.524437589.png
│   │       ├── 1638450528515.228281218.png
│   │       ├── 1638450600346.1046649850.png
│   │       ├── 1638450816013.698978021.png
│   │       ├── 1638450841666.2015077659.png
│   │       ├── 1638496422108.564013753.png
│   │       ├── 1638617987784.586482987.png
│   │       ├── 1638618059222.964514703.jpg
│   │       ├── 1638618090948.1225791628.jpg
│   │       ├── 1638618120758.51603884.jpg
│   │       ├── 1638618145878.1022018432.jpg
│   │       ├── 1638618201407.499776406.jpg
│   │       ├── 1638618272686.1779153622.jpg
│   │       ├── 1638666793449.2123857529.png
│   │       ├── 1639357614573.2116830426.png
│   │       ├── 1639617882861.1014109160.png
│   │       ├── 1639617973895.649892833.png
│   │       ├── 1639617981696.1137892685.png
│   │       ├── 1639618042522.1133241460.png
│   │       ├── 1639618205049.33990183.png
│   │       ├── 1639618265933.1515191463.png
│   │       ├── 1640631596227.918839131.png
│   │       ├── 1641841406065.688952409.png
│   │       ├── 1642100641791.587603510.png
│   │       ├── 1642279530040.102667363.png
│   │       ├── 1642532177708.863901994.jpg
│   │       ├── 1642532370792.1651886883.jpg
│   │       ├── 1642536402878.980361984.png
│   │       ├── 1642536457029.1585787306.png
│   │       ├── 1644659922447.1946790276.png
│   │       ├── 1648823321303.1080632249.png
│   │       ├── 16_01 - Sábado.html
│   │       ├── 16_01 - Sábado.json
│   │       ├── 16_01_2022 - Domingo.html
│   │       ├── 16_01_2022 - Domingo.json
│   │       ├── 16_01_2023 - Brainstorm (sem revisão).html
│   │       ├── 16_01_2023 - Brainstorm (sem revisão).json
│   │       ├── 16_02 - Terça.html
│   │       ├── 16_02 - Terça.json
│   │       ├── 16_02.html
│   │       ├── 16_02.json
│   │       ├── 16_02_2022 - Quarta.html
│   │       ├── 16_02_2022 - Quarta.json
│   │       ├── 16_03 - Terça.html
│   │       ├── 16_03 - Terça.json
│   │       ├── 16_03.html
│   │       ├── 16_03.json
│   │       ├── 16_03_2022 - Quarta.html
│   │       ├── 16_03_2022 - Quarta.json
│   │       ├── 16_04 - Sexta(1).html
│   │       ├── 16_04 - Sexta(1).json
│   │       ├── 16_04 - Sexta.html
│   │       ├── 16_04 - Sexta.json
│   │       ├── 16_04_2022 - Sábado.html
│   │       ├── 16_04_2022 - Sábado.json
│   │       ├── 16_05 - Domingo ✔.html
│   │       ├── 16_05 - Domingo ✔.json
│   │       ├── 16_05 - Domingo.html
│   │       ├── 16_05 - Domingo.json
│   │       ├── 16_05_2022 - Segunda.html
│   │       ├── 16_05_2022 - Segunda.json
│   │       ├── 16_06 - Quarta.html
│   │       ├── 16_06 - Quarta.json
│   │       ├── 16_06.html
│   │       ├── 16_06.json
│   │       ├── 16_07 - Sexta.html
│   │       ├── 16_07 - Sexta.json
│   │       ├── 16_08 - Segunda.html
│   │       ├── 16_08 - Segunda.json
│   │       ├── 16_09 - Quinta.html
│   │       ├── 16_09 - Quinta.json
│   │       ├── 16_10 - Sexta-Feira.html
│   │       ├── 16_10 - Sexta-Feira.json
│   │       ├── 16_10 - Sábado.html
│   │       ├── 16_10 - Sábado.json
│   │       ├── 16_10.html
│   │       ├── 16_10.json
│   │       ├── 16_11 - Segunda (Feriado XD)_.html
│   │       ├── 16_11 - Segunda (Feriado XD)_.json
│   │       ├── 16_11 - Segunda.html
│   │       ├── 16_11 - Segunda.json
│   │       ├── 16_11.html
│   │       ├── 16_11.json
│   │       ├── 16_12 - Quarta.html
│   │       ├── 16_12 - Quarta.json
│   │       ├── 16_12 - Quinta.html
│   │       ├── 16_12 - Quinta.json
│   │       ├── 16_12_2022_.html
│   │       ├── 16_12_2022_.json
│   │       ├── 17.08.20.html
│   │       ├── 17.08.20.json
│   │       ├── 1738093c465.9fc8ba23c3122c1a.jpg
│   │       ├── 173daa5effa.b133b6cf17c0037f.jpg
│   │       ├── 173daa94e9d.878578eb526d1d9a.jpg
│   │       ├── 1742d5d0ef9.ab50c2259950829f.jpg
│   │       ├── 1742d5d8da2.8feb5beb7404b20c.jpg
│   │       ├── 175178c8220.9d99eab240252134.jpg
│   │       ├── 17524aa1b44.8e5c7168b3698c1e.jpg
│   │       ├── 17570223d34.83a7efd4bf30e5eb.png
│   │       ├── 176c804dea8.91a9b2366aebf318.jpg
│   │       ├── 177b5852611.8d13cdcd687110e6.png
│   │       ├── 177df28507b.97f4275c782b50d2.png
│   │       ├── 178032cd669.8da1b1a60fa5a9f9.jpg
│   │       ├── 17850c05ad8.bbee2b1741dd947e.jpg
│   │       ├── 17850c05afb.867db91569bf7e90.jpg
│   │       ├── 178554660a6.b624c7ba4fadfffb.jpg
│   │       ├── 178554660cd.9a3a26e2b04970c5.jpg
│   │       ├── 17855d13624.a0a43a003c46b604.jpg
│   │       ├── 1786679b2be.bfed593fdc8de96d.jpg
│   │       ├── 17879960cc3.91d71a502f3cfd90.jpg
│   │       ├── 1787a95d2e9.9b38eb33ffb97890.jpg
│   │       ├── 178e500a761.94a264402aeb4a15.jpg
│   │       ├── 178f1689151.8bf81a3b27e390df.jpg
│   │       ├── 178f16f3f90.b2a0869157c862f7.jpg
│   │       ├── 178fc0896f9.851581bd60bbf308.jpg
│   │       ├── 17_01 - Domingo(1).html
│   │       ├── 17_01 - Domingo(1).json
│   │       ├── 17_01 - Domingo.html
│   │       ├── 17_01 - Domingo.json
│   │       ├── 17_01_2022 - Segunda.html
│   │       ├── 17_01_2022 - Segunda.json
│   │       ├── 17_02 - Quarta(1).html
│   │       ├── 17_02 - Quarta(1).json
│   │       ├── 17_02 - Quarta.html
│   │       ├── 17_02 - Quarta.json
│   │       ├── 17_02_2022 - Quinta.html
│   │       ├── 17_02_2022 - Quinta.json
│   │       ├── 17_03 - Quarta.html
│   │       ├── 17_03 - Quarta.json
│   │       ├── 17_03_2022 - Quinta.html
│   │       ├── 17_03_2022 - Quinta.json
│   │       ├── 17_04 - Sábado.html
│   │       ├── 17_04 - Sábado.json
│   │       ├── 17_04_2022 - Domingo.html
│   │       ├── 17_04_2022 - Domingo.json
│   │       ├── 17_05 - Segunda.html
│   │       ├── 17_05 - Segunda.json
│   │       ├── 17_05_2022 - Terça.html
│   │       ├── 17_05_2022 - Terça.json
│   │       ├── 17_06 - Quinta.html
│   │       ├── 17_06 - Quinta.json
│   │       ├── 17_07 - Sábado.html
│   │       ├── 17_07 - Sábado.json
│   │       ├── 17_07_22.html
│   │       ├── 17_07_22.json
│   │       ├── 17_08 - Terça.html
│   │       ├── 17_08 - Terça.json
│   │       ├── 17_09 - Sexta.html
│   │       ├── 17_09 - Sexta.json
│   │       ├── 17_09_20.html
│   │       ├── 17_09_20.json
│   │       ├── 17_09_2021.html
│   │       ├── 17_09_2021.json
│   │       ├── 17_10 - Domingo.html
│   │       ├── 17_10 - Domingo.json
│   │       ├── 17_10 - Sábado.html
│   │       ├── 17_10 - Sábado.json
│   │       ├── 17_11 - Terça(1).html
│   │       ├── 17_11 - Terça(1).json
│   │       ├── 17_11 - Terça(2).html
│   │       ├── 17_11 - Terça(2).json
│   │       ├── 17_11 - Terça.html
│   │       ├── 17_11 - Terça.json
│   │       ├── 17_12 - Quinta.html
│   │       ├── 17_12 - Quinta.json
│   │       ├── 17_12 - Sexta.html
│   │       ├── 17_12 - Sexta.json
│   │       ├── 17a0321169c.93641cf61699b014.jpg
│   │       ├── 17b26558176.a64964f4c4343aaf.jpg
│   │       ├── 17c2d699e9a.884ca6646920f1ce.png
│   │       ├── 17c42793ccc.96fab102f0aeec2e.jpg
│   │       ├── 17c4279a07d.a9a039a1ef267c76.jpg
│   │       ├── 17ca8f91ff8.ad1e6922b14a56b6.png
│   │       ├── 17ca908b1c1.b3bbd9a8d867a2f1.png
│   │       ├── 17d0685f7e7.8be685a2b6d72f98.png
│   │       ├── 17d20e9ee4d.a0d12027530244b5.jpg
│   │       ├── 17d47ff7cab.a764179976be9eb2.png
│   │       ├── 17eaba8ce81.b9f48fc05d75a955.jpg
│   │       ├── 17ef913259b.9fbbab5bc11d07de.png
│   │       ├── 18.08.20.html
│   │       ├── 18.08.20.json
│   │       ├── 181c429d62a.9cd52f3cb785f3f3.jpg
│   │       ├── 1828d1164fa.8d0c5774b978ac59.png
│   │       ├── 18_01 - Segunda.html
│   │       ├── 18_01 - Segunda.json
│   │       ├── 18_01_2022 - Terça.html
│   │       ├── 18_01_2022 - Terça.json
│   │       ├── 18_02 - Quinta(1).html
│   │       ├── 18_02 - Quinta(1).json
│   │       ├── 18_02 - Quinta.html
│   │       ├── 18_02 - Quinta.json
│   │       ├── 18_02_2022 - Sexta.html
│   │       ├── 18_02_2022 - Sexta.json
│   │       ├── 18_03 - Quinta.html
│   │       ├── 18_03 - Quinta.json
│   │       ├── 18_03.html
│   │       ├── 18_03.json
│   │       ├── 18_03_2022 - Sexta.html
│   │       ├── 18_03_2022 - Sexta.json
│   │       ├── 18_04 - Domingo.html
│   │       ├── 18_04 - Domingo.json
│   │       ├── 18_04_2022 - Segunda.html
│   │       ├── 18_04_2022 - Segunda.json
│   │       ├── 18_05 - Terça(1).html
│   │       ├── 18_05 - Terça(1).json
│   │       ├── 18_05 - Terça.html
│   │       ├── 18_05 - Terça.json
│   │       ├── 18_05_2022 - Quarta.html
│   │       ├── 18_05_2022 - Quarta.json
│   │       ├── 18_06 - Sexta.html
│   │       ├── 18_06 - Sexta.json
│   │       ├── 18_07 - Domingo.html
│   │       ├── 18_07 - Domingo.json
│   │       ├── 18_07.html
│   │       ├── 18_07.json
│   │       ├── 18_08 - Quarta.html
│   │       ├── 18_08 - Quarta.json
│   │       ├── 18_09 - Sábado.html
│   │       ├── 18_09 - Sábado.json
│   │       ├── 18_10 - Domingo.html
│   │       ├── 18_10 - Domingo.json
│   │       ├── 18_10 - Segunda.html
│   │       ├── 18_10 - Segunda.json
│   │       ├── 18_11 - Quarta(1).html
│   │       ├── 18_11 - Quarta(1).json
│   │       ├── 18_11 - Quarta.html
│   │       ├── 18_11 - Quarta.json
│   │       ├── 18_11 - Quinta.html
│   │       ├── 18_11 - Quinta.json
│   │       ├── 18_11_21 - Poá XD.html
│   │       ├── 18_11_21 - Poá XD.json
│   │       ├── 18_12 - Sexta.html
│   │       ├── 18_12 - Sexta.json
│   │       ├── 18_12 - Sábado.html
│   │       ├── 18_12 - Sábado.json
│   │       ├── 18b8ad676e7.9e455c76166caa21.png
│   │       ├── 18ba5c679e6.93a072d4422f34c6.png
│   │       ├── 18bb4e1f0fb.bab56fd0ea5c2f81.png
│   │       ├── 18bb9f36e6d.b06d70c24792d413.png
│   │       ├── 19.08.20.html
│   │       ├── 19.08.20.json
│   │       ├── 198dce8e7c2.835246f3b4da79b2.jpg
│   │       ├── 198dce90b10.85ac4cca89e517bb.jpg
│   │       ├── 198dce9efd9.b222981b3f40f0f6.jpg
│   │       ├── 198dcea286a.898aa40356a36cef.jpg
│   │       ├── 198dcea4b3f.8cd150a0465c90f9.jpg
│   │       ├── 19_01 - Terça.html
│   │       ├── 19_01 - Terça.json
│   │       ├── 19_01 - Terça_.html
│   │       ├── 19_01 - Terça_.json
│   │       ├── 19_01_2022 - Quarta.html
│   │       ├── 19_01_2022 - Quarta.json
│   │       ├── 19_02 - Sexta.html
│   │       ├── 19_02 - Sexta.json
│   │       ├── 19_02_2022 - Sábado.html
│   │       ├── 19_02_2022 - Sábado.json
│   │       ├── 19_03 - Sexta.html
│   │       ├── 19_03 - Sexta.json
│   │       ├── 19_03_2022 - Sábado.html
│   │       ├── 19_03_2022 - Sábado.json
│   │       ├── 19_04 - Segunda.html
│   │       ├── 19_04 - Segunda.json
│   │       ├── 19_04_2022 - Terça.html
│   │       ├── 19_04_2022 - Terça.json
│   │       ├── 19_05 - Quarta.html
│   │       ├── 19_05 - Quarta.json
│   │       ├── 19_05_2022 - Quinta.html
│   │       ├── 19_05_2022 - Quinta.json
│   │       ├── 19_06 - Sábado.html
│   │       ├── 19_06 - Sábado.json
│   │       ├── 19_06_20.html
│   │       ├── 19_06_20.json
│   │       ├── 19_07 - Segunda.html
│   │       ├── 19_07 - Segunda.json
│   │       ├── 19_07_22.html
│   │       ├── 19_07_22.json
│   │       ├── 19_08 - Quinta.html
│   │       ├── 19_08 - Quinta.json
│   │       ├── 19_08_21.html
│   │       ├── 19_08_21.json
│   │       ├── 19_09 - Domingo.html
│   │       ├── 19_09 - Domingo.json
│   │       ├── 19_09_20.html
│   │       ├── 19_09_20.json
│   │       ├── 19_10 - Segunda.html
│   │       ├── 19_10 - Segunda.json
│   │       ├── 19_10 - Terça.html
│   │       ├── 19_10 - Terça.json
│   │       ├── 19_11 - Quinta.html
│   │       ├── 19_11 - Quinta.json
│   │       ├── 19_11 - Sexta.html
│   │       ├── 19_11 - Sexta.json
│   │       ├── 19_11.html
│   │       ├── 19_11.json
│   │       ├── 19_12 - Domingo.html
│   │       ├── 19_12 - Domingo.json
│   │       ├── 19_12 - Sábado.html
│   │       ├── 19_12 - Sábado.json
│   │       ├── 1_2 #1.html
│   │       ├── 1_2 #1.json
│   │       ├── 1_2 joint #1.html
│   │       ├── 1_2 joint #1.json
│   │       ├── 1_4 #2.html
│   │       ├── 1_4 #2.json
│   │       ├── 1_4 #3.html
│   │       ├── 1_4 #3.json
│   │       ├── 1_4 #4.html
│   │       ├── 1_4 #4.json
│   │       ├── 1_4 #5.html
│   │       ├── 1_4 #5.json
│   │       ├── 1_4 #6.html
│   │       ├── 1_4 #6.json
│   │       ├── 1_4 #7.html
│   │       ├── 1_4 #7.json
│   │       ├── 1_4 #8.html
│   │       ├── 1_4 #8.json
│   │       ├── 1_4 #9.html
│   │       ├── 1_4 #9.json
│   │       ├── 1_4.html
│   │       ├── 1_4.json
│   │       ├── 1º Day.html
│   │       ├── 1º Day.json
│   │       ├── 1º Experiência (Weed cultivada).html
│   │       ├── 1º Experiência (Weed cultivada).json
│   │       ├── 1º Música - Inverno_ EU TÔ EM JUNHO XD E ESTÁ FUCK.html
│   │       ├── 1º Música - Inverno_ EU TÔ EM JUNHO XD E ESTÁ FUCK.json
│   │       ├── 1º Sober Day - Roteiro (13_12_21).html
│   │       ├── 1º Sober Day - Roteiro (13_12_21).json
│   │       ├── 20.08.20.html
│   │       ├── 20.08.20.json
│   │       ├── 2023-09-30T18_49_34.760-03_00.html
│   │       ├── 2023-09-30T18_49_34.760-03_00.json
│   │       ├── 2023-10-31T21_59_29.275-03_00.html
│   │       ├── 2023-10-31T21_59_29.275-03_00.json
│   │       ├── 2023-11-10T16_17_13.216-03_00.html
│   │       ├── 2023-11-10T16_17_13.216-03_00.json
│   │       ├── 2023-11-20T22_06_14.851-03_00.html
│   │       ├── 2023-11-20T22_06_14.851-03_00.json
│   │       ├── 2023-11-20T22_06_15.610-03_00.html
│   │       ├── 2023-11-20T22_06_15.610-03_00.json
│   │       ├── 2023-11-20T22_06_15.871-03_00.html
│   │       ├── 2023-11-20T22_06_15.871-03_00.json
│   │       ├── 2023-11-20T22_06_17.441-03_00.html
│   │       ├── 2023-11-20T22_06_17.441-03_00.json
│   │       ├── 2023-11-20T22_06_17.748-03_00.html
│   │       ├── 2023-11-20T22_06_17.748-03_00.json
│   │       ├── 2023-11-20T22_06_18.563-03_00.html
│   │       ├── 2023-11-20T22_06_18.563-03_00.json
│   │       ├── 2023-11-20T22_06_19.318-03_00.html
│   │       ├── 2023-11-20T22_06_19.318-03_00.json
│   │       ├── 2023-11-20T22_06_19.494-03_00.html
│   │       ├── 2023-11-20T22_06_19.494-03_00.json
│   │       ├── 2023-11-20T22_06_19.752-03_00.html
│   │       ├── 2023-11-20T22_06_19.752-03_00.json
│   │       ├── 2023-11-20T22_06_20.512-03_00.html
│   │       ├── 2023-11-20T22_06_20.512-03_00.json
│   │       ├── 2023-11-20T22_06_22.161-03_00.html
│   │       ├── 2023-11-20T22_06_22.161-03_00.json
│   │       ├── 2023-11-20T22_06_22.661-03_00.html
│   │       ├── 2023-11-20T22_06_22.661-03_00.json
│   │       ├── 2023-11-20T22_06_23.151-03_00.html
│   │       ├── 2023-11-20T22_06_23.151-03_00.json
│   │       ├── 2023-11-20T22_06_23.516-03_00.html
│   │       ├── 2023-11-20T22_06_23.516-03_00.json
│   │       ├── 2023-11-20T22_06_24.046-03_00.html
│   │       ├── 2023-11-20T22_06_24.046-03_00.json
│   │       ├── 2023-11-20T22_06_25.292-03_00.html
│   │       ├── 2023-11-20T22_06_25.292-03_00.json
│   │       ├── 2023-11-20T22_06_26.034-03_00.html
│   │       ├── 2023-11-20T22_06_26.034-03_00.json
│   │       ├── 2023-11-20T22_06_26.321-03_00.html
│   │       ├── 2023-11-20T22_06_26.321-03_00.json
│   │       ├── 2023-11-20T22_06_26.583-03_00.html
│   │       ├── 2023-11-20T22_06_26.583-03_00.json
│   │       ├── 2023-11-20T22_06_26.821-03_00.html
│   │       ├── 2023-11-20T22_06_26.821-03_00.json
│   │       ├── 2023-11-20T22_06_27.235-03_00.html
│   │       ├── 2023-11-20T22_06_27.235-03_00.json
│   │       ├── 2023-11-20T22_06_27.865-03_00.html
│   │       ├── 2023-11-20T22_06_27.865-03_00.json
│   │       ├── 2023-11-20T22_06_28.095-03_00.html
│   │       ├── 2023-11-20T22_06_28.095-03_00.json
│   │       ├── 2023-11-20T22_06_28.664-03_00.html
│   │       ├── 2023-11-20T22_06_28.664-03_00.json
│   │       ├── 2023-11-20T22_06_28.887-03_00.html
│   │       ├── 2023-11-20T22_06_28.887-03_00.json
│   │       ├── 2023-11-20T22_06_29.132-03_00.html
│   │       ├── 2023-11-20T22_06_29.132-03_00.json
│   │       ├── 2023-11-20T22_06_29.756-03_00.html
│   │       ├── 2023-11-20T22_06_29.756-03_00.json
│   │       ├── 2023-11-20T22_06_29.968-03_00.html
│   │       ├── 2023-11-20T22_06_29.968-03_00.json
│   │       ├── 2023-11-20T22_06_30.341-03_00.html
│   │       ├── 2023-11-20T22_06_30.341-03_00.json
│   │       ├── 2023-11-20T22_06_31.083-03_00.html
│   │       ├── 2023-11-20T22_06_31.083-03_00.json
│   │       ├── 2023-11-20T22_06_32.116-03_00.html
│   │       ├── 2023-11-20T22_06_32.116-03_00.json
│   │       ├── 2023-11-20T22_06_32.856-03_00.html
│   │       ├── 2023-11-20T22_06_32.856-03_00.json
│   │       ├── 2023-11-20T22_06_33.357-03_00.html
│   │       ├── 2023-11-20T22_06_33.357-03_00.json
│   │       ├── 2023-11-20T22_06_33.639-03_00.html
│   │       ├── 2023-11-20T22_06_33.639-03_00.json
│   │       ├── 2023-11-20T22_06_34.389-03_00.html
│   │       ├── 2023-11-20T22_06_34.389-03_00.json
│   │       ├── 2023-11-20T22_06_34.900-03_00.html
│   │       ├── 2023-11-20T22_06_34.900-03_00.json
│   │       ├── 2023-11-20T22_06_35.418-03_00.html
│   │       ├── 2023-11-20T22_06_35.418-03_00.json
│   │       ├── 2023-11-20T22_06_35.913-03_00.html
│   │       ├── 2023-11-20T22_06_35.913-03_00.json
│   │       ├── 2023-11-20T22_06_36.174-03_00.html
│   │       ├── 2023-11-20T22_06_36.174-03_00.json
│   │       ├── 2023-11-20T22_06_36.527-03_00.html
│   │       ├── 2023-11-20T22_06_36.527-03_00.json
│   │       ├── 2023-11-20T22_06_37.337-03_00.html
│   │       ├── 2023-11-20T22_06_37.337-03_00.json
│   │       ├── 2023-11-20T22_06_39.372-03_00.html
│   │       ├── 2023-11-20T22_06_39.372-03_00.json
│   │       ├── 2023-11-20T22_06_39.647-03_00.html
│   │       ├── 2023-11-20T22_06_39.647-03_00.json
│   │       ├── 2023-11-20T22_06_40.124-03_00.html
│   │       ├── 2023-11-20T22_06_40.124-03_00.json
│   │       ├── 2023-11-20T22_06_40.510-03_00.html
│   │       ├── 2023-11-20T22_06_40.510-03_00.json
│   │       ├── 2023-11-20T22_06_40.994-03_00.html
│   │       ├── 2023-11-20T22_06_40.994-03_00.json
│   │       ├── 2023-11-20T22_06_41.795-03_00.html
│   │       ├── 2023-11-20T22_06_41.795-03_00.json
│   │       ├── 2023-11-20T22_06_42.024-03_00.html
│   │       ├── 2023-11-20T22_06_42.024-03_00.json
│   │       ├── 2023-11-20T22_06_43.369-03_00.html
│   │       ├── 2023-11-20T22_06_43.369-03_00.json
│   │       ├── 2023-11-20T22_06_43.629-03_00.html
│   │       ├── 2023-11-20T22_06_43.629-03_00.json
│   │       ├── 2023-11-20T22_06_43.920-03_00.html
│   │       ├── 2023-11-20T22_06_43.920-03_00.json
│   │       ├── 2023-11-20T22_06_44.707-03_00.html
│   │       ├── 2023-11-20T22_06_44.707-03_00.json
│   │       ├── 2023-11-20T22_06_45.809-03_00.html
│   │       ├── 2023-11-20T22_06_45.809-03_00.json
│   │       ├── 2023-11-20T22_06_47.074-03_00.html
│   │       ├── 2023-11-20T22_06_47.074-03_00.json
│   │       ├── 2023-11-20T22_06_47.298-03_00.html
│   │       ├── 2023-11-20T22_06_47.298-03_00.json
│   │       ├── 2023-11-20T22_06_48.103-03_00.html
│   │       ├── 2023-11-20T22_06_48.103-03_00.json
│   │       ├── 2023-11-20T22_06_48.244-03_00.html
│   │       ├── 2023-11-20T22_06_48.244-03_00.json
│   │       ├── 2023-11-20T22_06_49.117-03_00.html
│   │       ├── 2023-11-20T22_06_49.117-03_00.json
│   │       ├── 2023-11-20T22_06_49.655-03_00.html
│   │       ├── 2023-11-20T22_06_49.655-03_00.json
│   │       ├── 2023-11-20T22_06_49.898-03_00.html
│   │       ├── 2023-11-20T22_06_49.898-03_00.json
│   │       ├── 2023-11-20T22_06_50.882-03_00.html
│   │       ├── 2023-11-20T22_06_50.882-03_00.json
│   │       ├── 2023-11-20T22_06_52.062-03_00.html
│   │       ├── 2023-11-20T22_06_52.062-03_00.json
│   │       ├── 2023-11-20T22_06_53.056-03_00.html
│   │       ├── 2023-11-20T22_06_53.056-03_00.json
│   │       ├── 2023-11-20T22_06_53.306-03_00.html
│   │       ├── 2023-11-20T22_06_53.306-03_00.json
│   │       ├── 2023-11-20T22_06_53.577-03_00.html
│   │       ├── 2023-11-20T22_06_53.577-03_00.json
│   │       ├── 2023-11-20T22_06_53.835-03_00.html
│   │       ├── 2023-11-20T22_06_53.835-03_00.json
│   │       ├── 2023-11-20T22_06_54.324-03_00.html
│   │       ├── 2023-11-20T22_06_54.324-03_00.json
│   │       ├── 2023-11-20T22_06_56.270-03_00.html
│   │       ├── 2023-11-20T22_06_56.270-03_00.json
│   │       ├── 2023-11-20T22_06_56.590-03_00.html
│   │       ├── 2023-11-20T22_06_56.590-03_00.json
│   │       ├── 2023-11-20T22_06_56.831-03_00.html
│   │       ├── 2023-11-20T22_06_56.831-03_00.json
│   │       ├── 2023-11-20T22_06_58.268-03_00.html
│   │       ├── 2023-11-20T22_06_58.268-03_00.json
│   │       ├── 2023-11-20T22_06_58.516-03_00.html
│   │       ├── 2023-11-20T22_06_58.516-03_00.json
│   │       ├── 2023-11-20T22_06_59.025-03_00.html
│   │       ├── 2023-11-20T22_06_59.025-03_00.json
│   │       ├── 2023-11-20T22_06_59.552-03_00.html
│   │       ├── 2023-11-20T22_06_59.552-03_00.json
│   │       ├── 2023-11-20T22_07_00.574-03_00.html
│   │       ├── 2023-11-20T22_07_00.574-03_00.json
│   │       ├── 2023-11-20T22_07_00.831-03_00.html
│   │       ├── 2023-11-20T22_07_00.831-03_00.json
│   │       ├── 2023-11-20T22_07_01.338-03_00.html
│   │       ├── 2023-11-20T22_07_01.338-03_00.json
│   │       ├── 2023-11-20T22_07_02.065-03_00.html
│   │       ├── 2023-11-20T22_07_02.065-03_00.json
│   │       ├── 2023-11-20T22_07_02.367-03_00.html
│   │       ├── 2023-11-20T22_07_02.367-03_00.json
│   │       ├── 2023-11-20T22_07_02.532-03_00.html
│   │       ├── 2023-11-20T22_07_02.532-03_00.json
│   │       ├── 2023-11-20T22_07_02.857-03_00.html
│   │       ├── 2023-11-20T22_07_02.857-03_00.json
│   │       ├── 2023-11-20T22_07_03.877-03_00.html
│   │       ├── 2023-11-20T22_07_03.877-03_00.json
│   │       ├── 2023-11-20T22_07_07.556-03_00.html
│   │       ├── 2023-11-20T22_07_07.556-03_00.json
│   │       ├── 2023-11-20T22_07_07.842-03_00.html
│   │       ├── 2023-11-20T22_07_07.842-03_00.json
│   │       ├── 2023-11-20T22_07_08.581-03_00.html
│   │       ├── 2023-11-20T22_07_08.581-03_00.json
│   │       ├── 2023-11-20T22_07_08.993-03_00.html
│   │       ├── 2023-11-20T22_07_08.993-03_00.json
│   │       ├── 2023-11-20T22_07_09.739-03_00.html
│   │       ├── 2023-11-20T22_07_09.739-03_00.json
│   │       ├── 2023-11-20T22_07_10.018-03_00.html
│   │       ├── 2023-11-20T22_07_10.018-03_00.json
│   │       ├── 2023-11-20T22_07_10.802-03_00.html
│   │       ├── 2023-11-20T22_07_10.802-03_00.json
│   │       ├── 2023-11-20T22_07_11.296-03_00.html
│   │       ├── 2023-11-20T22_07_11.296-03_00.json
│   │       ├── 2023-11-20T22_07_11.967-03_00.html
│   │       ├── 2023-11-20T22_07_11.967-03_00.json
│   │       ├── 2023-11-20T22_07_12.326-03_00.html
│   │       ├── 2023-11-20T22_07_12.326-03_00.json
│   │       ├── 2023-11-20T22_07_13.081-03_00.html
│   │       ├── 2023-11-20T22_07_13.081-03_00.json
│   │       ├── 2023-11-20T22_07_13.335-03_00.html
│   │       ├── 2023-11-20T22_07_13.335-03_00.json
│   │       ├── 2023-11-20T22_07_14.144-03_00.html
│   │       ├── 2023-11-20T22_07_14.144-03_00.json
│   │       ├── 2023-11-20T22_07_15.131-03_00.html
│   │       ├── 2023-11-20T22_07_15.131-03_00.json
│   │       ├── 2023-11-20T22_07_15.630-03_00.html
│   │       ├── 2023-11-20T22_07_15.630-03_00.json
│   │       ├── 2023-11-20T22_07_16.735-03_00.html
│   │       ├── 2023-11-20T22_07_16.735-03_00.json
│   │       ├── 2023-11-20T22_07_18.557-03_00.html
│   │       ├── 2023-11-20T22_07_18.557-03_00.json
│   │       ├── 2023-11-20T22_07_18.838-03_00.html
│   │       ├── 2023-11-20T22_07_18.838-03_00.json
│   │       ├── 2023-11-20T22_07_19.883-03_00.html
│   │       ├── 2023-11-20T22_07_19.883-03_00.json
│   │       ├── 2023-11-20T22_07_20.629-03_00.html
│   │       ├── 2023-11-20T22_07_20.629-03_00.json
│   │       ├── 2023-11-20T22_07_20.902-03_00.html
│   │       ├── 2023-11-20T22_07_20.902-03_00.json
│   │       ├── 2023-11-20T22_07_21.386-03_00.html
│   │       ├── 2023-11-20T22_07_21.386-03_00.json
│   │       ├── 2023-11-20T22_07_21.915-03_00.html
│   │       ├── 2023-11-20T22_07_21.915-03_00.json
│   │       ├── 2023-11-20T22_07_22.150-03_00.html
│   │       ├── 2023-11-20T22_07_22.150-03_00.json
│   │       ├── 2023-11-20T22_07_22.416-03_00.html
│   │       ├── 2023-11-20T22_07_22.416-03_00.json
│   │       ├── 2023-11-20T22_07_22.558-03_00.html
│   │       ├── 2023-11-20T22_07_22.558-03_00.json
│   │       ├── 2023-11-20T22_07_23.423-03_00.html
│   │       ├── 2023-11-20T22_07_23.423-03_00.json
│   │       ├── 2023-11-20T22_07_24.205-03_00.html
│   │       ├── 2023-11-20T22_07_24.205-03_00.json
│   │       ├── 2023-11-20T22_07_24.476-03_00.html
│   │       ├── 2023-11-20T22_07_24.476-03_00.json
│   │       ├── 2023-11-20T22_07_25.856-03_00.html
│   │       ├── 2023-11-20T22_07_25.856-03_00.json
│   │       ├── 2023-11-20T22_07_26.104-03_00.html
│   │       ├── 2023-11-20T22_07_26.104-03_00.json
│   │       ├── 2023-11-20T22_07_26.368-03_00.html
│   │       ├── 2023-11-20T22_07_26.368-03_00.json
│   │       ├── 2023-11-20T22_07_26.623-03_00.html
│   │       ├── 2023-11-20T22_07_26.623-03_00.json
│   │       ├── 2023-11-20T22_07_27.136-03_00.html
│   │       ├── 2023-11-20T22_07_27.136-03_00.json
│   │       ├── 2023-11-20T22_07_27.901-03_00.html
│   │       ├── 2023-11-20T22_07_27.901-03_00.json
│   │       ├── 2023-11-20T22_07_28.149-03_00.html
│   │       ├── 2023-11-20T22_07_28.149-03_00.json
│   │       ├── 2023-11-20T22_07_29.176-03_00.html
│   │       ├── 2023-11-20T22_07_29.176-03_00.json
│   │       ├── 2023-11-20T22_07_29.714-03_00.html
│   │       ├── 2023-11-20T22_07_29.714-03_00.json
│   │       ├── 2023-11-20T22_07_30.206-03_00.html
│   │       ├── 2023-11-20T22_07_30.206-03_00.json
│   │       ├── 2023-11-20T22_07_30.467-03_00.html
│   │       ├── 2023-11-20T22_07_30.467-03_00.json
│   │       ├── 2023-11-20T22_07_30.804-03_00.html
│   │       ├── 2023-11-20T22_07_30.804-03_00.json
│   │       ├── 2023-11-20T22_07_31.161-03_00.html
│   │       ├── 2023-11-20T22_07_31.161-03_00.json
│   │       ├── 2023-11-20T22_07_31.602-03_00.html
│   │       ├── 2023-11-20T22_07_31.602-03_00.json
│   │       ├── 2023-11-20T22_07_32.340-03_00.html
│   │       ├── 2023-11-20T22_07_32.340-03_00.json
│   │       ├── 2023-11-20T22_07_32.593-03_00.html
│   │       ├── 2023-11-20T22_07_32.593-03_00.json
│   │       ├── 2023-11-20T22_07_34.659-03_00.html
│   │       ├── 2023-11-20T22_07_34.659-03_00.json
│   │       ├── 2023-11-20T22_07_34.878-03_00.html
│   │       ├── 2023-11-20T22_07_34.878-03_00.json
│   │       ├── 2023-11-20T22_07_35.633-03_00.html
│   │       ├── 2023-11-20T22_07_35.633-03_00.json
│   │       ├── 2023-11-20T22_07_36.586-03_00.html
│   │       ├── 2023-11-20T22_07_36.586-03_00.json
│   │       ├── 2023-11-20T22_07_37.984-03_00.html
│   │       ├── 2023-11-20T22_07_37.984-03_00.json
│   │       ├── 2023-11-20T22_07_38.454-03_00.html
│   │       ├── 2023-11-20T22_07_38.454-03_00.json
│   │       ├── 2023-11-20T22_07_38.750-03_00.html
│   │       ├── 2023-11-20T22_07_38.750-03_00.json
│   │       ├── 2023-11-20T22_07_39.221-03_00.html
│   │       ├── 2023-11-20T22_07_39.221-03_00.json
│   │       ├── 2023-11-20T22_07_39.472-03_00.html
│   │       ├── 2023-11-20T22_07_39.472-03_00.json
│   │       ├── 2023-11-20T22_07_39.777-03_00.html
│   │       ├── 2023-11-20T22_07_39.777-03_00.json
│   │       ├── 2023-11-20T22_07_40.289-03_00.html
│   │       ├── 2023-11-20T22_07_40.289-03_00.json
│   │       ├── 2023-11-20T22_07_40.537-03_00.html
│   │       ├── 2023-11-20T22_07_40.537-03_00.json
│   │       ├── 2023-11-20T22_07_41.038-03_00.html
│   │       ├── 2023-11-20T22_07_41.038-03_00.json
│   │       ├── 2023-11-20T22_07_41.533-03_00.html
│   │       ├── 2023-11-20T22_07_41.533-03_00.json
│   │       ├── 2023-11-20T22_07_41.832-03_00.html
│   │       ├── 2023-11-20T22_07_41.832-03_00.json
│   │       ├── 2023-11-20T22_07_42.099-03_00.html
│   │       ├── 2023-11-20T22_07_42.099-03_00.json
│   │       ├── 2023-11-20T22_07_42.367-03_00.html
│   │       ├── 2023-11-20T22_07_42.367-03_00.json
│   │       ├── 2023-11-20T22_07_42.877-03_00.html
│   │       ├── 2023-11-20T22_07_42.877-03_00.json
│   │       ├── 2023-11-20T22_07_44.205-03_00.html
│   │       ├── 2023-11-20T22_07_44.205-03_00.json
│   │       ├── 2023-11-20T22_07_44.938-03_00.html
│   │       ├── 2023-11-20T22_07_44.938-03_00.json
│   │       ├── 2023-11-20T22_07_45.480-03_00.html
│   │       ├── 2023-11-20T22_07_45.480-03_00.json
│   │       ├── 2023-11-20T22_07_45.727-03_00.html
│   │       ├── 2023-11-20T22_07_45.727-03_00.json
│   │       ├── 2023-11-20T22_07_46.225-03_00.html
│   │       ├── 2023-11-20T22_07_46.225-03_00.json
│   │       ├── 2023-11-20T22_07_46.466-03_00.html
│   │       ├── 2023-11-20T22_07_46.466-03_00.json
│   │       ├── 2023-11-20T22_07_46.774-03_00.html
│   │       ├── 2023-11-20T22_07_46.774-03_00.json
│   │       ├── 2023-11-20T22_07_46.930-03_00.html
│   │       ├── 2023-11-20T22_07_46.930-03_00.json
│   │       ├── 2023-11-20T22_07_47.528-03_00.html
│   │       ├── 2023-11-20T22_07_47.528-03_00.json
│   │       ├── 2023-11-20T22_07_47.747-03_00.html
│   │       ├── 2023-11-20T22_07_47.747-03_00.json
│   │       ├── 2023-11-20T22_07_48.524-03_00.html
│   │       ├── 2023-11-20T22_07_48.524-03_00.json
│   │       ├── 2023-11-20T22_07_49.288-03_00.html
│   │       ├── 2023-11-20T22_07_49.288-03_00.json
│   │       ├── 2023-11-20T22_07_49.540-03_00.html
│   │       ├── 2023-11-20T22_07_49.540-03_00.json
│   │       ├── 2023-11-20T22_07_50.589-03_00.html
│   │       ├── 2023-11-20T22_07_50.589-03_00.json
│   │       ├── 2023-11-20T22_07_51.089-03_00.html
│   │       ├── 2023-11-20T22_07_51.089-03_00.json
│   │       ├── 2023-11-20T22_07_51.598-03_00.html
│   │       ├── 2023-11-20T22_07_51.598-03_00.json
│   │       ├── 2023-11-20T22_07_52.126-03_00.html
│   │       ├── 2023-11-20T22_07_52.126-03_00.json
│   │       ├── 2023-11-20T22_07_52.371-03_00.html
│   │       ├── 2023-11-20T22_07_52.371-03_00.json
│   │       ├── 2023-11-20T22_07_52.649-03_00.html
│   │       ├── 2023-11-20T22_07_52.649-03_00.json
│   │       ├── 2023-11-20T22_07_53.386-03_00.html
│   │       ├── 2023-11-20T22_07_53.386-03_00.json
│   │       ├── 2023-11-20T22_07_53.651-03_00.html
│   │       ├── 2023-11-20T22_07_53.651-03_00.json
│   │       ├── 2023-11-20T22_07_53.885-03_00.html
│   │       ├── 2023-11-20T22_07_53.885-03_00.json
│   │       ├── 2023-11-20T22_07_54.148-03_00.html
│   │       ├── 2023-11-20T22_07_54.148-03_00.json
│   │       ├── 2023-11-20T22_07_55.430-03_00.html
│   │       ├── 2023-11-20T22_07_55.430-03_00.json
│   │       ├── 2023-11-20T22_07_55.711-03_00.html
│   │       ├── 2023-11-20T22_07_55.711-03_00.json
│   │       ├── 2023-11-20T22_07_56.216-03_00.html
│   │       ├── 2023-11-20T22_07_56.216-03_00.json
│   │       ├── 2023-11-20T22_07_56.631-03_00.html
│   │       ├── 2023-11-20T22_07_56.631-03_00.json
│   │       ├── 2023-11-20T22_07_57.502-03_00.html
│   │       ├── 2023-11-20T22_07_57.502-03_00.json
│   │       ├── 2023-11-20T22_07_57.765-03_00.html
│   │       ├── 2023-11-20T22_07_57.765-03_00.json
│   │       ├── 2023-11-20T22_07_58.000-03_00.html
│   │       ├── 2023-11-20T22_07_58.000-03_00.json
│   │       ├── 2023-11-20T22_07_58.252-03_00.html
│   │       ├── 2023-11-20T22_07_58.252-03_00.json
│   │       ├── 2023-11-20T22_07_59.847-03_00.html
│   │       ├── 2023-11-20T22_07_59.847-03_00.json
│   │       ├── 2023-11-20T22_07_59.993-03_00.html
│   │       ├── 2023-11-20T22_07_59.993-03_00.json
│   │       ├── 2023-11-20T22_08_00.347-03_00.html
│   │       ├── 2023-11-20T22_08_00.347-03_00.json
│   │       ├── 2023-11-20T22_08_02.451-03_00.html
│   │       ├── 2023-11-20T22_08_02.451-03_00.json
│   │       ├── 2023-11-20T22_08_02.981-03_00.html
│   │       ├── 2023-11-20T22_08_02.981-03_00.json
│   │       ├── 2023-11-20T22_08_03.146-03_00.html
│   │       ├── 2023-11-20T22_08_03.146-03_00.json
│   │       ├── 2023-11-20T22_08_03.993-03_00.html
│   │       ├── 2023-11-20T22_08_03.993-03_00.json
│   │       ├── 2023-11-20T22_08_04.263-03_00.html
│   │       ├── 2023-11-20T22_08_04.263-03_00.json
│   │       ├── 2023-11-20T22_08_05.438-03_00.html
│   │       ├── 2023-11-20T22_08_05.438-03_00.json
│   │       ├── 2023-11-20T22_08_06.483-03_00.html
│   │       ├── 2023-11-20T22_08_06.483-03_00.json
│   │       ├── 2023-11-20T22_08_06.996-03_00.html
│   │       ├── 2023-11-20T22_08_06.996-03_00.json
│   │       ├── 2023-11-20T22_08_07.673-03_00.html
│   │       ├── 2023-11-20T22_08_07.673-03_00.json
│   │       ├── 2023-11-20T22_08_07.826-03_00.html
│   │       ├── 2023-11-20T22_08_07.826-03_00.json
│   │       ├── 2023-11-20T22_08_09.610-03_00.html
│   │       ├── 2023-11-20T22_08_09.610-03_00.json
│   │       ├── 2023-11-20T22_08_09.866-03_00.html
│   │       ├── 2023-11-20T22_08_09.866-03_00.json
│   │       ├── 2023-11-20T22_08_10.110-03_00.html
│   │       ├── 2023-11-20T22_08_10.110-03_00.json
│   │       ├── 2023-11-20T22_08_10.377-03_00.html
│   │       ├── 2023-11-20T22_08_10.377-03_00.json
│   │       ├── 2023-11-20T22_08_11.189-03_00.html
│   │       ├── 2023-11-20T22_08_11.189-03_00.json
│   │       ├── 2023-11-20T22_08_12.180-03_00.html
│   │       ├── 2023-11-20T22_08_12.180-03_00.json
│   │       ├── 2023-11-20T22_08_12.734-03_00.html
│   │       ├── 2023-11-20T22_08_12.734-03_00.json
│   │       ├── 2023-11-20T22_08_13.753-03_00.html
│   │       ├── 2023-11-20T22_08_13.753-03_00.json
│   │       ├── 2023-11-20T22_08_15.060-03_00.html
│   │       ├── 2023-11-20T22_08_15.060-03_00.json
│   │       ├── 2023-11-20T22_08_16.603-03_00.html
│   │       ├── 2023-11-20T22_08_16.603-03_00.json
│   │       ├── 2023-11-20T22_08_16.831-03_00.html
│   │       ├── 2023-11-20T22_08_16.831-03_00.json
│   │       ├── 2023-11-20T22_08_17.092-03_00.html
│   │       ├── 2023-11-20T22_08_17.092-03_00.json
│   │       ├── 2023-11-20T22_08_17.532-03_00.html
│   │       ├── 2023-11-20T22_08_17.532-03_00.json
│   │       ├── 2023-11-20T22_08_18.369-03_00.html
│   │       ├── 2023-11-20T22_08_18.369-03_00.json
│   │       ├── 2023-11-20T22_08_19.660-03_00.html
│   │       ├── 2023-11-20T22_08_19.660-03_00.json
│   │       ├── 2023-11-20T22_08_20.183-03_00.html
│   │       ├── 2023-11-20T22_08_20.183-03_00.json
│   │       ├── 2023-11-20T22_08_21.948-03_00.html
│   │       ├── 2023-11-20T22_08_21.948-03_00.json
│   │       ├── 2023-11-20T22_08_22.196-03_00.html
│   │       ├── 2023-11-20T22_08_22.196-03_00.json
│   │       ├── 2023-11-20T22_08_22.894-03_00.html
│   │       ├── 2023-11-20T22_08_22.894-03_00.json
│   │       ├── 2023-11-20T22_08_23.647-03_00.html
│   │       ├── 2023-11-20T22_08_23.647-03_00.json
│   │       ├── 2023-11-20T22_08_24.257-03_00.html
│   │       ├── 2023-11-20T22_08_24.257-03_00.json
│   │       ├── 2023-11-20T22_08_26.563-03_00.html
│   │       ├── 2023-11-20T22_08_26.563-03_00.json
│   │       ├── 2023-11-20T22_08_27.063-03_00.html
│   │       ├── 2023-11-20T22_08_27.063-03_00.json
│   │       ├── 2023-11-20T22_08_27.333-03_00.html
│   │       ├── 2023-11-20T22_08_27.333-03_00.json
│   │       ├── 2023-11-20T22_08_28.622-03_00.html
│   │       ├── 2023-11-20T22_08_28.622-03_00.json
│   │       ├── 2023-11-20T22_08_29.473-03_00.html
│   │       ├── 2023-11-20T22_08_29.473-03_00.json
│   │       ├── 2023-11-20T22_08_30.196-03_00.html
│   │       ├── 2023-11-20T22_08_30.196-03_00.json
│   │       ├── 2023-11-20T22_08_30.795-03_00.html
│   │       ├── 2023-11-20T22_08_30.795-03_00.json
│   │       ├── 2023-11-20T22_08_31.871-03_00.html
│   │       ├── 2023-11-20T22_08_31.871-03_00.json
│   │       ├── 2023-11-20T22_08_32.893-03_00.html
│   │       ├── 2023-11-20T22_08_32.893-03_00.json
│   │       ├── 2023-11-20T22_08_33.690-03_00.html
│   │       ├── 2023-11-20T22_08_33.690-03_00.json
│   │       ├── 2023-11-20T22_08_34.262-03_00.html
│   │       ├── 2023-11-20T22_08_34.262-03_00.json
│   │       ├── 2023-11-20T22_08_34.753-03_00.html
│   │       ├── 2023-11-20T22_08_34.753-03_00.json
│   │       ├── 2023-11-20T22_08_34.999-03_00.html
│   │       ├── 2023-11-20T22_08_34.999-03_00.json
│   │       ├── 2023-11-20T22_08_35.534-03_00.html
│   │       ├── 2023-11-20T22_08_35.534-03_00.json
│   │       ├── 2023-11-20T22_08_35.755-03_00.html
│   │       ├── 2023-11-20T22_08_35.755-03_00.json
│   │       ├── 2023-11-20T22_08_37.297-03_00.html
│   │       ├── 2023-11-20T22_08_37.297-03_00.json
│   │       ├── 2023-11-20T22_08_38.360-03_00.html
│   │       ├── 2023-11-20T22_08_38.360-03_00.json
│   │       ├── 2023-11-20T22_08_38.595-03_00.html
│   │       ├── 2023-11-20T22_08_38.595-03_00.json
│   │       ├── 2023-11-20T22_08_41.403-03_00.html
│   │       ├── 2023-11-20T22_08_41.403-03_00.json
│   │       ├── 2023-11-20T22_08_41.638-03_00.html
│   │       ├── 2023-11-20T22_08_41.638-03_00.json
│   │       ├── 2023-11-20T22_08_42.161-03_00.html
│   │       ├── 2023-11-20T22_08_42.161-03_00.json
│   │       ├── 2023-11-20T22_08_42.403-03_00.html
│   │       ├── 2023-11-20T22_08_42.403-03_00.json
│   │       ├── 2023-11-20T22_08_42.673-03_00.html
│   │       ├── 2023-11-20T22_08_42.673-03_00.json
│   │       ├── 2023-11-20T22_08_43.156-03_00.html
│   │       ├── 2023-11-20T22_08_43.156-03_00.json
│   │       ├── 2023-11-20T22_08_43.932-03_00.html
│   │       ├── 2023-11-20T22_08_43.932-03_00.json
│   │       ├── 2023-11-20T22_08_44.194-03_00.html
│   │       ├── 2023-11-20T22_08_44.194-03_00.json
│   │       ├── 2023-11-20T22_08_44.950-03_00.html
│   │       ├── 2023-11-20T22_08_44.950-03_00.json
│   │       ├── 2023-11-20T22_08_45.863-03_00.html
│   │       ├── 2023-11-20T22_08_45.863-03_00.json
│   │       ├── 2023-11-20T22_08_46.237-03_00.html
│   │       ├── 2023-11-20T22_08_46.237-03_00.json
│   │       ├── 2023-11-20T22_08_46.494-03_00.html
│   │       ├── 2023-11-20T22_08_46.494-03_00.json
│   │       ├── 2023-11-20T22_08_46.993-03_00.html
│   │       ├── 2023-11-20T22_08_46.993-03_00.json
│   │       ├── 2023-11-20T22_08_49.285-03_00.html
│   │       ├── 2023-11-20T22_08_49.285-03_00.json
│   │       ├── 2023-11-20T22_08_49.530-03_00.html
│   │       ├── 2023-11-20T22_08_49.530-03_00.json
│   │       ├── 2023-11-20T22_08_50.317-03_00.html
│   │       ├── 2023-11-20T22_08_50.317-03_00.json
│   │       ├── 2023-11-20T22_08_50.469-03_00.html
│   │       ├── 2023-11-20T22_08_50.469-03_00.json
│   │       ├── 2023-11-20T22_08_51.367-03_00.html
│   │       ├── 2023-11-20T22_08_51.367-03_00.json
│   │       ├── 2023-11-20T22_08_51.868-03_00.html
│   │       ├── 2023-11-20T22_08_51.868-03_00.json
│   │       ├── 2023-11-20T22_08_52.365-03_00.html
│   │       ├── 2023-11-20T22_08_52.365-03_00.json
│   │       ├── 2023-11-20T22_08_52.622-03_00.html
│   │       ├── 2023-11-20T22_08_52.622-03_00.json
│   │       ├── 2023-11-20T22_08_52.856-03_00.html
│   │       ├── 2023-11-20T22_08_52.856-03_00.json
│   │       ├── 2023-11-20T22_08_53.196-03_00.html
│   │       ├── 2023-11-20T22_08_53.196-03_00.json
│   │       ├── 2023-11-20T22_08_53.448-03_00.html
│   │       ├── 2023-11-20T22_08_53.448-03_00.json
│   │       ├── 2023-11-20T22_08_55.049-03_00.html
│   │       ├── 2023-11-20T22_08_55.049-03_00.json
│   │       ├── 2023-11-20T22_08_55.310-03_00.html
│   │       ├── 2023-11-20T22_08_55.310-03_00.json
│   │       ├── 2023-11-20T22_08_55.570-03_00.html
│   │       ├── 2023-11-20T22_08_55.570-03_00.json
│   │       ├── 2023-11-20T22_08_56.608-03_00.html
│   │       ├── 2023-11-20T22_08_56.608-03_00.json
│   │       ├── 2023-11-20T22_08_56.871-03_00.html
│   │       ├── 2023-11-20T22_08_56.871-03_00.json
│   │       ├── 2023-11-20T22_08_57.696-03_00.html
│   │       ├── 2023-11-20T22_08_57.696-03_00.json
│   │       ├── 2023-11-20T22_08_58.404-03_00.html
│   │       ├── 2023-11-20T22_08_58.404-03_00.json
│   │       ├── 2023-11-20T22_08_58.978-03_00.html
│   │       ├── 2023-11-20T22_08_58.978-03_00.json
│   │       ├── 2023-11-20T22_08_59.717-03_00.html
│   │       ├── 2023-11-20T22_08_59.717-03_00.json
│   │       ├── 2023-11-20T22_09_00.312-03_00.html
│   │       ├── 2023-11-20T22_09_00.312-03_00.json
│   │       ├── 2023-11-20T22_09_00.845-03_00.html
│   │       ├── 2023-11-20T22_09_00.845-03_00.json
│   │       ├── 2023-11-20T22_09_01.336-03_00.html
│   │       ├── 2023-11-20T22_09_01.336-03_00.json
│   │       ├── 2023-11-20T22_09_01.605-03_00.html
│   │       ├── 2023-11-20T22_09_01.605-03_00.json
│   │       ├── 2023-11-20T22_09_01.832-03_00.html
│   │       ├── 2023-11-20T22_09_01.832-03_00.json
│   │       ├── 2023-11-20T22_09_02.094-03_00.html
│   │       ├── 2023-11-20T22_09_02.094-03_00.json
│   │       ├── 2023-11-20T22_09_02.360-03_00.html
│   │       ├── 2023-11-20T22_09_02.360-03_00.json
│   │       ├── 2023-11-20T22_09_03.366-03_00.html
│   │       ├── 2023-11-20T22_09_03.366-03_00.json
│   │       ├── 2023-11-20T22_09_05.117-03_00.html
│   │       ├── 2023-11-20T22_09_05.117-03_00.json
│   │       ├── 2023-11-20T22_09_05.344-03_00.html
│   │       ├── 2023-11-20T22_09_05.344-03_00.json
│   │       ├── 2023-11-20T22_09_05.584-03_00.html
│   │       ├── 2023-11-20T22_09_05.584-03_00.json
│   │       ├── 2023-11-20T22_09_05.867-03_00.html
│   │       ├── 2023-11-20T22_09_05.867-03_00.json
│   │       ├── 2023-11-20T22_09_06.694-03_00.html
│   │       ├── 2023-11-20T22_09_06.694-03_00.json
│   │       ├── 2023-11-20T22_09_07.679-03_00.html
│   │       ├── 2023-11-20T22_09_07.679-03_00.json
│   │       ├── 2023-11-20T22_09_08.956-03_00.html
│   │       ├── 2023-11-20T22_09_08.956-03_00.json
│   │       ├── 2023-11-20T22_09_09.203-03_00.html
│   │       ├── 2023-11-20T22_09_09.203-03_00.json
│   │       ├── 2023-11-20T22_09_09.766-03_00.html
│   │       ├── 2023-11-20T22_09_09.766-03_00.json
│   │       ├── 2023-11-20T22_09_10.511-03_00.html
│   │       ├── 2023-11-20T22_09_10.511-03_00.json
│   │       ├── 2023-11-20T22_09_11.691-03_00.html
│   │       ├── 2023-11-20T22_09_11.691-03_00.json
│   │       ├── 2023-11-20T22_09_12.047-03_00.html
│   │       ├── 2023-11-20T22_09_12.047-03_00.json
│   │       ├── 2023-11-20T22_09_12.274-03_00.html
│   │       ├── 2023-11-20T22_09_12.274-03_00.json
│   │       ├── 2023-11-20T22_09_12.527-03_00.html
│   │       ├── 2023-11-20T22_09_12.527-03_00.json
│   │       ├── 2023-11-20T22_09_12.799-03_00.html
│   │       ├── 2023-11-20T22_09_12.799-03_00.json
│   │       ├── 2023-11-20T22_09_13.058-03_00.html
│   │       ├── 2023-11-20T22_09_13.058-03_00.json
│   │       ├── 2023-11-20T22_09_13.557-03_00.html
│   │       ├── 2023-11-20T22_09_13.557-03_00.json
│   │       ├── 2023-11-20T22_09_14.364-03_00.html
│   │       ├── 2023-11-20T22_09_14.364-03_00.json
│   │       ├── 2023-11-20T22_09_14.863-03_00.html
│   │       ├── 2023-11-20T22_09_14.863-03_00.json
│   │       ├── 2023-11-20T22_09_15.128-03_00.html
│   │       ├── 2023-11-20T22_09_15.128-03_00.json
│   │       ├── 2023-11-20T22_09_16.352-03_00.html
│   │       ├── 2023-11-20T22_09_16.352-03_00.json
│   │       ├── 2023-11-20T22_09_16.629-03_00.html
│   │       ├── 2023-11-20T22_09_16.629-03_00.json
│   │       ├── 2023-11-20T22_09_17.893-03_00.html
│   │       ├── 2023-11-20T22_09_17.893-03_00.json
│   │       ├── 2023-11-20T22_09_18.410-03_00.html
│   │       ├── 2023-11-20T22_09_18.410-03_00.json
│   │       ├── 2023-11-20T22_09_18.659-03_00.html
│   │       ├── 2023-11-20T22_09_18.659-03_00.json
│   │       ├── 2023-11-20T22_09_19.164-03_00.html
│   │       ├── 2023-11-20T22_09_19.164-03_00.json
│   │       ├── 2023-11-20T22_09_19.421-03_00.html
│   │       ├── 2023-11-20T22_09_19.421-03_00.json
│   │       ├── 2023-11-20T22_09_19.673-03_00.html
│   │       ├── 2023-11-20T22_09_19.673-03_00.json
│   │       ├── 2023-11-20T22_09_20.548-03_00.html
│   │       ├── 2023-11-20T22_09_20.548-03_00.json
│   │       ├── 2023-11-20T22_09_20.945-03_00.html
│   │       ├── 2023-11-20T22_09_20.945-03_00.json
│   │       ├── 2023-11-20T22_09_21.294-03_00.html
│   │       ├── 2023-11-20T22_09_21.294-03_00.json
│   │       ├── 2023-11-20T22_09_21.706-03_00.html
│   │       ├── 2023-11-20T22_09_21.706-03_00.json
│   │       ├── 2023-11-20T22_09_22.041-03_00.html
│   │       ├── 2023-11-20T22_09_22.041-03_00.json
│   │       ├── 2023-11-20T22_09_24.518-03_00.html
│   │       ├── 2023-11-20T22_09_24.518-03_00.json
│   │       ├── 2023-11-20T22_09_25.357-03_00.html
│   │       ├── 2023-11-20T22_09_25.357-03_00.json
│   │       ├── 2023-11-20T22_09_27.203-03_00.html
│   │       ├── 2023-11-20T22_09_27.203-03_00.json
│   │       ├── 2023-11-20T22_09_28.446-03_00.html
│   │       ├── 2023-11-20T22_09_28.446-03_00.json
│   │       ├── 2023-11-20T22_09_28.702-03_00.html
│   │       ├── 2023-11-20T22_09_28.702-03_00.json
│   │       ├── 2023-11-20T22_09_30.232-03_00.html
│   │       ├── 2023-11-20T22_09_30.232-03_00.json
│   │       ├── 2023-11-20T22_09_30.755-03_00.html
│   │       ├── 2023-11-20T22_09_30.755-03_00.json
│   │       ├── 2023-11-20T22_09_31.519-03_00.html
│   │       ├── 2023-11-20T22_09_31.519-03_00.json
│   │       ├── 2023-11-20T22_09_32.165-03_00.html
│   │       ├── 2023-11-20T22_09_32.165-03_00.json
│   │       ├── 2023-11-20T22_09_33.953-03_00.html
│   │       ├── 2023-11-20T22_09_33.953-03_00.json
│   │       ├── 2023-11-20T22_09_34.736-03_00.html
│   │       ├── 2023-11-20T22_09_34.736-03_00.json
│   │       ├── 2023-11-20T22_09_35.256-03_00.html
│   │       ├── 2023-11-20T22_09_35.256-03_00.json
│   │       ├── 2023-11-20T22_09_36.258-03_00.html
│   │       ├── 2023-11-20T22_09_36.258-03_00.json
│   │       ├── 2023-11-20T22_09_36.522-03_00.html
│   │       ├── 2023-11-20T22_09_36.522-03_00.json
│   │       ├── 2023-11-20T22_09_37.063-03_00.html
│   │       ├── 2023-11-20T22_09_37.063-03_00.json
│   │       ├── 2023-11-20T22_09_38.664-03_00.html
│   │       ├── 2023-11-20T22_09_38.664-03_00.json
│   │       ├── 2023-11-20T22_09_38.969-03_00.html
│   │       ├── 2023-11-20T22_09_38.969-03_00.json
│   │       ├── 2023-11-20T22_09_40.071-03_00.html
│   │       ├── 2023-11-20T22_09_40.071-03_00.json
│   │       ├── 2023-11-20T22_09_40.618-03_00.html
│   │       ├── 2023-11-20T22_09_40.618-03_00.json
│   │       ├── 2023-11-20T22_09_41.907-03_00.html
│   │       ├── 2023-11-20T22_09_41.907-03_00.json
│   │       ├── 2023-11-20T22_09_42.404-03_00.html
│   │       ├── 2023-11-20T22_09_42.404-03_00.json
│   │       ├── 2023-11-20T22_09_43.201-03_00.html
│   │       ├── 2023-11-20T22_09_43.201-03_00.json
│   │       ├── 2023-11-20T22_09_43.964-03_00.html
│   │       ├── 2023-11-20T22_09_43.964-03_00.json
│   │       ├── 2023-11-20T22_09_44.216-03_00.html
│   │       ├── 2023-11-20T22_09_44.216-03_00.json
│   │       ├── 2023-11-20T22_09_44.371-03_00.html
│   │       ├── 2023-11-20T22_09_44.371-03_00.json
│   │       ├── 2023-11-20T22_09_45.810-03_00.html
│   │       ├── 2023-11-20T22_09_45.810-03_00.json
│   │       ├── 2023-11-20T22_09_46.309-03_00.html
│   │       ├── 2023-11-20T22_09_46.309-03_00.json
│   │       ├── 2023-11-20T22_09_46.813-03_00.html
│   │       ├── 2023-11-20T22_09_46.813-03_00.json
│   │       ├── 2023-11-20T22_09_47.573-03_00.html
│   │       ├── 2023-11-20T22_09_47.573-03_00.json
│   │       ├── 2023-11-20T22_09_47.849-03_00.html
│   │       ├── 2023-11-20T22_09_47.849-03_00.json
│   │       ├── 2023-11-20T22_09_50.417-03_00.html
│   │       ├── 2023-11-20T22_09_50.417-03_00.json
│   │       ├── 2023-11-20T22_09_50.663-03_00.html
│   │       ├── 2023-11-20T22_09_50.663-03_00.json
│   │       ├── 2023-11-20T22_09_51.526-03_00.html
│   │       ├── 2023-11-20T22_09_51.526-03_00.json
│   │       ├── 2023-11-20T22_09_51.840-03_00.html
│   │       ├── 2023-11-20T22_09_51.840-03_00.json
│   │       ├── 2023-11-20T22_09_52.063-03_00.html
│   │       ├── 2023-11-20T22_09_52.063-03_00.json
│   │       ├── 2023-11-20T22_09_52.334-03_00.html
│   │       ├── 2023-11-20T22_09_52.334-03_00.json
│   │       ├── 2023-11-20T22_09_53.553-03_00.html
│   │       ├── 2023-11-20T22_09_53.553-03_00.json
│   │       ├── 2023-11-20T22_09_54.869-03_00.html
│   │       ├── 2023-11-20T22_09_54.869-03_00.json
│   │       ├── 2023-11-20T22_09_55.129-03_00.html
│   │       ├── 2023-11-20T22_09_55.129-03_00.json
│   │       ├── 2023-11-20T22_09_56.141-03_00.html
│   │       ├── 2023-11-20T22_09_56.141-03_00.json
│   │       ├── 2023-11-20T22_09_56.420-03_00.html
│   │       ├── 2023-11-20T22_09_56.420-03_00.json
│   │       ├── 2023-11-20T22_09_57.424-03_00.html
│   │       ├── 2023-11-20T22_09_57.424-03_00.json
│   │       ├── 2023-11-20T22_09_57.685-03_00.html
│   │       ├── 2023-11-20T22_09_57.685-03_00.json
│   │       ├── 2023-11-20T22_09_58.025-03_00.html
│   │       ├── 2023-11-20T22_09_58.025-03_00.json
│   │       ├── 2023-11-20T22_09_58.248-03_00.html
│   │       ├── 2023-11-20T22_09_58.248-03_00.json
│   │       ├── 2023-11-20T22_09_59.025-03_00.html
│   │       ├── 2023-11-20T22_09_59.025-03_00.json
│   │       ├── 2023-11-20T22_09_59.540-03_00.html
│   │       ├── 2023-11-20T22_09_59.540-03_00.json
│   │       ├── 2023-11-20T22_10_00.038-03_00.html
│   │       ├── 2023-11-20T22_10_00.038-03_00.json
│   │       ├── 2023-11-20T22_10_00.545-03_00.html
│   │       ├── 2023-11-20T22_10_00.545-03_00.json
│   │       ├── 2023-11-20T22_10_02.445-03_00.html
│   │       ├── 2023-11-20T22_10_02.445-03_00.json
│   │       ├── 2023-11-20T22_10_02.733-03_00.html
│   │       ├── 2023-11-20T22_10_02.733-03_00.json
│   │       ├── 2023-11-20T22_10_02.965-03_00.html
│   │       ├── 2023-11-20T22_10_02.965-03_00.json
│   │       ├── 2023-11-20T22_10_03.473-03_00.html
│   │       ├── 2023-11-20T22_10_03.473-03_00.json
│   │       ├── 2023-11-20T22_10_03.982-03_00.html
│   │       ├── 2023-11-20T22_10_03.982-03_00.json
│   │       ├── 2023-11-20T22_10_05.600-03_00.html
│   │       ├── 2023-11-20T22_10_05.600-03_00.json
│   │       ├── 2023-11-20T22_10_05.741-03_00.html
│   │       ├── 2023-11-20T22_10_05.741-03_00.json
│   │       ├── 2023-11-20T22_10_06.117-03_00.html
│   │       ├── 2023-11-20T22_10_06.117-03_00.json
│   │       ├── 2023-11-20T22_10_07.379-03_00.html
│   │       ├── 2023-11-20T22_10_07.379-03_00.json
│   │       ├── 2023-11-20T22_10_08.664-03_00.html
│   │       ├── 2023-11-20T22_10_08.664-03_00.json
│   │       ├── 2023-11-20T22_10_09.552-03_00.html
│   │       ├── 2023-11-20T22_10_09.552-03_00.json
│   │       ├── 2023-11-20T22_10_09.810-03_00.html
│   │       ├── 2023-11-20T22_10_09.810-03_00.json
│   │       ├── 2023-11-20T22_10_10.095-03_00.html
│   │       ├── 2023-11-20T22_10_10.095-03_00.json
│   │       ├── 2023-11-20T22_10_10.302-03_00.html
│   │       ├── 2023-11-20T22_10_10.302-03_00.json
│   │       ├── 2023-11-20T22_10_11.098-03_00.html
│   │       ├── 2023-11-20T22_10_11.098-03_00.json
│   │       ├── 2023-11-20T22_10_12.211-03_00.html
│   │       ├── 2023-11-20T22_10_12.211-03_00.json
│   │       ├── 2023-11-20T22_10_12.441-03_00.html
│   │       ├── 2023-11-20T22_10_12.441-03_00.json
│   │       ├── 2023-11-20T22_10_12.984-03_00.html
│   │       ├── 2023-11-20T22_10_12.984-03_00.json
│   │       ├── 2023-11-20T22_10_13.202-03_00.html
│   │       ├── 2023-11-20T22_10_13.202-03_00.json
│   │       ├── 2023-11-20T22_10_15.253-03_00.html
│   │       ├── 2023-11-20T22_10_15.253-03_00.json
│   │       ├── 2023-11-20T22_10_16.264-03_00.html
│   │       ├── 2023-11-20T22_10_16.264-03_00.json
│   │       ├── 2023-11-20T22_10_16.505-03_00.html
│   │       ├── 2023-11-20T22_10_16.505-03_00.json
│   │       ├── 2023-11-20T22_10_16.765-03_00.html
│   │       ├── 2023-11-20T22_10_16.765-03_00.json
│   │       ├── 2023-11-20T22_10_17.525-03_00.html
│   │       ├── 2023-11-20T22_10_17.525-03_00.json
│   │       ├── 2023-11-20T22_10_18.310-03_00.html
│   │       ├── 2023-11-20T22_10_18.310-03_00.json
│   │       ├── 2023-11-20T22_10_18.553-03_00.html
│   │       ├── 2023-11-20T22_10_18.553-03_00.json
│   │       ├── 2023-11-20T22_10_18.811-03_00.html
│   │       ├── 2023-11-20T22_10_18.811-03_00.json
│   │       ├── 2023-11-20T22_10_19.068-03_00.html
│   │       ├── 2023-11-20T22_10_19.068-03_00.json
│   │       ├── 2023-11-20T22_10_19.330-03_00.html
│   │       ├── 2023-11-20T22_10_19.330-03_00.json
│   │       ├── 2023-11-20T22_10_19.841-03_00.html
│   │       ├── 2023-11-20T22_10_19.841-03_00.json
│   │       ├── 2023-11-20T22_10_20.852-03_00.html
│   │       ├── 2023-11-20T22_10_20.852-03_00.json
│   │       ├── 2023-11-20T22_10_21.119-03_00.html
│   │       ├── 2023-11-20T22_10_21.119-03_00.json
│   │       ├── 2023-11-20T22_10_21.623-03_00.html
│   │       ├── 2023-11-20T22_10_21.623-03_00.json
│   │       ├── 2023-11-20T22_10_22.399-03_00.html
│   │       ├── 2023-11-20T22_10_22.399-03_00.json
│   │       ├── 2023-11-20T22_10_22.653-03_00.html
│   │       ├── 2023-11-20T22_10_22.653-03_00.json
│   │       ├── 2023-11-20T22_10_22.912-03_00.html
│   │       ├── 2023-11-20T22_10_22.912-03_00.json
│   │       ├── 2023-11-20T22_10_24.452-03_00.html
│   │       ├── 2023-11-20T22_10_24.452-03_00.json
│   │       ├── 2023-11-20T22_10_25.716-03_00.html
│   │       ├── 2023-11-20T22_10_25.716-03_00.json
│   │       ├── 2023-11-20T22_10_25.958-03_00.html
│   │       ├── 2023-11-20T22_10_25.958-03_00.json
│   │       ├── 2023-11-20T22_10_26.717-03_00.html
│   │       ├── 2023-11-20T22_10_26.717-03_00.json
│   │       ├── 2023-11-20T22_10_26.959-03_00.html
│   │       ├── 2023-11-20T22_10_26.959-03_00.json
│   │       ├── 2023-11-20T22_10_28.544-03_00.html
│   │       ├── 2023-11-20T22_10_28.544-03_00.json
│   │       ├── 2023-11-20T22_10_29.320-03_00.html
│   │       ├── 2023-11-20T22_10_29.320-03_00.json
│   │       ├── 2023-11-20T22_10_29.568-03_00.html
│   │       ├── 2023-11-20T22_10_29.568-03_00.json
│   │       ├── 2023-11-20T22_10_30.837-03_00.html
│   │       ├── 2023-11-20T22_10_30.837-03_00.json
│   │       ├── 2023-11-20T22_10_31.112-03_00.html
│   │       ├── 2023-11-20T22_10_31.112-03_00.json
│   │       ├── 2023-11-20T22_10_31.882-03_00.html
│   │       ├── 2023-11-20T22_10_31.882-03_00.json
│   │       ├── 2023-11-20T22_10_33.668-03_00.html
│   │       ├── 2023-11-20T22_10_33.668-03_00.json
│   │       ├── 2023-11-20T22_10_33.894-03_00.html
│   │       ├── 2023-11-20T22_10_33.894-03_00.json
│   │       ├── 2023-11-20T22_10_34.681-03_00.html
│   │       ├── 2023-11-20T22_10_34.681-03_00.json
│   │       ├── 2023-11-20T22_10_36.414-03_00.html
│   │       ├── 2023-11-20T22_10_36.414-03_00.json
│   │       ├── 2023-11-20T22_10_37.037-03_00.html
│   │       ├── 2023-11-20T22_10_37.037-03_00.json
│   │       ├── 2023-11-20T22_10_37.579-03_00.html
│   │       ├── 2023-11-20T22_10_37.579-03_00.json
│   │       ├── 2023-11-20T22_10_37.734-03_00.html
│   │       ├── 2023-11-20T22_10_37.734-03_00.json
│   │       ├── 2023-11-20T22_10_38.847-03_00.html
│   │       ├── 2023-11-20T22_10_38.847-03_00.json
│   │       ├── 2023-11-20T22_10_39.635-03_00.html
│   │       ├── 2023-11-20T22_10_39.635-03_00.json
│   │       ├── 2023-11-20T22_10_39.871-03_00.html
│   │       ├── 2023-11-20T22_10_39.871-03_00.json
│   │       ├── 2023-11-20T22_10_40.389-03_00.html
│   │       ├── 2023-11-20T22_10_40.389-03_00.json
│   │       ├── 2023-11-20T22_10_41.158-03_00.html
│   │       ├── 2023-11-20T22_10_41.158-03_00.json
│   │       ├── 2023-11-20T22_10_41.664-03_00.html
│   │       ├── 2023-11-20T22_10_41.664-03_00.json
│   │       ├── 2023-11-20T22_10_41.909-03_00.html
│   │       ├── 2023-11-20T22_10_41.909-03_00.json
│   │       ├── 2023-11-20T22_10_43.716-03_00.html
│   │       ├── 2023-11-20T22_10_43.716-03_00.json
│   │       ├── 2023-11-20T22_10_43.933-03_00.html
│   │       ├── 2023-11-20T22_10_43.933-03_00.json
│   │       ├── 2023-11-20T22_10_44.973-03_00.html
│   │       ├── 2023-11-20T22_10_44.973-03_00.json
│   │       ├── 2023-11-20T22_10_46.240-03_00.html
│   │       ├── 2023-11-20T22_10_46.240-03_00.json
│   │       ├── 2023-11-20T22_10_46.493-03_00.html
│   │       ├── 2023-11-20T22_10_46.493-03_00.json
│   │       ├── 2023-11-20T22_10_46.743-03_00.html
│   │       ├── 2023-11-20T22_10_46.743-03_00.json
│   │       ├── 2023-11-20T22_10_47.256-03_00.html
│   │       ├── 2023-11-20T22_10_47.256-03_00.json
│   │       ├── 2023-11-20T22_10_48.019-03_00.html
│   │       ├── 2023-11-20T22_10_48.019-03_00.json
│   │       ├── 2023-11-20T22_10_48.800-03_00.html
│   │       ├── 2023-11-20T22_10_48.800-03_00.json
│   │       ├── 2023-11-20T22_10_49.314-03_00.html
│   │       ├── 2023-11-20T22_10_49.314-03_00.json
│   │       ├── 2023-11-20T22_10_49.636-03_00.html
│   │       ├── 2023-11-20T22_10_49.636-03_00.json
│   │       ├── 2023-11-20T22_10_50.618-03_00.html
│   │       ├── 2023-11-20T22_10_50.618-03_00.json
│   │       ├── 2023-11-20T22_10_51.397-03_00.html
│   │       ├── 2023-11-20T22_10_51.397-03_00.json
│   │       ├── 2023-11-20T22_10_51.897-03_00.html
│   │       ├── 2023-11-20T22_10_51.897-03_00.json
│   │       ├── 2023-11-20T22_10_52.787-03_00.html
│   │       ├── 2023-11-20T22_10_52.787-03_00.json
│   │       ├── 2023-11-20T22_10_53.191-03_00.html
│   │       ├── 2023-11-20T22_10_53.191-03_00.json
│   │       ├── 2023-11-20T22_10_53.508-03_00.html
│   │       ├── 2023-11-20T22_10_53.508-03_00.json
│   │       ├── 2023-11-20T22_10_54.015-03_00.html
│   │       ├── 2023-11-20T22_10_54.015-03_00.json
│   │       ├── 2023-11-20T22_10_54.310-03_00.html
│   │       ├── 2023-11-20T22_10_54.310-03_00.json
│   │       ├── 2023-11-20T22_10_54.470-03_00.html
│   │       ├── 2023-11-20T22_10_54.470-03_00.json
│   │       ├── 2023-11-20T22_10_54.803-03_00.html
│   │       ├── 2023-11-20T22_10_54.803-03_00.json
│   │       ├── 2023-11-20T22_10_55.092-03_00.html
│   │       ├── 2023-11-20T22_10_55.092-03_00.json
│   │       ├── 2023-11-20T22_10_55.322-03_00.html
│   │       ├── 2023-11-20T22_10_55.322-03_00.json
│   │       ├── 2023-11-20T22_10_55.589-03_00.html
│   │       ├── 2023-11-20T22_10_55.589-03_00.json
│   │       ├── 2023-11-20T22_10_56.733-03_00.html
│   │       ├── 2023-11-20T22_10_56.733-03_00.json
│   │       ├── 2023-11-20T22_10_57.093-03_00.html
│   │       ├── 2023-11-20T22_10_57.093-03_00.json
│   │       ├── 2023-11-20T22_10_57.971-03_00.html
│   │       ├── 2023-11-20T22_10_57.971-03_00.json
│   │       ├── 2023-11-20T22_10_58.457-03_00.html
│   │       ├── 2023-11-20T22_10_58.457-03_00.json
│   │       ├── 2023-11-20T22_10_58.733-03_00.html
│   │       ├── 2023-11-20T22_10_58.733-03_00.json
│   │       ├── 2023-11-20T22_10_59.229-03_00.html
│   │       ├── 2023-11-20T22_10_59.229-03_00.json
│   │       ├── 2023-11-20T22_10_59.492-03_00.html
│   │       ├── 2023-11-20T22_10_59.492-03_00.json
│   │       ├── 2023-11-20T22_10_59.751-03_00.html
│   │       ├── 2023-11-20T22_10_59.751-03_00.json
│   │       ├── 2023-11-20T22_10_59.997-03_00.html
│   │       ├── 2023-11-20T22_10_59.997-03_00.json
│   │       ├── 2023-11-20T22_11_00.250-03_00.html
│   │       ├── 2023-11-20T22_11_00.250-03_00.json
│   │       ├── 2023-11-20T22_11_00.492-03_00.html
│   │       ├── 2023-11-20T22_11_00.492-03_00.json
│   │       ├── 2023-11-20T22_11_01.407-03_00.html
│   │       ├── 2023-11-20T22_11_01.407-03_00.json
│   │       ├── 2023-11-20T22_11_01.933-03_00.html
│   │       ├── 2023-11-20T22_11_01.933-03_00.json
│   │       ├── 2023-11-20T22_11_02.155-03_00.html
│   │       ├── 2023-11-20T22_11_02.155-03_00.json
│   │       ├── 2023-11-20T22_11_02.414-03_00.html
│   │       ├── 2023-11-20T22_11_02.414-03_00.json
│   │       ├── 2023-11-20T22_11_03.990-03_00.html
│   │       ├── 2023-11-20T22_11_03.990-03_00.json
│   │       ├── 2023-11-20T22_11_04.583-03_00.html
│   │       ├── 2023-11-20T22_11_04.583-03_00.json
│   │       ├── 2023-11-20T22_11_04.818-03_00.html
│   │       ├── 2023-11-20T22_11_04.818-03_00.json
│   │       ├── 2023-11-20T22_11_05.106-03_00.html
│   │       ├── 2023-11-20T22_11_05.106-03_00.json
│   │       ├── 2023-11-20T22_11_05.354-03_00.html
│   │       ├── 2023-11-20T22_11_05.354-03_00.json
│   │       ├── 2023-11-20T22_11_05.628-03_00.html
│   │       ├── 2023-11-20T22_11_05.628-03_00.json
│   │       ├── 2023-11-20T22_11_06.158-03_00.html
│   │       ├── 2023-11-20T22_11_06.158-03_00.json
│   │       ├── 2023-11-20T22_11_06.430-03_00.html
│   │       ├── 2023-11-20T22_11_06.430-03_00.json
│   │       ├── 2023-11-20T22_11_06.679-03_00.html
│   │       ├── 2023-11-20T22_11_06.679-03_00.json
│   │       ├── 2023-11-20T22_11_07.530-03_00.html
│   │       ├── 2023-11-20T22_11_07.530-03_00.json
│   │       ├── 2023-11-20T22_11_08.265-03_00.html
│   │       ├── 2023-11-20T22_11_08.265-03_00.json
│   │       ├── 2023-11-20T22_11_09.022-03_00.html
│   │       ├── 2023-11-20T22_11_09.022-03_00.json
│   │       ├── 2023-11-20T22_11_09.298-03_00.html
│   │       ├── 2023-11-20T22_11_09.298-03_00.json
│   │       ├── 2023-11-20T22_11_10.275-03_00.html
│   │       ├── 2023-11-20T22_11_10.275-03_00.json
│   │       ├── 2023-11-20T22_11_10.699-03_00.html
│   │       ├── 2023-11-20T22_11_10.699-03_00.json
│   │       ├── 2023-11-20T22_11_11.076-03_00.html
│   │       ├── 2023-11-20T22_11_11.076-03_00.json
│   │       ├── 2023-11-20T22_11_11.308-03_00.html
│   │       ├── 2023-11-20T22_11_11.308-03_00.json
│   │       ├── 2023-11-20T22_11_11.848-03_00.html
│   │       ├── 2023-11-20T22_11_11.848-03_00.json
│   │       ├── 2023-11-20T22_11_12.164-03_00.html
│   │       ├── 2023-11-20T22_11_12.164-03_00.json
│   │       ├── 2023-11-20T22_11_12.449-03_00.html
│   │       ├── 2023-11-20T22_11_12.449-03_00.json
│   │       ├── 2023-11-20T22_11_12.760-03_00.html
│   │       ├── 2023-11-20T22_11_12.760-03_00.json
│   │       ├── 2023-11-20T22_11_12.904-03_00.html
│   │       ├── 2023-11-20T22_11_12.904-03_00.json
│   │       ├── 2023-11-20T22_11_13.233-03_00.html
│   │       ├── 2023-11-20T22_11_13.233-03_00.json
│   │       ├── 2023-11-20T22_11_14.772-03_00.html
│   │       ├── 2023-11-20T22_11_14.772-03_00.json
│   │       ├── 2023-11-20T22_11_15.278-03_00.html
│   │       ├── 2023-11-20T22_11_15.278-03_00.json
│   │       ├── 2023-11-20T22_11_15.542-03_00.html
│   │       ├── 2023-11-20T22_11_15.542-03_00.json
│   │       ├── 2023-11-20T22_11_16.538-03_00.html
│   │       ├── 2023-11-20T22_11_16.538-03_00.json
│   │       ├── 2023-11-20T22_11_16.809-03_00.html
│   │       ├── 2023-11-20T22_11_16.809-03_00.json
│   │       ├── 2023-11-20T22_11_17.566-03_00.html
│   │       ├── 2023-11-20T22_11_17.566-03_00.json
│   │       ├── 2023-11-20T22_11_18.346-03_00.html
│   │       ├── 2023-11-20T22_11_18.346-03_00.json
│   │       ├── 2023-11-20T22_11_18.570-03_00.html
│   │       ├── 2023-11-20T22_11_18.570-03_00.json
│   │       ├── 2023-11-20T22_11_18.825-03_00.html
│   │       ├── 2023-11-20T22_11_18.825-03_00.json
│   │       ├── 2023-11-20T22_11_19.334-03_00.html
│   │       ├── 2023-11-20T22_11_19.334-03_00.json
│   │       ├── 2023-11-20T22_11_19.852-03_00.html
│   │       ├── 2023-11-20T22_11_19.852-03_00.json
│   │       ├── 2023-11-20T22_11_20.108-03_00.html
│   │       ├── 2023-11-20T22_11_20.108-03_00.json
│   │       ├── 2023-11-20T22_11_20.595-03_00.html
│   │       ├── 2023-11-20T22_11_20.595-03_00.json
│   │       ├── 2023-11-20T22_11_21.107-03_00.html
│   │       ├── 2023-11-20T22_11_21.107-03_00.json
│   │       ├── 2023-11-20T22_11_21.597-03_00.html
│   │       ├── 2023-11-20T22_11_21.597-03_00.json
│   │       ├── 2023-11-20T22_11_22.009-03_00.html
│   │       ├── 2023-11-20T22_11_22.009-03_00.json
│   │       ├── 2023-11-20T22_11_22.354-03_00.html
│   │       ├── 2023-11-20T22_11_22.354-03_00.json
│   │       ├── 2023-11-20T22_11_22.597-03_00.html
│   │       ├── 2023-11-20T22_11_22.597-03_00.json
│   │       ├── 2023-11-20T22_11_22.865-03_00.html
│   │       ├── 2023-11-20T22_11_22.865-03_00.json
│   │       ├── 2023-11-20T22_11_23.369-03_00.html
│   │       ├── 2023-11-20T22_11_23.369-03_00.json
│   │       ├── 2023-11-20T22_11_24.113-03_00.html
│   │       ├── 2023-11-20T22_11_24.113-03_00.json
│   │       ├── 2023-11-20T22_11_24.465-03_00.html
│   │       ├── 2023-11-20T22_11_24.465-03_00.json
│   │       ├── 2023-11-20T22_11_25.471-03_00.html
│   │       ├── 2023-11-20T22_11_25.471-03_00.json
│   │       ├── 2023-11-20T22_11_25.707-03_00.html
│   │       ├── 2023-11-20T22_11_25.707-03_00.json
│   │       ├── 2023-11-20T22_11_26.469-03_00.html
│   │       ├── 2023-11-20T22_11_26.469-03_00.json
│   │       ├── 2023-11-20T22_11_26.800-03_00.html
│   │       ├── 2023-11-20T22_11_26.800-03_00.json
│   │       ├── 2023-11-20T22_11_27.273-03_00.html
│   │       ├── 2023-11-20T22_11_27.273-03_00.json
│   │       ├── 2023-11-20T22_11_28.050-03_00.html
│   │       ├── 2023-11-20T22_11_28.050-03_00.json
│   │       ├── 2023-11-20T22_11_28.272-03_00.html
│   │       ├── 2023-11-20T22_11_28.272-03_00.json
│   │       ├── 2023-11-20T22_11_29.068-03_00.html
│   │       ├── 2023-11-20T22_11_29.068-03_00.json
│   │       ├── 2023-11-20T22_11_29.321-03_00.html
│   │       ├── 2023-11-20T22_11_29.321-03_00.json
│   │       ├── 2023-11-20T22_11_29.975-03_00.html
│   │       ├── 2023-11-20T22_11_29.975-03_00.json
│   │       ├── 2023-11-20T22_11_30.583-03_00.html
│   │       ├── 2023-11-20T22_11_30.583-03_00.json
│   │       ├── 2023-11-20T22_11_30.967-03_00.html
│   │       ├── 2023-11-20T22_11_30.967-03_00.json
│   │       ├── 2023-11-20T22_11_31.346-03_00.html
│   │       ├── 2023-11-20T22_11_31.346-03_00.json
│   │       ├── 2023-11-20T22_11_32.328-03_00.html
│   │       ├── 2023-11-20T22_11_32.328-03_00.json
│   │       ├── 2023-11-20T22_11_34.382-03_00.html
│   │       ├── 2023-11-20T22_11_34.382-03_00.json
│   │       ├── 2023-11-20T22_11_34.870-03_00.html
│   │       ├── 2023-11-20T22_11_34.870-03_00.json
│   │       ├── 2023-11-20T22_11_35.872-03_00.html
│   │       ├── 2023-11-20T22_11_35.872-03_00.json
│   │       ├── 2023-11-20T22_11_36.929-03_00.html
│   │       ├── 2023-11-20T22_11_36.929-03_00.json
│   │       ├── 2023-11-20T22_11_37.434-03_00.html
│   │       ├── 2023-11-20T22_11_37.434-03_00.json
│   │       ├── 2023-11-20T22_11_37.689-03_00.html
│   │       ├── 2023-11-20T22_11_37.689-03_00.json
│   │       ├── 2023-11-20T22_11_39.095-03_00.html
│   │       ├── 2023-11-20T22_11_39.095-03_00.json
│   │       ├── 2023-11-20T22_11_39.454-03_00.html
│   │       ├── 2023-11-20T22_11_39.454-03_00.json
│   │       ├── 2023-11-20T22_11_40.478-03_00.html
│   │       ├── 2023-11-20T22_11_40.478-03_00.json
│   │       ├── 2023-11-20T22_11_41.204-03_00.html
│   │       ├── 2023-11-20T22_11_41.204-03_00.json
│   │       ├── 2023-11-20T22_11_41.791-03_00.html
│   │       ├── 2023-11-20T22_11_41.791-03_00.json
│   │       ├── 2023-11-20T22_11_41.990-03_00.html
│   │       ├── 2023-11-20T22_11_41.990-03_00.json
│   │       ├── 2023-11-20T22_11_45.480-03_00.html
│   │       ├── 2023-11-20T22_11_45.480-03_00.json
│   │       ├── 2023-11-20T22_11_46.035-03_00.html
│   │       ├── 2023-11-20T22_11_46.035-03_00.json
│   │       ├── 2023-11-20T22_11_46.332-03_00.html
│   │       ├── 2023-11-20T22_11_46.332-03_00.json
│   │       ├── 2023-11-20T22_11_46.839-03_00.html
│   │       ├── 2023-11-20T22_11_46.839-03_00.json
│   │       ├── 2023-11-20T22_11_47.365-03_00.html
│   │       ├── 2023-11-20T22_11_47.365-03_00.json
│   │       ├── 2023-11-20T22_11_49.653-03_00.html
│   │       ├── 2023-11-20T22_11_49.653-03_00.json
│   │       ├── 2023-11-20T22_11_49.880-03_00.html
│   │       ├── 2023-11-20T22_11_49.880-03_00.json
│   │       ├── 2023-11-20T22_11_50.163-03_00.html
│   │       ├── 2023-11-20T22_11_50.163-03_00.json
│   │       ├── 2023-11-20T22_11_50.319-03_00.html
│   │       ├── 2023-11-20T22_11_50.319-03_00.json
│   │       ├── 2023-11-20T22_11_50.956-03_00.html
│   │       ├── 2023-11-20T22_11_50.956-03_00.json
│   │       ├── 2023-11-20T22_11_52.807-03_00.html
│   │       ├── 2023-11-20T22_11_52.807-03_00.json
│   │       ├── 2023-11-20T22_11_53.295-03_00.html
│   │       ├── 2023-11-20T22_11_53.295-03_00.json
│   │       ├── 2023-11-20T22_11_53.878-03_00.html
│   │       ├── 2023-11-20T22_11_53.878-03_00.json
│   │       ├── 2023-11-20T22_11_54.117-03_00.html
│   │       ├── 2023-11-20T22_11_54.117-03_00.json
│   │       ├── 2023-11-20T22_11_54.359-03_00.html
│   │       ├── 2023-11-20T22_11_54.359-03_00.json
│   │       ├── 2023-11-20T22_11_55.436-03_00.html
│   │       ├── 2023-11-20T22_11_55.436-03_00.json
│   │       ├── 2023-11-20T22_11_56.282-03_00.html
│   │       ├── 2023-11-20T22_11_56.282-03_00.json
│   │       ├── 2023-11-20T22_11_56.546-03_00.html
│   │       ├── 2023-11-20T22_11_56.546-03_00.json
│   │       ├── 2023-11-20T22_11_56.780-03_00.html
│   │       ├── 2023-11-20T22_11_56.780-03_00.json
│   │       ├── 2023-11-20T22_11_57.493-03_00.html
│   │       ├── 2023-11-20T22_11_57.493-03_00.json
│   │       ├── 2023-11-20T22_11_58.094-03_00.html
│   │       ├── 2023-11-20T22_11_58.094-03_00.json
│   │       ├── 2023-11-20T22_11_58.414-03_00.html
│   │       ├── 2023-11-20T22_11_58.414-03_00.json
│   │       ├── 2023-11-20T22_11_58.800-03_00.html
│   │       ├── 2023-11-20T22_11_58.800-03_00.json
│   │       ├── 2023-11-20T22_11_59.151-03_00.html
│   │       ├── 2023-11-20T22_11_59.151-03_00.json
│   │       ├── 2023-11-20T22_11_59.934-03_00.html
│   │       ├── 2023-11-20T22_11_59.934-03_00.json
│   │       ├── 2023-11-20T22_12_00.446-03_00.html
│   │       ├── 2023-11-20T22_12_00.446-03_00.json
│   │       ├── 2023-11-20T22_12_00.594-03_00.html
│   │       ├── 2023-11-20T22_12_00.594-03_00.json
│   │       ├── 2023-11-20T22_12_01.185-03_00.html
│   │       ├── 2023-11-20T22_12_01.185-03_00.json
│   │       ├── 2023-11-20T22_12_01.941-03_00.html
│   │       ├── 2023-11-20T22_12_01.941-03_00.json
│   │       ├── 2023-11-20T22_12_02.190-03_00.html
│   │       ├── 2023-11-20T22_12_02.190-03_00.json
│   │       ├── 2023-11-20T22_12_03.611-03_00.html
│   │       ├── 2023-11-20T22_12_03.611-03_00.json
│   │       ├── 2023-11-20T22_12_03.896-03_00.html
│   │       ├── 2023-11-20T22_12_03.896-03_00.json
│   │       ├── 2023-11-20T22_12_04.378-03_00.html
│   │       ├── 2023-11-20T22_12_04.378-03_00.json
│   │       ├── 2023-11-20T22_12_04.616-03_00.html
│   │       ├── 2023-11-20T22_12_04.616-03_00.json
│   │       ├── 2023-11-20T22_12_05.369-03_00.html
│   │       ├── 2023-11-20T22_12_05.369-03_00.json
│   │       ├── 2023-11-20T22_12_05.665-03_00.html
│   │       ├── 2023-11-20T22_12_05.665-03_00.json
│   │       ├── 2023-11-20T22_12_05.879-03_00.html
│   │       ├── 2023-11-20T22_12_05.879-03_00.json
│   │       ├── 2023-11-20T22_12_09.324-03_00.html
│   │       ├── 2023-11-20T22_12_09.324-03_00.json
│   │       ├── 2023-11-20T22_12_09.469-03_00.html
│   │       ├── 2023-11-20T22_12_09.469-03_00.json
│   │       ├── 2023-11-20T22_12_09.838-03_00.html
│   │       ├── 2023-11-20T22_12_09.838-03_00.json
│   │       ├── 2023-11-20T22_12_10.085-03_00.html
│   │       ├── 2023-11-20T22_12_10.085-03_00.json
│   │       ├── 2023-11-20T22_12_10.317-03_00.html
│   │       ├── 2023-11-20T22_12_10.317-03_00.json
│   │       ├── 2023-11-20T22_12_10.901-03_00.html
│   │       ├── 2023-11-20T22_12_10.901-03_00.json
│   │       ├── 2023-11-20T22_12_11.909-03_00.html
│   │       ├── 2023-11-20T22_12_11.909-03_00.json
│   │       ├── 2023-11-20T22_12_13.175-03_00.html
│   │       ├── 2023-11-20T22_12_13.175-03_00.json
│   │       ├── 2023-11-20T22_12_13.889-03_00.html
│   │       ├── 2023-11-20T22_12_13.889-03_00.json
│   │       ├── 2023-11-20T22_12_14.228-03_00.html
│   │       ├── 2023-11-20T22_12_14.228-03_00.json
│   │       ├── 2023-11-20T22_12_14.477-03_00.html
│   │       ├── 2023-11-20T22_12_14.477-03_00.json
│   │       ├── 2023-11-20T22_12_14.995-03_00.html
│   │       ├── 2023-11-20T22_12_14.995-03_00.json
│   │       ├── 2023-11-20T22_12_15.222-03_00.html
│   │       ├── 2023-11-20T22_12_15.222-03_00.json
│   │       ├── 2023-11-20T22_12_15.736-03_00.html
│   │       ├── 2023-11-20T22_12_15.736-03_00.json
│   │       ├── 2023-11-20T22_12_16.243-03_00.html
│   │       ├── 2023-11-20T22_12_16.243-03_00.json
│   │       ├── 2023-11-20T22_12_17.265-03_00.html
│   │       ├── 2023-11-20T22_12_17.265-03_00.json
│   │       ├── 2023-11-20T22_12_18.044-03_00.html
│   │       ├── 2023-11-20T22_12_18.044-03_00.json
│   │       ├── 2023-11-20T22_12_18.257-03_00.html
│   │       ├── 2023-11-20T22_12_18.257-03_00.json
│   │       ├── 2023-11-20T22_12_18.775-03_00.html
│   │       ├── 2023-11-20T22_12_18.775-03_00.json
│   │       ├── 2023-11-20T22_12_19.288-03_00.html
│   │       ├── 2023-11-20T22_12_19.288-03_00.json
│   │       ├── 2023-11-20T22_12_19.418-03_00.html
│   │       ├── 2023-11-20T22_12_19.418-03_00.json
│   │       ├── 2023-11-20T22_12_20.907-03_00.html
│   │       ├── 2023-11-20T22_12_20.907-03_00.json
│   │       ├── 2023-11-20T22_12_21.477-03_00.html
│   │       ├── 2023-11-20T22_12_21.477-03_00.json
│   │       ├── 2023-11-20T22_12_23.778-03_00.html
│   │       ├── 2023-11-20T22_12_23.778-03_00.json
│   │       ├── 2023-11-20T22_12_24.296-03_00.html
│   │       ├── 2023-11-20T22_12_24.296-03_00.json
│   │       ├── 2023-11-20T22_12_25.023-03_00.html
│   │       ├── 2023-11-20T22_12_25.023-03_00.json
│   │       ├── 2023-11-20T22_12_25.280-03_00.html
│   │       ├── 2023-11-20T22_12_25.280-03_00.json
│   │       ├── 2023-11-20T22_12_26.161-03_00.html
│   │       ├── 2023-11-20T22_12_26.161-03_00.json
│   │       ├── 2023-11-20T22_12_26.647-03_00.html
│   │       ├── 2023-11-20T22_12_26.647-03_00.json
│   │       ├── 2023-11-20T22_12_26.788-03_00.html
│   │       ├── 2023-11-20T22_12_26.788-03_00.json
│   │       ├── 2023-11-20T22_12_27.398-03_00.html
│   │       ├── 2023-11-20T22_12_27.398-03_00.json
│   │       ├── 2023-11-20T22_12_27.909-03_00.html
│   │       ├── 2023-11-20T22_12_27.909-03_00.json
│   │       ├── 2023-11-20T22_12_28.406-03_00.html
│   │       ├── 2023-11-20T22_12_28.406-03_00.json
│   │       ├── 2023-11-20T22_12_28.667-03_00.html
│   │       ├── 2023-11-20T22_12_28.667-03_00.json
│   │       ├── 2023-11-20T22_12_28.908-03_00.html
│   │       ├── 2023-11-20T22_12_28.908-03_00.json
│   │       ├── 2023-11-20T22_12_29.153-03_00.html
│   │       ├── 2023-11-20T22_12_29.153-03_00.json
│   │       ├── 2023-11-20T22_12_29.420-03_00.html
│   │       ├── 2023-11-20T22_12_29.420-03_00.json
│   │       ├── 2023-11-20T22_12_30.506-03_00.html
│   │       ├── 2023-11-20T22_12_30.506-03_00.json
│   │       ├── 2023-11-20T22_12_30.986-03_00.html
│   │       ├── 2023-11-20T22_12_30.986-03_00.json
│   │       ├── 2023-11-20T22_12_31.524-03_00.html
│   │       ├── 2023-11-20T22_12_31.524-03_00.json
│   │       ├── 2023-11-20T22_12_32.248-03_00.html
│   │       ├── 2023-11-20T22_12_32.248-03_00.json
│   │       ├── 2023-11-20T22_12_33.318-03_00.html
│   │       ├── 2023-11-20T22_12_33.318-03_00.json
│   │       ├── 2023-11-20T22_12_34.597-03_00.html
│   │       ├── 2023-11-20T22_12_34.597-03_00.json
│   │       ├── 2023-11-20T22_12_34.897-03_00.html
│   │       ├── 2023-11-20T22_12_34.897-03_00.json
│   │       ├── 2023-11-20T22_12_35.392-03_00.html
│   │       ├── 2023-11-20T22_12_35.392-03_00.json
│   │       ├── 2023-11-20T22_12_36.630-03_00.html
│   │       ├── 2023-11-20T22_12_36.630-03_00.json
│   │       ├── 2023-11-20T22_12_38.138-03_00.html
│   │       ├── 2023-11-20T22_12_38.138-03_00.json
│   │       ├── 2023-11-20T22_12_38.670-03_00.html
│   │       ├── 2023-11-20T22_12_38.670-03_00.json
│   │       ├── 2023-11-20T22_12_38.906-03_00.html
│   │       ├── 2023-11-20T22_12_38.906-03_00.json
│   │       ├── 2023-11-20T22_12_39.926-03_00.html
│   │       ├── 2023-11-20T22_12_39.926-03_00.json
│   │       ├── 2023-11-20T22_12_40.147-03_00.html
│   │       ├── 2023-11-20T22_12_40.147-03_00.json
│   │       ├── 2023-11-20T22_12_40.651-03_00.html
│   │       ├── 2023-11-20T22_12_40.651-03_00.json
│   │       ├── 2023-11-20T22_12_40.931-03_00.html
│   │       ├── 2023-11-20T22_12_40.931-03_00.json
│   │       ├── 2023-11-20T22_12_41.417-03_00.html
│   │       ├── 2023-11-20T22_12_41.417-03_00.json
│   │       ├── 2023-11-20T22_12_41.663-03_00.html
│   │       ├── 2023-11-20T22_12_41.663-03_00.json
│   │       ├── 2023-11-20T22_12_42.415-03_00.html
│   │       ├── 2023-11-20T22_12_42.415-03_00.json
│   │       ├── 2023-11-20T22_12_42.688-03_00.html
│   │       ├── 2023-11-20T22_12_42.688-03_00.json
│   │       ├── 2023-11-20T22_12_42.930-03_00.html
│   │       ├── 2023-11-20T22_12_42.930-03_00.json
│   │       ├── 2023-11-20T22_12_43.191-03_00.html
│   │       ├── 2023-11-20T22_12_43.191-03_00.json
│   │       ├── 2023-11-20T22_12_43.430-03_00.html
│   │       ├── 2023-11-20T22_12_43.430-03_00.json
│   │       ├── 2023-11-20T22_12_43.681-03_00.html
│   │       ├── 2023-11-20T22_12_43.681-03_00.json
│   │       ├── 2023-11-20T22_12_43.946-03_00.html
│   │       ├── 2023-11-20T22_12_43.946-03_00.json
│   │       ├── 2023-11-20T22_12_44.209-03_00.html
│   │       ├── 2023-11-20T22_12_44.209-03_00.json
│   │       ├── 2023-11-20T22_12_44.962-03_00.html
│   │       ├── 2023-11-20T22_12_44.962-03_00.json
│   │       ├── 2023-11-20T22_12_45.186-03_00.html
│   │       ├── 2023-11-20T22_12_45.186-03_00.json
│   │       ├── 2023-11-20T22_12_46.463-03_00.html
│   │       ├── 2023-11-20T22_12_46.463-03_00.json
│   │       ├── 2023-11-20T22_12_47.256-03_00.html
│   │       ├── 2023-11-20T22_12_47.256-03_00.json
│   │       ├── 2023-11-20T22_12_47.758-03_00.html
│   │       ├── 2023-11-20T22_12_47.758-03_00.json
│   │       ├── 2023-11-20T22_12_48.009-03_00.html
│   │       ├── 2023-11-20T22_12_48.009-03_00.json
│   │       ├── 2023-11-20T22_12_48.253-03_00.html
│   │       ├── 2023-11-20T22_12_48.253-03_00.json
│   │       ├── 2023-11-20T22_12_48.514-03_00.html
│   │       ├── 2023-11-20T22_12_48.514-03_00.json
│   │       ├── 2023-11-20T22_12_48.665-03_00.html
│   │       ├── 2023-11-20T22_12_48.665-03_00.json
│   │       ├── 2023-11-20T22_12_49.014-03_00.html
│   │       ├── 2023-11-20T22_12_49.014-03_00.json
│   │       ├── 2023-11-20T22_12_49.866-03_00.html
│   │       ├── 2023-11-20T22_12_49.866-03_00.json
│   │       ├── 2023-11-20T22_12_50.079-03_00.html
│   │       ├── 2023-11-20T22_12_50.079-03_00.json
│   │       ├── 2023-11-20T22_12_50.617-03_00.html
│   │       ├── 2023-11-20T22_12_50.617-03_00.json
│   │       ├── 2023-11-20T22_12_51.121-03_00.html
│   │       ├── 2023-11-20T22_12_51.121-03_00.json
│   │       ├── 2023-11-20T22_12_51.370-03_00.html
│   │       ├── 2023-11-20T22_12_51.370-03_00.json
│   │       ├── 2023-11-20T22_12_51.864-03_00.html
│   │       ├── 2023-11-20T22_12_51.864-03_00.json
│   │       ├── 2023-11-20T22_12_53.652-03_00.html
│   │       ├── 2023-11-20T22_12_53.652-03_00.json
│   │       ├── 2023-11-20T22_12_53.896-03_00.html
│   │       ├── 2023-11-20T22_12_53.896-03_00.json
│   │       ├── 2023-11-20T22_12_55.444-03_00.html
│   │       ├── 2023-11-20T22_12_55.444-03_00.json
│   │       ├── 2023-11-20T22_12_56.186-03_00.html
│   │       ├── 2023-11-20T22_12_56.186-03_00.json
│   │       ├── 2023-11-20T22_12_57.328-03_00.html
│   │       ├── 2023-11-20T22_12_57.328-03_00.json
│   │       ├── 2023-11-20T22_12_58.069-03_00.html
│   │       ├── 2023-11-20T22_12_58.069-03_00.json
│   │       ├── 2023-11-20T22_12_58.367-03_00.html
│   │       ├── 2023-11-20T22_12_58.367-03_00.json
│   │       ├── 2023-11-20T22_12_58.924-03_00.html
│   │       ├── 2023-11-20T22_12_58.924-03_00.json
│   │       ├── 2023-11-20T22_12_59.349-03_00.html
│   │       ├── 2023-11-20T22_12_59.349-03_00.json
│   │       ├── 2023-11-20T22_13_01.083-03_00.html
│   │       ├── 2023-11-20T22_13_01.083-03_00.json
│   │       ├── 2023-11-20T22_13_01.994-03_00.html
│   │       ├── 2023-11-20T22_13_01.994-03_00.json
│   │       ├── 2023-11-20T22_13_02.442-03_00.html
│   │       ├── 2023-11-20T22_13_02.442-03_00.json
│   │       ├── 2023-11-20T22_13_03.321-03_00.html
│   │       ├── 2023-11-20T22_13_03.321-03_00.json
│   │       ├── 2023-11-20T22_13_03.809-03_00.html
│   │       ├── 2023-11-20T22_13_03.809-03_00.json
│   │       ├── 2023-11-20T22_13_04.353-03_00.html
│   │       ├── 2023-11-20T22_13_04.353-03_00.json
│   │       ├── 2023-11-20T22_13_04.852-03_00.html
│   │       ├── 2023-11-20T22_13_04.852-03_00.json
│   │       ├── 2023-11-20T22_13_05.624-03_00.html
│   │       ├── 2023-11-20T22_13_05.624-03_00.json
│   │       ├── 2023-11-20T22_13_05.873-03_00.html
│   │       ├── 2023-11-20T22_13_05.873-03_00.json
│   │       ├── 2023-11-20T22_13_06.124-03_00.html
│   │       ├── 2023-11-20T22_13_06.124-03_00.json
│   │       ├── 2023-11-20T22_13_06.397-03_00.html
│   │       ├── 2023-11-20T22_13_06.397-03_00.json
│   │       ├── 2023-11-20T22_13_07.333-03_00.html
│   │       ├── 2023-11-20T22_13_07.333-03_00.json
│   │       ├── 2023-11-20T22_13_07.958-03_00.html
│   │       ├── 2023-11-20T22_13_07.958-03_00.json
│   │       ├── 2023-11-20T22_13_08.411-03_00.html
│   │       ├── 2023-11-20T22_13_08.411-03_00.json
│   │       ├── 2023-11-20T22_13_08.719-03_00.html
│   │       ├── 2023-11-20T22_13_08.719-03_00.json
│   │       ├── 2023-11-20T22_13_09.000-03_00.html
│   │       ├── 2023-11-20T22_13_09.000-03_00.json
│   │       ├── 2023-11-20T22_13_09.134-03_00.html
│   │       ├── 2023-11-20T22_13_09.134-03_00.json
│   │       ├── 2023-11-20T22_13_09.767-03_00.html
│   │       ├── 2023-11-20T22_13_09.767-03_00.json
│   │       ├── 2023-11-20T22_13_10.047-03_00.html
│   │       ├── 2023-11-20T22_13_10.047-03_00.json
│   │       ├── 2023-11-20T22_13_10.280-03_00.html
│   │       ├── 2023-11-20T22_13_10.280-03_00.json
│   │       ├── 2023-11-20T22_13_10.536-03_00.html
│   │       ├── 2023-11-20T22_13_10.536-03_00.json
│   │       ├── 2023-11-20T22_13_10.689-03_00.html
│   │       ├── 2023-11-20T22_13_10.689-03_00.json
│   │       ├── 2023-11-20T22_13_13.665-03_00.html
│   │       ├── 2023-11-20T22_13_13.665-03_00.json
│   │       ├── 2023-11-20T22_13_14.416-03_00.html
│   │       ├── 2023-11-20T22_13_14.416-03_00.json
│   │       ├── 2023-11-20T22_13_15.223-03_00.html
│   │       ├── 2023-11-20T22_13_15.223-03_00.json
│   │       ├── 2023-11-20T22_13_16.057-03_00.html
│   │       ├── 2023-11-20T22_13_16.057-03_00.json
│   │       ├── 2023-11-20T22_13_16.380-03_00.html
│   │       ├── 2023-11-20T22_13_16.380-03_00.json
│   │       ├── 2023-11-20T22_13_16.626-03_00.html
│   │       ├── 2023-11-20T22_13_16.626-03_00.json
│   │       ├── 2023-11-20T22_13_16.888-03_00.html
│   │       ├── 2023-11-20T22_13_16.888-03_00.json
│   │       ├── 2023-11-20T22_13_17.136-03_00.html
│   │       ├── 2023-11-20T22_13_17.136-03_00.json
│   │       ├── 2023-11-20T22_13_17.688-03_00.html
│   │       ├── 2023-11-20T22_13_17.688-03_00.json
│   │       ├── 2023-11-20T22_13_19.028-03_00.html
│   │       ├── 2023-11-20T22_13_19.028-03_00.json
│   │       ├── 2023-11-20T22_13_21.002-03_00.html
│   │       ├── 2023-11-20T22_13_21.002-03_00.json
│   │       ├── 2023-11-20T22_13_21.273-03_00.html
│   │       ├── 2023-11-20T22_13_21.273-03_00.json
│   │       ├── 2023-11-20T22_13_22.066-03_00.html
│   │       ├── 2023-11-20T22_13_22.066-03_00.json
│   │       ├── 2023-11-20T22_13_22.799-03_00.html
│   │       ├── 2023-11-20T22_13_22.799-03_00.json
│   │       ├── 2023-11-20T22_13_23.504-03_00.html
│   │       ├── 2023-11-20T22_13_23.504-03_00.json
│   │       ├── 2023-11-20T22_13_25.150-03_00.html
│   │       ├── 2023-11-20T22_13_25.150-03_00.json
│   │       ├── 2023-11-20T22_13_25.408-03_00.html
│   │       ├── 2023-11-20T22_13_25.408-03_00.json
│   │       ├── 2023-11-20T22_13_25.670-03_00.html
│   │       ├── 2023-11-20T22_13_25.670-03_00.json
│   │       ├── 2023-11-20T22_13_25.897-03_00.html
│   │       ├── 2023-11-20T22_13_25.897-03_00.json
│   │       ├── 2023-11-20T22_13_26.139-03_00.html
│   │       ├── 2023-11-20T22_13_26.139-03_00.json
│   │       ├── 2023-11-20T22_13_26.414-03_00.html
│   │       ├── 2023-11-20T22_13_26.414-03_00.json
│   │       ├── 2023-11-20T22_13_26.657-03_00.html
│   │       ├── 2023-11-20T22_13_26.657-03_00.json
│   │       ├── 2023-11-20T22_13_27.008-03_00.html
│   │       ├── 2023-11-20T22_13_27.008-03_00.json
│   │       ├── 2023-11-20T22_13_27.966-03_00.html
│   │       ├── 2023-11-20T22_13_27.966-03_00.json
│   │       ├── 2023-11-20T22_13_28.203-03_00.html
│   │       ├── 2023-11-20T22_13_28.203-03_00.json
│   │       ├── 2023-11-20T22_13_28.698-03_00.html
│   │       ├── 2023-11-20T22_13_28.698-03_00.json
│   │       ├── 2023-11-20T22_13_29.478-03_00.html
│   │       ├── 2023-11-20T22_13_29.478-03_00.json
│   │       ├── 2023-11-20T22_13_29.731-03_00.html
│   │       ├── 2023-11-20T22_13_29.731-03_00.json
│   │       ├── 2023-11-20T22_13_30.220-03_00.html
│   │       ├── 2023-11-20T22_13_30.220-03_00.json
│   │       ├── 2023-11-20T22_13_32.274-03_00.html
│   │       ├── 2023-11-20T22_13_32.274-03_00.json
│   │       ├── 2023-11-20T22_13_33.095-03_00.html
│   │       ├── 2023-11-20T22_13_33.095-03_00.json
│   │       ├── 2023-11-20T22_13_34.107-03_00.html
│   │       ├── 2023-11-20T22_13_34.107-03_00.json
│   │       ├── 2023-11-20T22_13_34.624-03_00.html
│   │       ├── 2023-11-20T22_13_34.624-03_00.json
│   │       ├── 2023-11-20T22_13_34.859-03_00.html
│   │       ├── 2023-11-20T22_13_34.859-03_00.json
│   │       ├── 2023-11-20T22_13_35.344-03_00.html
│   │       ├── 2023-11-20T22_13_35.344-03_00.json
│   │       ├── 2023-11-20T22_13_35.625-03_00.html
│   │       ├── 2023-11-20T22_13_35.625-03_00.json
│   │       ├── 2023-11-20T22_13_35.854-03_00.html
│   │       ├── 2023-11-20T22_13_35.854-03_00.json
│   │       ├── 2023-11-20T22_13_37.180-03_00.html
│   │       ├── 2023-11-20T22_13_37.180-03_00.json
│   │       ├── 2023-11-20T22_13_38.469-03_00.html
│   │       ├── 2023-11-20T22_13_38.469-03_00.json
│   │       ├── 2023-11-20T22_13_39.214-03_00.html
│   │       ├── 2023-11-20T22_13_39.214-03_00.json
│   │       ├── 2023-11-20T22_13_39.348-03_00.html
│   │       ├── 2023-11-20T22_13_39.348-03_00.json
│   │       ├── 2023-11-20T22_13_40.468-03_00.html
│   │       ├── 2023-11-20T22_13_40.468-03_00.json
│   │       ├── 2023-11-20T22_13_41.214-03_00.html
│   │       ├── 2023-11-20T22_13_41.214-03_00.json
│   │       ├── 2023-11-20T22_13_41.763-03_00.html
│   │       ├── 2023-11-20T22_13_41.763-03_00.json
│   │       ├── 2023-11-20T22_13_42.009-03_00.html
│   │       ├── 2023-11-20T22_13_42.009-03_00.json
│   │       ├── 2023-11-20T22_13_42.827-03_00.html
│   │       ├── 2023-11-20T22_13_42.827-03_00.json
│   │       ├── 2023-11-20T22_13_43.062-03_00.html
│   │       ├── 2023-11-20T22_13_43.062-03_00.json
│   │       ├── 2023-11-20T22_13_44.656-03_00.html
│   │       ├── 2023-11-20T22_13_44.656-03_00.json
│   │       ├── 2023-11-20T22_13_45.124-03_00.html
│   │       ├── 2023-11-20T22_13_45.124-03_00.json
│   │       ├── 2023-11-20T22_13_46.576-03_00.html
│   │       ├── 2023-11-20T22_13_46.576-03_00.json
│   │       ├── 2023-11-20T22_13_46.848-03_00.html
│   │       ├── 2023-11-20T22_13_46.848-03_00.json
│   │       ├── 2023-11-20T22_13_47.341-03_00.html
│   │       ├── 2023-11-20T22_13_47.341-03_00.json
│   │       ├── 2023-11-20T22_13_47.590-03_00.html
│   │       ├── 2023-11-20T22_13_47.590-03_00.json
│   │       ├── 2023-11-20T22_13_47.900-03_00.html
│   │       ├── 2023-11-20T22_13_47.900-03_00.json
│   │       ├── 2023-11-20T22_13_48.671-03_00.html
│   │       ├── 2023-11-20T22_13_48.671-03_00.json
│   │       ├── 2023-11-20T22_13_49.174-03_00.html
│   │       ├── 2023-11-20T22_13_49.174-03_00.json
│   │       ├── 2023-11-20T22_13_49.443-03_00.html
│   │       ├── 2023-11-20T22_13_49.443-03_00.json
│   │       ├── 2023-11-20T22_13_50.449-03_00.html
│   │       ├── 2023-11-20T22_13_50.449-03_00.json
│   │       ├── 2023-11-20T22_13_51.045-03_00.html
│   │       ├── 2023-11-20T22_13_51.045-03_00.json
│   │       ├── 2023-11-20T22_13_52.165-03_00.html
│   │       ├── 2023-11-20T22_13_52.165-03_00.json
│   │       ├── 2023-11-20T22_13_53.989-03_00.html
│   │       ├── 2023-11-20T22_13_53.989-03_00.json
│   │       ├── 2023-11-20T22_13_54.500-03_00.html
│   │       ├── 2023-11-20T22_13_54.500-03_00.json
│   │       ├── 2023-11-20T22_13_54.803-03_00.html
│   │       ├── 2023-11-20T22_13_54.803-03_00.json
│   │       ├── 2023-11-20T22_13_56.126-03_00.html
│   │       ├── 2023-11-20T22_13_56.126-03_00.json
│   │       ├── 2023-11-20T22_13_56.380-03_00.html
│   │       ├── 2023-11-20T22_13_56.380-03_00.json
│   │       ├── 2023-11-20T22_13_56.647-03_00.html
│   │       ├── 2023-11-20T22_13_56.647-03_00.json
│   │       ├── 2023-11-20T22_13_56.934-03_00.html
│   │       ├── 2023-11-20T22_13_56.934-03_00.json
│   │       ├── 2023-11-20T22_13_57.156-03_00.html
│   │       ├── 2023-11-20T22_13_57.156-03_00.json
│   │       ├── 2023-11-20T22_13_57.408-03_00.html
│   │       ├── 2023-11-20T22_13_57.408-03_00.json
│   │       ├── 2023-11-20T22_13_57.664-03_00.html
│   │       ├── 2023-11-20T22_13_57.664-03_00.json
│   │       ├── 2023-11-20T22_13_57.931-03_00.html
│   │       ├── 2023-11-20T22_13_57.931-03_00.json
│   │       ├── 2023-11-20T22_13_58.864-03_00.html
│   │       ├── 2023-11-20T22_13_58.864-03_00.json
│   │       ├── 2023-11-20T22_13_59.455-03_00.html
│   │       ├── 2023-11-20T22_13_59.455-03_00.json
│   │       ├── 2023-11-20T22_13_59.964-03_00.html
│   │       ├── 2023-11-20T22_13_59.964-03_00.json
│   │       ├── 2023-11-20T22_14_00.474-03_00.html
│   │       ├── 2023-11-20T22_14_00.474-03_00.json
│   │       ├── 2023-11-20T22_14_00.737-03_00.html
│   │       ├── 2023-11-20T22_14_00.737-03_00.json
│   │       ├── 2023-11-20T22_14_00.965-03_00.html
│   │       ├── 2023-11-20T22_14_00.965-03_00.json
│   │       ├── 2023-11-20T22_14_01.879-03_00.html
│   │       ├── 2023-11-20T22_14_01.879-03_00.json
│   │       ├── 2023-11-20T22_14_02.236-03_00.html
│   │       ├── 2023-11-20T22_14_02.236-03_00.json
│   │       ├── 2023-11-20T22_14_02.472-03_00.html
│   │       ├── 2023-11-20T22_14_02.472-03_00.json
│   │       ├── 2023-11-20T22_14_03.521-03_00.html
│   │       ├── 2023-11-20T22_14_03.521-03_00.json
│   │       ├── 2023-11-20T22_14_03.766-03_00.html
│   │       ├── 2023-11-20T22_14_03.766-03_00.json
│   │       ├── 2023-11-20T22_14_04.594-03_00.html
│   │       ├── 2023-11-20T22_14_04.594-03_00.json
│   │       ├── 2023-11-20T22_14_05.791-03_00.html
│   │       ├── 2023-11-20T22_14_05.791-03_00.json
│   │       ├── 2023-11-20T22_14_06.365-03_00.html
│   │       ├── 2023-11-20T22_14_06.365-03_00.json
│   │       ├── 2023-11-20T22_14_07.442-03_00.html
│   │       ├── 2023-11-20T22_14_07.442-03_00.json
│   │       ├── 2023-11-20T22_14_08.215-03_00.html
│   │       ├── 2023-11-20T22_14_08.215-03_00.json
│   │       ├── 2023-11-20T22_14_08.846-03_00.html
│   │       ├── 2023-11-20T22_14_08.846-03_00.json
│   │       ├── 2023-11-20T22_14_10.295-03_00.html
│   │       ├── 2023-11-20T22_14_10.295-03_00.json
│   │       ├── 2023-11-20T22_14_10.560-03_00.html
│   │       ├── 2023-11-20T22_14_10.560-03_00.json
│   │       ├── 2023-11-20T22_14_12.016-03_00.html
│   │       ├── 2023-11-20T22_14_12.016-03_00.json
│   │       ├── 2023-11-20T22_14_12.263-03_00.html
│   │       ├── 2023-11-20T22_14_12.263-03_00.json
│   │       ├── 2023-11-20T22_14_14.125-03_00.html
│   │       ├── 2023-11-20T22_14_14.125-03_00.json
│   │       ├── 2023-11-20T22_14_14.545-03_00.html
│   │       ├── 2023-11-20T22_14_14.545-03_00.json
│   │       ├── 2023-11-20T22_14_17.264-03_00.html
│   │       ├── 2023-11-20T22_14_17.264-03_00.json
│   │       ├── 2023-11-20T22_14_17.498-03_00.html
│   │       ├── 2023-11-20T22_14_17.498-03_00.json
│   │       ├── 2023-11-20T22_14_17.781-03_00.html
│   │       ├── 2023-11-20T22_14_17.781-03_00.json
│   │       ├── 2023-11-20T22_14_18.043-03_00.html
│   │       ├── 2023-11-20T22_14_18.043-03_00.json
│   │       ├── 2023-11-20T22_14_19.825-03_00.html
│   │       ├── 2023-11-20T22_14_19.825-03_00.json
│   │       ├── 2023-11-20T22_14_20.077-03_00.html
│   │       ├── 2023-11-20T22_14_20.077-03_00.json
│   │       ├── 2023-11-20T22_14_21.586-03_00.html
│   │       ├── 2023-11-20T22_14_21.586-03_00.json
│   │       ├── 2023-11-20T22_14_23.535-03_00.html
│   │       ├── 2023-11-20T22_14_23.535-03_00.json
│   │       ├── 2023-11-20T22_14_24.026-03_00.html
│   │       ├── 2023-11-20T22_14_24.026-03_00.json
│   │       ├── 2023-11-20T22_14_24.270-03_00.html
│   │       ├── 2023-11-20T22_14_24.270-03_00.json
│   │       ├── 2023-11-20T22_14_24.518-03_00.html
│   │       ├── 2023-11-20T22_14_24.518-03_00.json
│   │       ├── 2023-11-20T22_14_25.775-03_00.html
│   │       ├── 2023-11-20T22_14_25.775-03_00.json
│   │       ├── 2023-11-20T22_14_26.276-03_00.html
│   │       ├── 2023-11-20T22_14_26.276-03_00.json
│   │       ├── 2023-11-20T22_14_26.780-03_00.html
│   │       ├── 2023-11-20T22_14_26.780-03_00.json
│   │       ├── 2023-11-20T22_14_27.957-03_00.html
│   │       ├── 2023-11-20T22_14_27.957-03_00.json
│   │       ├── 2023-11-20T22_14_28.502-03_00.html
│   │       ├── 2023-11-20T22_14_28.502-03_00.json
│   │       ├── 2023-11-20T22_14_28.769-03_00.html
│   │       ├── 2023-11-20T22_14_28.769-03_00.json
│   │       ├── 2023-11-20T22_14_29.375-03_00.html
│   │       ├── 2023-11-20T22_14_29.375-03_00.json
│   │       ├── 2023-11-20T22_14_29.914-03_00.html
│   │       ├── 2023-11-20T22_14_29.914-03_00.json
│   │       ├── 2023-11-20T22_14_31.696-03_00.html
│   │       ├── 2023-11-20T22_14_31.696-03_00.json
│   │       ├── 2023-11-20T22_14_31.939-03_00.html
│   │       ├── 2023-11-20T22_14_31.939-03_00.json
│   │       ├── 2023-11-20T22_14_32.717-03_00.html
│   │       ├── 2023-11-20T22_14_32.717-03_00.json
│   │       ├── 2023-11-20T22_14_32.968-03_00.html
│   │       ├── 2023-11-20T22_14_32.968-03_00.json
│   │       ├── 2023-11-20T22_14_33.234-03_00.html
│   │       ├── 2023-11-20T22_14_33.234-03_00.json
│   │       ├── 2023-11-20T22_14_33.747-03_00.html
│   │       ├── 2023-11-20T22_14_33.747-03_00.json
│   │       ├── 2023-11-20T22_14_34.225-03_00.html
│   │       ├── 2023-11-20T22_14_34.225-03_00.json
│   │       ├── 2023-11-20T22_14_34.726-03_00.html
│   │       ├── 2023-11-20T22_14_34.726-03_00.json
│   │       ├── 2023-11-20T22_14_34.993-03_00.html
│   │       ├── 2023-11-20T22_14_34.993-03_00.json
│   │       ├── 2023-11-20T22_14_35.246-03_00.html
│   │       ├── 2023-11-20T22_14_35.246-03_00.json
│   │       ├── 2023-11-20T22_14_35.478-03_00.html
│   │       ├── 2023-11-20T22_14_35.478-03_00.json
│   │       ├── 2023-11-20T22_14_35.993-03_00.html
│   │       ├── 2023-11-20T22_14_35.993-03_00.json
│   │       ├── 2023-11-20T22_14_37.018-03_00.html
│   │       ├── 2023-11-20T22_14_37.018-03_00.json
│   │       ├── 2023-11-20T22_14_37.268-03_00.html
│   │       ├── 2023-11-20T22_14_37.268-03_00.json
│   │       ├── 2023-11-20T22_14_37.485-03_00.html
│   │       ├── 2023-11-20T22_14_37.485-03_00.json
│   │       ├── 2023-11-20T22_14_38.460-03_00.html
│   │       ├── 2023-11-20T22_14_38.460-03_00.json
│   │       ├── 2023-11-20T22_14_38.690-03_00.html
│   │       ├── 2023-11-20T22_14_38.690-03_00.json
│   │       ├── 2023-11-20T22_14_39.270-03_00.html
│   │       ├── 2023-11-20T22_14_39.270-03_00.json
│   │       ├── 2023-11-20T22_14_40.072-03_00.html
│   │       ├── 2023-11-20T22_14_40.072-03_00.json
│   │       ├── 2023-11-20T22_14_40.580-03_00.html
│   │       ├── 2023-11-20T22_14_40.580-03_00.json
│   │       ├── 2023-11-20T22_14_41.090-03_00.html
│   │       ├── 2023-11-20T22_14_41.090-03_00.json
│   │       ├── 2023-11-20T22_14_41.333-03_00.html
│   │       ├── 2023-11-20T22_14_41.333-03_00.json
│   │       ├── 2023-11-20T22_14_41.588-03_00.html
│   │       ├── 2023-11-20T22_14_41.588-03_00.json
│   │       ├── 2023-11-20T22_14_42.094-03_00.html
│   │       ├── 2023-11-20T22_14_42.094-03_00.json
│   │       ├── 2023-11-20T22_14_42.376-03_00.html
│   │       ├── 2023-11-20T22_14_42.376-03_00.json
│   │       ├── 2023-11-20T22_14_43.630-03_00.html
│   │       ├── 2023-11-20T22_14_43.630-03_00.json
│   │       ├── 2023-11-20T22_14_43.897-03_00.html
│   │       ├── 2023-11-20T22_14_43.897-03_00.json
│   │       ├── 2023-11-20T22_14_44.668-03_00.html
│   │       ├── 2023-11-20T22_14_44.668-03_00.json
│   │       ├── 2023-11-20T22_14_44.920-03_00.html
│   │       ├── 2023-11-20T22_14_44.920-03_00.json
│   │       ├── 2023-11-20T22_14_45.305-03_00.html
│   │       ├── 2023-11-20T22_14_45.305-03_00.json
│   │       ├── 2023-11-20T22_14_45.678-03_00.html
│   │       ├── 2023-11-20T22_14_45.678-03_00.json
│   │       ├── 2023-11-20T22_14_47.016-03_00.html
│   │       ├── 2023-11-20T22_14_47.016-03_00.json
│   │       ├── 2023-11-20T22_14_47.439-03_00.html
│   │       ├── 2023-11-20T22_14_47.439-03_00.json
│   │       ├── 2023-11-20T22_14_48.085-03_00.html
│   │       ├── 2023-11-20T22_14_48.085-03_00.json
│   │       ├── 2023-11-20T22_14_48.857-03_00.html
│   │       ├── 2023-11-20T22_14_48.857-03_00.json
│   │       ├── 2023-11-20T22_14_49.825-03_00.html
│   │       ├── 2023-11-20T22_14_49.825-03_00.json
│   │       ├── 2023-11-20T22_14_51.932-03_00.html
│   │       ├── 2023-11-20T22_14_51.932-03_00.json
│   │       ├── 2023-11-20T22_14_52.185-03_00.html
│   │       ├── 2023-11-20T22_14_52.185-03_00.json
│   │       ├── 2023-11-20T22_14_52.438-03_00.html
│   │       ├── 2023-11-20T22_14_52.438-03_00.json
│   │       ├── 2023-11-20T22_14_52.593-03_00.html
│   │       ├── 2023-11-20T22_14_52.593-03_00.json
│   │       ├── 2023-11-20T22_14_52.940-03_00.html
│   │       ├── 2023-11-20T22_14_52.940-03_00.json
│   │       ├── 2023-11-20T22_14_53.201-03_00.html
│   │       ├── 2023-11-20T22_14_53.201-03_00.json
│   │       ├── 2023-11-20T22_14_53.711-03_00.html
│   │       ├── 2023-11-20T22_14_53.711-03_00.json
│   │       ├── 2023-11-20T22_14_55.681-03_00.html
│   │       ├── 2023-11-20T22_14_55.681-03_00.json
│   │       ├── 2023-11-20T22_14_56.164-03_00.html
│   │       ├── 2023-11-20T22_14_56.164-03_00.json
│   │       ├── 2023-11-20T22_14_56.658-03_00.html
│   │       ├── 2023-11-20T22_14_56.658-03_00.json
│   │       ├── 2023-11-20T22_14_56.914-03_00.html
│   │       ├── 2023-11-20T22_14_56.914-03_00.json
│   │       ├── 2023-11-20T22_14_57.696-03_00.html
│   │       ├── 2023-11-20T22_14_57.696-03_00.json
│   │       ├── 2023-11-20T22_14_58.159-03_00.html
│   │       ├── 2023-11-20T22_14_58.159-03_00.json
│   │       ├── 2023-11-20T22_14_59.221-03_00.html
│   │       ├── 2023-11-20T22_14_59.221-03_00.json
│   │       ├── 2023-11-20T22_14_59.804-03_00.html
│   │       ├── 2023-11-20T22_14_59.804-03_00.json
│   │       ├── 2023-11-20T22_15_00.666-03_00.html
│   │       ├── 2023-11-20T22_15_00.666-03_00.json
│   │       ├── 2023-11-20T22_15_00.912-03_00.html
│   │       ├── 2023-11-20T22_15_00.912-03_00.json
│   │       ├── 2023-11-20T22_15_01.700-03_00.html
│   │       ├── 2023-11-20T22_15_01.700-03_00.json
│   │       ├── 2023-11-20T22_15_02.181-03_00.html
│   │       ├── 2023-11-20T22_15_02.181-03_00.json
│   │       ├── 2023-11-20T22_15_03.643-03_00.html
│   │       ├── 2023-11-20T22_15_03.643-03_00.json
│   │       ├── 2023-11-20T22_15_04.102-03_00.html
│   │       ├── 2023-11-20T22_15_04.102-03_00.json
│   │       ├── 2023-11-20T22_15_05.991-03_00.html
│   │       ├── 2023-11-20T22_15_05.991-03_00.json
│   │       ├── 2023-11-20T22_15_06.750-03_00.html
│   │       ├── 2023-11-20T22_15_06.750-03_00.json
│   │       ├── 2023-11-20T22_15_07.138-03_00.html
│   │       ├── 2023-11-20T22_15_07.138-03_00.json
│   │       ├── 2023-11-20T22_15_07.391-03_00.html
│   │       ├── 2023-11-20T22_15_07.391-03_00.json
│   │       ├── 2023-11-20T22_15_07.748-03_00.html
│   │       ├── 2023-11-20T22_15_07.748-03_00.json
│   │       ├── 2023-11-20T22_15_07.932-03_00.html
│   │       ├── 2023-11-20T22_15_07.932-03_00.json
│   │       ├── 2023-11-20T22_15_08.279-03_00.html
│   │       ├── 2023-11-20T22_15_08.279-03_00.json
│   │       ├── 2023-11-20T22_15_08.674-03_00.html
│   │       ├── 2023-11-20T22_15_08.674-03_00.json
│   │       ├── 2023-11-20T22_15_08.905-03_00.html
│   │       ├── 2023-11-20T22_15_08.905-03_00.json
│   │       ├── 2023-11-20T22_15_10.689-03_00.html
│   │       ├── 2023-11-20T22_15_10.689-03_00.json
│   │       ├── 2023-11-20T22_15_11.850-03_00.html
│   │       ├── 2023-11-20T22_15_11.850-03_00.json
│   │       ├── 2023-11-20T22_15_12.084-03_00.html
│   │       ├── 2023-11-20T22_15_12.084-03_00.json
│   │       ├── 2023-11-20T22_15_13.134-03_00.html
│   │       ├── 2023-11-20T22_15_13.134-03_00.json
│   │       ├── 2023-11-20T22_15_13.388-03_00.html
│   │       ├── 2023-11-20T22_15_13.388-03_00.json
│   │       ├── 2023-11-20T22_15_13.607-03_00.html
│   │       ├── 2023-11-20T22_15_13.607-03_00.json
│   │       ├── 2023-11-20T22_15_13.885-03_00.html
│   │       ├── 2023-11-20T22_15_13.885-03_00.json
│   │       ├── 2023-11-20T22_15_14.355-03_00.html
│   │       ├── 2023-11-20T22_15_14.355-03_00.json
│   │       ├── 2023-11-20T22_15_15.179-03_00.html
│   │       ├── 2023-11-20T22_15_15.179-03_00.json
│   │       ├── 2023-11-20T22_15_15.394-03_00.html
│   │       ├── 2023-11-20T22_15_15.394-03_00.json
│   │       ├── 2023-11-20T22_15_16.939-03_00.html
│   │       ├── 2023-11-20T22_15_16.939-03_00.json
│   │       ├── 2023-11-20T22_15_18.002-03_00.html
│   │       ├── 2023-11-20T22_15_18.002-03_00.json
│   │       ├── 2023-11-20T22_15_18.526-03_00.html
│   │       ├── 2023-11-20T22_15_18.526-03_00.json
│   │       ├── 2023-11-20T22_15_18.807-03_00.html
│   │       ├── 2023-11-20T22_15_18.807-03_00.json
│   │       ├── 2023-11-20T22_15_19.125-03_00.html
│   │       ├── 2023-11-20T22_15_19.125-03_00.json
│   │       ├── 2023-11-20T22_15_19.440-03_00.html
│   │       ├── 2023-11-20T22_15_19.440-03_00.json
│   │       ├── 2023-11-20T22_15_20.452-03_00.html
│   │       ├── 2023-11-20T22_15_20.452-03_00.json
│   │       ├── 2023-11-20T22_15_21.474-03_00.html
│   │       ├── 2023-11-20T22_15_21.474-03_00.json
│   │       ├── 2023-11-20T22_15_22.315-03_00.html
│   │       ├── 2023-11-20T22_15_22.315-03_00.json
│   │       ├── 2023-11-20T22_15_23.317-03_00.html
│   │       ├── 2023-11-20T22_15_23.317-03_00.json
│   │       ├── 2023-11-20T22_15_23.568-03_00.html
│   │       ├── 2023-11-20T22_15_23.568-03_00.json
│   │       ├── 2023-11-20T22_15_24.314-03_00.html
│   │       ├── 2023-11-20T22_15_24.314-03_00.json
│   │       ├── 2023-11-20T22_15_25.012-03_00.html
│   │       ├── 2023-11-20T22_15_25.012-03_00.json
│   │       ├── 2023-11-20T22_15_25.335-03_00.html
│   │       ├── 2023-11-20T22_15_25.335-03_00.json
│   │       ├── 2023-11-20T22_15_25.618-03_00.html
│   │       ├── 2023-11-20T22_15_25.618-03_00.json
│   │       ├── 2023-11-20T22_15_26.359-03_00.html
│   │       ├── 2023-11-20T22_15_26.359-03_00.json
│   │       ├── 2023-11-20T22_15_26.622-03_00.html
│   │       ├── 2023-11-20T22_15_26.622-03_00.json
│   │       ├── 2023-11-20T22_15_27.128-03_00.html
│   │       ├── 2023-11-20T22_15_27.128-03_00.json
│   │       ├── 2023-11-20T22_15_28.209-03_00.html
│   │       ├── 2023-11-20T22_15_28.209-03_00.json
│   │       ├── 2023-11-20T22_15_28.445-03_00.html
│   │       ├── 2023-11-20T22_15_28.445-03_00.json
│   │       ├── 2023-11-20T22_15_29.449-03_00.html
│   │       ├── 2023-11-20T22_15_29.449-03_00.json
│   │       ├── 2023-11-20T22_15_29.699-03_00.html
│   │       ├── 2023-11-20T22_15_29.699-03_00.json
│   │       ├── 2023-11-20T22_15_29.964-03_00.html
│   │       ├── 2023-11-20T22_15_29.964-03_00.json
│   │       ├── 2023-11-20T22_15_30.220-03_00.html
│   │       ├── 2023-11-20T22_15_30.220-03_00.json
│   │       ├── 2023-11-20T22_15_31.390-03_00.html
│   │       ├── 2023-11-20T22_15_31.390-03_00.json
│   │       ├── 2023-11-20T22_15_32.565-03_00.html
│   │       ├── 2023-11-20T22_15_32.565-03_00.json
│   │       ├── 2023-11-20T22_15_33.064-03_00.html
│   │       ├── 2023-11-20T22_15_33.064-03_00.json
│   │       ├── 2023-11-20T22_15_33.328-03_00.html
│   │       ├── 2023-11-20T22_15_33.328-03_00.json
│   │       ├── 2023-11-20T22_15_33.560-03_00.html
│   │       ├── 2023-11-20T22_15_33.560-03_00.json
│   │       ├── 2023-11-20T22_15_34.401-03_00.html
│   │       ├── 2023-11-20T22_15_34.401-03_00.json
│   │       ├── 2023-11-20T22_15_34.922-03_00.html
│   │       ├── 2023-11-20T22_15_34.922-03_00.json
│   │       ├── 2023-11-20T22_15_35.166-03_00.html
│   │       ├── 2023-11-20T22_15_35.166-03_00.json
│   │       ├── 2023-11-20T22_15_35.511-03_00.html
│   │       ├── 2023-11-20T22_15_35.511-03_00.json
│   │       ├── 2023-11-20T22_15_36.245-03_00.html
│   │       ├── 2023-11-20T22_15_36.245-03_00.json
│   │       ├── 2023-11-20T22_15_36.501-03_00.html
│   │       ├── 2023-11-20T22_15_36.501-03_00.json
│   │       ├── 2023-11-20T22_15_37.535-03_00.html
│   │       ├── 2023-11-20T22_15_37.535-03_00.json
│   │       ├── 2023-11-20T22_15_37.832-03_00.html
│   │       ├── 2023-11-20T22_15_37.832-03_00.json
│   │       ├── 2023-11-20T22_15_39.103-03_00.html
│   │       ├── 2023-11-20T22_15_39.103-03_00.json
│   │       ├── 2023-11-20T22_15_40.098-03_00.html
│   │       ├── 2023-11-20T22_15_40.098-03_00.json
│   │       ├── 2023-11-20T22_15_40.591-03_00.html
│   │       ├── 2023-11-20T22_15_40.591-03_00.json
│   │       ├── 2023-11-20T22_15_40.869-03_00.html
│   │       ├── 2023-11-20T22_15_40.869-03_00.json
│   │       ├── 2023-11-20T22_15_41.900-03_00.html
│   │       ├── 2023-11-20T22_15_41.900-03_00.json
│   │       ├── 2023-11-20T22_15_42.146-03_00.html
│   │       ├── 2023-11-20T22_15_42.146-03_00.json
│   │       ├── 2023-11-20T22_15_42.381-03_00.html
│   │       ├── 2023-11-20T22_15_42.381-03_00.json
│   │       ├── 2023-11-20T22_15_42.932-03_00.html
│   │       ├── 2023-11-20T22_15_42.932-03_00.json
│   │       ├── 2023-11-20T22_15_43.978-03_00.html
│   │       ├── 2023-11-20T22_15_43.978-03_00.json
│   │       ├── 2023-11-20T22_15_44.242-03_00.html
│   │       ├── 2023-11-20T22_15_44.242-03_00.json
│   │       ├── 2023-11-20T22_15_46.359-03_00.html
│   │       ├── 2023-11-20T22_15_46.359-03_00.json
│   │       ├── 2023-11-20T22_15_46.883-03_00.html
│   │       ├── 2023-11-20T22_15_46.883-03_00.json
│   │       ├── 2023-11-20T22_15_47.636-03_00.html
│   │       ├── 2023-11-20T22_15_47.636-03_00.json
│   │       ├── 2023-11-20T22_15_48.145-03_00.html
│   │       ├── 2023-11-20T22_15_48.145-03_00.json
│   │       ├── 2023-11-20T22_15_48.415-03_00.html
│   │       ├── 2023-11-20T22_15_48.415-03_00.json
│   │       ├── 2023-11-20T22_15_49.180-03_00.html
│   │       ├── 2023-11-20T22_15_49.180-03_00.json
│   │       ├── 2023-11-20T22_15_49.425-03_00.html
│   │       ├── 2023-11-20T22_15_49.425-03_00.json
│   │       ├── 2023-11-20T22_15_49.663-03_00.html
│   │       ├── 2023-11-20T22_15_49.663-03_00.json
│   │       ├── 2023-11-20T22_15_50.982-03_00.html
│   │       ├── 2023-11-20T22_15_50.982-03_00.json
│   │       ├── 2023-11-20T22_15_52.511-03_00.html
│   │       ├── 2023-11-20T22_15_52.511-03_00.json
│   │       ├── 2023-11-20T22_15_53.911-03_00.html
│   │       ├── 2023-11-20T22_15_53.911-03_00.json
│   │       ├── 2023-11-20T22_15_56.484-03_00.html
│   │       ├── 2023-11-20T22_15_56.484-03_00.json
│   │       ├── 2023-11-20T22_15_56.744-03_00.html
│   │       ├── 2023-11-20T22_15_56.744-03_00.json
│   │       ├── 2023-11-20T22_15_56.968-03_00.html
│   │       ├── 2023-11-20T22_15_56.968-03_00.json
│   │       ├── 2023-11-20T22_15_57.263-03_00.html
│   │       ├── 2023-11-20T22_15_57.263-03_00.json
│   │       ├── 2023-11-20T22_15_57.533-03_00.html
│   │       ├── 2023-11-20T22_15_57.533-03_00.json
│   │       ├── 2023-11-20T22_15_58.015-03_00.html
│   │       ├── 2023-11-20T22_15_58.015-03_00.json
│   │       ├── 2023-11-20T22_15_58.305-03_00.html
│   │       ├── 2023-11-20T22_15_58.305-03_00.json
│   │       ├── 2023-11-20T22_15_58.822-03_00.html
│   │       ├── 2023-11-20T22_15_58.822-03_00.json
│   │       ├── 2023-11-20T22_15_59.356-03_00.html
│   │       ├── 2023-11-20T22_15_59.356-03_00.json
│   │       ├── 2023-11-20T22_15_59.663-03_00.html
│   │       ├── 2023-11-20T22_15_59.663-03_00.json
│   │       ├── 2023-11-20T22_16_00.024-03_00.html
│   │       ├── 2023-11-20T22_16_00.024-03_00.json
│   │       ├── 2023-11-20T22_16_00.273-03_00.html
│   │       ├── 2023-11-20T22_16_00.273-03_00.json
│   │       ├── 2023-11-20T22_16_01.528-03_00.html
│   │       ├── 2023-11-20T22_16_01.528-03_00.json
│   │       ├── 2023-11-20T22_16_02.949-03_00.html
│   │       ├── 2023-11-20T22_16_02.949-03_00.json
│   │       ├── 2023-11-20T22_16_05.625-03_00.html
│   │       ├── 2023-11-20T22_16_05.625-03_00.json
│   │       ├── 2023-11-20T22_16_07.145-03_00.html
│   │       ├── 2023-11-20T22_16_07.145-03_00.json
│   │       ├── 2023-11-20T22_16_07.665-03_00.html
│   │       ├── 2023-11-20T22_16_07.665-03_00.json
│   │       ├── 2023-11-20T22_16_08.690-03_00.html
│   │       ├── 2023-11-20T22_16_08.690-03_00.json
│   │       ├── 2023-11-20T22_16_09.233-03_00.html
│   │       ├── 2023-11-20T22_16_09.233-03_00.json
│   │       ├── 2023-11-20T22_16_09.999-03_00.html
│   │       ├── 2023-11-20T22_16_09.999-03_00.json
│   │       ├── 2023-11-20T22_16_10.268-03_00.html
│   │       ├── 2023-11-20T22_16_10.268-03_00.json
│   │       ├── 2023-11-20T22_16_11.315-03_00.html
│   │       ├── 2023-11-20T22_16_11.315-03_00.json
│   │       ├── 2023-11-20T22_16_12.095-03_00.html
│   │       ├── 2023-11-20T22_16_12.095-03_00.json
│   │       ├── 2023-11-20T22_16_13.153-03_00.html
│   │       ├── 2023-11-20T22_16_13.153-03_00.json
│   │       ├── 2023-11-20T22_16_13.421-03_00.html
│   │       ├── 2023-11-20T22_16_13.421-03_00.json
│   │       ├── 2023-11-20T22_16_14.155-03_00.html
│   │       ├── 2023-11-20T22_16_14.155-03_00.json
│   │       ├── 2023-11-20T22_16_14.685-03_00.html
│   │       ├── 2023-11-20T22_16_14.685-03_00.json
│   │       ├── 2023-11-20T22_16_14.985-03_00.html
│   │       ├── 2023-11-20T22_16_14.985-03_00.json
│   │       ├── 2023-11-20T22_16_15.314-03_00.html
│   │       ├── 2023-11-20T22_16_15.314-03_00.json
│   │       ├── 2023-11-20T22_16_15.849-03_00.html
│   │       ├── 2023-11-20T22_16_15.849-03_00.json
│   │       ├── 2023-11-20T22_16_16.405-03_00.html
│   │       ├── 2023-11-20T22_16_16.405-03_00.json
│   │       ├── 2023-11-20T22_16_16.658-03_00.html
│   │       ├── 2023-11-20T22_16_16.658-03_00.json
│   │       ├── 2023-11-20T22_16_16.935-03_00.html
│   │       ├── 2023-11-20T22_16_16.935-03_00.json
│   │       ├── 2023-11-20T22_16_17.190-03_00.html
│   │       ├── 2023-11-20T22_16_17.190-03_00.json
│   │       ├── 2023-11-20T22_16_17.720-03_00.html
│   │       ├── 2023-11-20T22_16_17.720-03_00.json
│   │       ├── 2023-11-20T22_16_17.974-03_00.html
│   │       ├── 2023-11-20T22_16_17.974-03_00.json
│   │       ├── 2023-11-20T22_16_19.000-03_00.html
│   │       ├── 2023-11-20T22_16_19.000-03_00.json
│   │       ├── 2023-11-20T22_16_19.523-03_00.html
│   │       ├── 2023-11-20T22_16_19.523-03_00.json
│   │       ├── 2023-11-20T22_16_20.144-03_00.html
│   │       ├── 2023-11-20T22_16_20.144-03_00.json
│   │       ├── 2023-11-20T22_16_20.937-03_00.html
│   │       ├── 2023-11-20T22_16_20.937-03_00.json
│   │       ├── 2023-11-20T22_16_21.208-03_00.html
│   │       ├── 2023-11-20T22_16_21.208-03_00.json
│   │       ├── 2023-11-20T22_16_21.492-03_00.html
│   │       ├── 2023-11-20T22_16_21.492-03_00.json
│   │       ├── 2023-11-20T22_16_21.819-03_00.html
│   │       ├── 2023-11-20T22_16_21.819-03_00.json
│   │       ├── 2023-11-20T22_16_22.348-03_00.html
│   │       ├── 2023-11-20T22_16_22.348-03_00.json
│   │       ├── 2023-11-20T22_16_23.510-03_00.html
│   │       ├── 2023-11-20T22_16_23.510-03_00.json
│   │       ├── 2023-11-20T22_16_23.797-03_00.html
│   │       ├── 2023-11-20T22_16_23.797-03_00.json
│   │       ├── 2023-11-20T22_16_24.476-03_00.html
│   │       ├── 2023-11-20T22_16_24.476-03_00.json
│   │       ├── 2023-11-20T22_16_25.017-03_00.html
│   │       ├── 2023-11-20T22_16_25.017-03_00.json
│   │       ├── 2023-11-20T22_16_25.560-03_00.html
│   │       ├── 2023-11-20T22_16_25.560-03_00.json
│   │       ├── 2023-11-20T22_16_26.238-03_00.html
│   │       ├── 2023-11-20T22_16_26.238-03_00.json
│   │       ├── 2023-11-20T22_16_26.770-03_00.html
│   │       ├── 2023-11-20T22_16_26.770-03_00.json
│   │       ├── 2023-11-20T22_16_27.043-03_00.html
│   │       ├── 2023-11-20T22_16_27.043-03_00.json
│   │       ├── 2023-11-20T22_16_27.572-03_00.html
│   │       ├── 2023-11-20T22_16_27.572-03_00.json
│   │       ├── 2023-11-20T22_16_28.154-03_00.html
│   │       ├── 2023-11-20T22_16_28.154-03_00.json
│   │       ├── 2023-11-20T22_16_28.413-03_00.html
│   │       ├── 2023-11-20T22_16_28.413-03_00.json
│   │       ├── 2023-11-20T22_16_28.666-03_00.html
│   │       ├── 2023-11-20T22_16_28.666-03_00.json
│   │       ├── 2023-11-20T22_16_29.265-03_00.html
│   │       ├── 2023-11-20T22_16_29.265-03_00.json
│   │       ├── 2023-11-20T22_16_29.528-03_00.html
│   │       ├── 2023-11-20T22_16_29.528-03_00.json
│   │       ├── 2023-11-20T22_16_29.798-03_00.html
│   │       ├── 2023-11-20T22_16_29.798-03_00.json
│   │       ├── 2023-11-20T22_16_31.125-03_00.html
│   │       ├── 2023-11-20T22_16_31.125-03_00.json
│   │       ├── 2023-11-20T22_16_31.901-03_00.html
│   │       ├── 2023-11-20T22_16_31.901-03_00.json
│   │       ├── 2023-11-20T22_16_32.169-03_00.html
│   │       ├── 2023-11-20T22_16_32.169-03_00.json
│   │       ├── 2023-11-20T22_16_33.227-03_00.html
│   │       ├── 2023-11-20T22_16_33.227-03_00.json
│   │       ├── 2023-11-20T22_16_33.739-03_00.html
│   │       ├── 2023-11-20T22_16_33.739-03_00.json
│   │       ├── 2023-11-20T22_16_34.657-03_00.html
│   │       ├── 2023-11-20T22_16_34.657-03_00.json
│   │       ├── 2023-11-20T22_16_35.280-03_00.html
│   │       ├── 2023-11-20T22_16_35.280-03_00.json
│   │       ├── 2023-11-20T22_16_35.534-03_00.html
│   │       ├── 2023-11-20T22_16_35.534-03_00.json
│   │       ├── 2023-11-20T22_16_35.780-03_00.html
│   │       ├── 2023-11-20T22_16_35.780-03_00.json
│   │       ├── 2023-11-20T22_16_36.562-03_00.html
│   │       ├── 2023-11-20T22_16_36.562-03_00.json
│   │       ├── 2023-11-20T22_16_36.809-03_00.html
│   │       ├── 2023-11-20T22_16_36.809-03_00.json
│   │       ├── 2023-11-20T22_16_37.164-03_00.html
│   │       ├── 2023-11-20T22_16_37.164-03_00.json
│   │       ├── 2023-11-20T22_16_38.018-03_00.html
│   │       ├── 2023-11-20T22_16_38.018-03_00.json
│   │       ├── 2023-11-20T22_16_38.291-03_00.html
│   │       ├── 2023-11-20T22_16_38.291-03_00.json
│   │       ├── 2023-11-20T22_16_38.575-03_00.html
│   │       ├── 2023-11-20T22_16_38.575-03_00.json
│   │       ├── 2023-11-20T22_16_38.812-03_00.html
│   │       ├── 2023-11-20T22_16_38.812-03_00.json
│   │       ├── 2023-11-20T22_16_39.830-03_00.html
│   │       ├── 2023-11-20T22_16_39.830-03_00.json
│   │       ├── 2023-11-20T22_16_40.176-03_00.html
│   │       ├── 2023-11-20T22_16_40.176-03_00.json
│   │       ├── 2023-11-20T22_16_40.439-03_00.html
│   │       ├── 2023-11-20T22_16_40.439-03_00.json
│   │       ├── 2023-11-20T22_16_40.590-03_00.html
│   │       ├── 2023-11-20T22_16_40.590-03_00.json
│   │       ├── 2023-11-20T22_16_41.471-03_00.html
│   │       ├── 2023-11-20T22_16_41.471-03_00.json
│   │       ├── 2023-11-20T22_16_41.623-03_00.html
│   │       ├── 2023-11-20T22_16_41.623-03_00.json
│   │       ├── 2023-11-20T22_16_41.987-03_00.html
│   │       ├── 2023-11-20T22_16_41.987-03_00.json
│   │       ├── 2023-11-20T22_16_44.010-03_00.html
│   │       ├── 2023-11-20T22_16_44.010-03_00.json
│   │       ├── 2023-11-20T22_16_44.281-03_00.html
│   │       ├── 2023-11-20T22_16_44.281-03_00.json
│   │       ├── 2023-11-20T22_16_44.791-03_00.html
│   │       ├── 2023-11-20T22_16_44.791-03_00.json
│   │       ├── 2023-11-20T22_16_45.033-03_00.html
│   │       ├── 2023-11-20T22_16_45.033-03_00.json
│   │       ├── 2023-11-20T22_16_45.534-03_00.html
│   │       ├── 2023-11-20T22_16_45.534-03_00.json
│   │       ├── 2023-11-20T22_16_46.304-03_00.html
│   │       ├── 2023-11-20T22_16_46.304-03_00.json
│   │       ├── 2023-11-20T22_16_48.112-03_00.html
│   │       ├── 2023-11-20T22_16_48.112-03_00.json
│   │       ├── 2023-11-20T22_16_48.700-03_00.html
│   │       ├── 2023-11-20T22_16_48.700-03_00.json
│   │       ├── 2023-11-20T22_16_48.983-03_00.html
│   │       ├── 2023-11-20T22_16_48.983-03_00.json
│   │       ├── 2023-11-20T22_16_50.337-03_00.html
│   │       ├── 2023-11-20T22_16_50.337-03_00.json
│   │       ├── 2023-11-20T22_16_51.143-03_00.html
│   │       ├── 2023-11-20T22_16_51.143-03_00.json
│   │       ├── 2023-11-20T22_16_51.644-03_00.html
│   │       ├── 2023-11-20T22_16_51.644-03_00.json
│   │       ├── 2023-11-20T22_16_53.154-03_00.html
│   │       ├── 2023-11-20T22_16_53.154-03_00.json
│   │       ├── 2023-11-20T22_16_53.411-03_00.html
│   │       ├── 2023-11-20T22_16_53.411-03_00.json
│   │       ├── 2023-11-20T22_16_53.918-03_00.html
│   │       ├── 2023-11-20T22_16_53.918-03_00.json
│   │       ├── 2023-11-20T22_16_54.686-03_00.html
│   │       ├── 2023-11-20T22_16_54.686-03_00.json
│   │       ├── 2023-11-20T22_16_54.832-03_00.html
│   │       ├── 2023-11-20T22_16_54.832-03_00.json
│   │       ├── 2023-11-20T22_16_55.448-03_00.html
│   │       ├── 2023-11-20T22_16_55.448-03_00.json
│   │       ├── 2023-11-20T22_16_55.963-03_00.html
│   │       ├── 2023-11-20T22_16_55.963-03_00.json
│   │       ├── 2023-11-20T22_16_56.457-03_00.html
│   │       ├── 2023-11-20T22_16_56.457-03_00.json
│   │       ├── 2023-11-20T22_16_56.706-03_00.html
│   │       ├── 2023-11-20T22_16_56.706-03_00.json
│   │       ├── 2023-11-20T22_16_56.965-03_00.html
│   │       ├── 2023-11-20T22_16_56.965-03_00.json
│   │       ├── 2023-11-20T22_16_57.456-03_00.html
│   │       ├── 2023-11-20T22_16_57.456-03_00.json
│   │       ├── 2023-11-20T22_16_57.962-03_00.html
│   │       ├── 2023-11-20T22_16_57.962-03_00.json
│   │       ├── 2023-11-20T22_16_58.117-03_00.html
│   │       ├── 2023-11-20T22_16_58.117-03_00.json
│   │       ├── 2023-11-20T22_16_58.448-03_00.html
│   │       ├── 2023-11-20T22_16_58.448-03_00.json
│   │       ├── 2023-11-20T22_16_58.953-03_00.html
│   │       ├── 2023-11-20T22_16_58.953-03_00.json
│   │       ├── 2023-11-20T22_16_59.302-03_00.html
│   │       ├── 2023-11-20T22_16_59.302-03_00.json
│   │       ├── 2023-11-20T22_16_59.810-03_00.html
│   │       ├── 2023-11-20T22_16_59.810-03_00.json
│   │       ├── 2023-11-20T22_17_00.051-03_00.html
│   │       ├── 2023-11-20T22_17_00.051-03_00.json
│   │       ├── 2023-11-20T22_17_00.319-03_00.html
│   │       ├── 2023-11-20T22_17_00.319-03_00.json
│   │       ├── 2023-11-20T22_17_00.563-03_00.html
│   │       ├── 2023-11-20T22_17_00.563-03_00.json
│   │       ├── 2023-11-20T22_17_01.100-03_00.html
│   │       ├── 2023-11-20T22_17_01.100-03_00.json
│   │       ├── 2023-11-20T22_17_01.363-03_00.html
│   │       ├── 2023-11-20T22_17_01.363-03_00.json
│   │       ├── 2023-11-20T22_17_02.474-03_00.html
│   │       ├── 2023-11-20T22_17_02.474-03_00.json
│   │       ├── 2023-11-20T22_17_03.379-03_00.html
│   │       ├── 2023-11-20T22_17_03.379-03_00.json
│   │       ├── 2023-11-20T22_17_03.883-03_00.html
│   │       ├── 2023-11-20T22_17_03.883-03_00.json
│   │       ├── 2023-11-20T22_17_04.371-03_00.html
│   │       ├── 2023-11-20T22_17_04.371-03_00.json
│   │       ├── 2023-11-20T22_17_04.615-03_00.html
│   │       ├── 2023-11-20T22_17_04.615-03_00.json
│   │       ├── 2023-11-20T22_17_04.857-03_00.html
│   │       ├── 2023-11-20T22_17_04.857-03_00.json
│   │       ├── 2023-11-20T22_17_05.876-03_00.html
│   │       ├── 2023-11-20T22_17_05.876-03_00.json
│   │       ├── 2023-11-20T22_17_06.121-03_00.html
│   │       ├── 2023-11-20T22_17_06.121-03_00.json
│   │       ├── 2023-11-20T22_17_07.037-03_00.html
│   │       ├── 2023-11-20T22_17_07.037-03_00.json
│   │       ├── 2023-11-20T22_17_07.283-03_00.html
│   │       ├── 2023-11-20T22_17_07.283-03_00.json
│   │       ├── 2023-11-20T22_17_08.537-03_00.html
│   │       ├── 2023-11-20T22_17_08.537-03_00.json
│   │       ├── 2023-11-20T22_17_10.100-03_00.html
│   │       ├── 2023-11-20T22_17_10.100-03_00.json
│   │       ├── 2023-11-20T22_17_10.362-03_00.html
│   │       ├── 2023-11-20T22_17_10.362-03_00.json
│   │       ├── 2023-11-20T22_17_10.601-03_00.html
│   │       ├── 2023-11-20T22_17_10.601-03_00.json
│   │       ├── 2023-11-20T22_17_11.876-03_00.html
│   │       ├── 2023-11-20T22_17_11.876-03_00.json
│   │       ├── 2023-11-20T22_17_13.744-03_00.html
│   │       ├── 2023-11-20T22_17_13.744-03_00.json
│   │       ├── 2023-11-20T22_17_13.986-03_00.html
│   │       ├── 2023-11-20T22_17_13.986-03_00.json
│   │       ├── 2023-11-20T22_17_14.759-03_00.html
│   │       ├── 2023-11-20T22_17_14.759-03_00.json
│   │       ├── 2023-11-20T22_17_16.194-03_00.html
│   │       ├── 2023-11-20T22_17_16.194-03_00.json
│   │       ├── 2023-11-20T22_17_16.461-03_00.html
│   │       ├── 2023-11-20T22_17_16.461-03_00.json
│   │       ├── 2023-11-20T22_17_16.704-03_00.html
│   │       ├── 2023-11-20T22_17_16.704-03_00.json
│   │       ├── 2023-11-20T22_17_18.525-03_00.html
│   │       ├── 2023-11-20T22_17_18.525-03_00.json
│   │       ├── 2023-11-20T22_17_19.612-03_00.html
│   │       ├── 2023-11-20T22_17_19.612-03_00.json
│   │       ├── 2023-11-20T22_17_20.154-03_00.html
│   │       ├── 2023-11-20T22_17_20.154-03_00.json
│   │       ├── 2023-11-20T22_17_20.931-03_00.html
│   │       ├── 2023-11-20T22_17_20.931-03_00.json
│   │       ├── 2023-11-20T22_17_21.186-03_00.html
│   │       ├── 2023-11-20T22_17_21.186-03_00.json
│   │       ├── 2023-11-20T22_17_22.290-03_00.html
│   │       ├── 2023-11-20T22_17_22.290-03_00.json
│   │       ├── 2023-11-20T22_17_22.530-03_00.html
│   │       ├── 2023-11-20T22_17_22.530-03_00.json
│   │       ├── 2023-11-20T22_17_23.677-03_00.html
│   │       ├── 2023-11-20T22_17_23.677-03_00.json
│   │       ├── 2023-11-20T22_17_24.028-03_00.html
│   │       ├── 2023-11-20T22_17_24.028-03_00.json
│   │       ├── 2023-11-20T22_17_24.391-03_00.html
│   │       ├── 2023-11-20T22_17_24.391-03_00.json
│   │       ├── 2023-11-20T22_17_24.621-03_00.html
│   │       ├── 2023-11-20T22_17_24.621-03_00.json
│   │       ├── 2023-11-20T22_17_25.223-03_00.html
│   │       ├── 2023-11-20T22_17_25.223-03_00.json
│   │       ├── 2023-11-20T22_17_25.491-03_00.html
│   │       ├── 2023-11-20T22_17_25.491-03_00.json
│   │       ├── 2023-11-20T22_17_25.769-03_00.html
│   │       ├── 2023-11-20T22_17_25.769-03_00.json
│   │       ├── 2023-11-20T22_17_26.291-03_00.html
│   │       ├── 2023-11-20T22_17_26.291-03_00.json
│   │       ├── 2023-11-20T22_17_26.547-03_00.html
│   │       ├── 2023-11-20T22_17_26.547-03_00.json
│   │       ├── 2023-11-20T22_17_26.788-03_00.html
│   │       ├── 2023-11-20T22_17_26.788-03_00.json
│   │       ├── 2023-11-20T22_17_27.176-03_00.html
│   │       ├── 2023-11-20T22_17_27.176-03_00.json
│   │       ├── 2023-11-20T22_17_27.537-03_00.html
│   │       ├── 2023-11-20T22_17_27.537-03_00.json
│   │       ├── 2023-11-20T22_17_28.289-03_00.html
│   │       ├── 2023-11-20T22_17_28.289-03_00.json
│   │       ├── 2023-11-20T22_17_28.519-03_00.html
│   │       ├── 2023-11-20T22_17_28.519-03_00.json
│   │       ├── 2023-11-20T22_17_29.090-03_00.html
│   │       ├── 2023-11-20T22_17_29.090-03_00.json
│   │       ├── 2023-11-20T22_17_29.321-03_00.html
│   │       ├── 2023-11-20T22_17_29.321-03_00.json
│   │       ├── 2023-11-20T22_17_29.473-03_00.html
│   │       ├── 2023-11-20T22_17_29.473-03_00.json
│   │       ├── 2023-11-20T22_17_30.348-03_00.html
│   │       ├── 2023-11-20T22_17_30.348-03_00.json
│   │       ├── 2023-11-20T22_17_31.118-03_00.html
│   │       ├── 2023-11-20T22_17_31.118-03_00.json
│   │       ├── 2023-11-20T22_17_31.364-03_00.html
│   │       ├── 2023-11-20T22_17_31.364-03_00.json
│   │       ├── 2023-11-20T22_17_31.634-03_00.html
│   │       ├── 2023-11-20T22_17_31.634-03_00.json
│   │       ├── 2023-11-20T22_17_33.863-03_00.html
│   │       ├── 2023-11-20T22_17_33.863-03_00.json
│   │       ├── 2023-11-20T22_17_34.371-03_00.html
│   │       ├── 2023-11-20T22_17_34.371-03_00.json
│   │       ├── 2023-11-20T22_17_34.628-03_00.html
│   │       ├── 2023-11-20T22_17_34.628-03_00.json
│   │       ├── 2023-11-20T22_17_35.641-03_00.html
│   │       ├── 2023-11-20T22_17_35.641-03_00.json
│   │       ├── 2023-11-20T22_17_35.873-03_00.html
│   │       ├── 2023-11-20T22_17_35.873-03_00.json
│   │       ├── 2023-11-20T22_17_36.360-03_00.html
│   │       ├── 2023-11-20T22_17_36.360-03_00.json
│   │       ├── 2023-11-20T22_17_36.879-03_00.html
│   │       ├── 2023-11-20T22_17_36.879-03_00.json
│   │       ├── 2023-11-20T22_17_37.035-03_00.html
│   │       ├── 2023-11-20T22_17_37.035-03_00.json
│   │       ├── 2023-11-20T22_17_38.001-03_00.html
│   │       ├── 2023-11-20T22_17_38.001-03_00.json
│   │       ├── 2023-11-20T22_17_39.005-03_00.html
│   │       ├── 2023-11-20T22_17_39.005-03_00.json
│   │       ├── 2023-11-20T22_17_39.263-03_00.html
│   │       ├── 2023-11-20T22_17_39.263-03_00.json
│   │       ├── 2023-11-20T22_17_39.542-03_00.html
│   │       ├── 2023-11-20T22_17_39.542-03_00.json
│   │       ├── 2023-11-20T22_17_40.054-03_00.html
│   │       ├── 2023-11-20T22_17_40.054-03_00.json
│   │       ├── 2023-11-20T22_17_40.273-03_00.html
│   │       ├── 2023-11-20T22_17_40.273-03_00.json
│   │       ├── 2023-11-20T22_17_41.023-03_00.html
│   │       ├── 2023-11-20T22_17_41.023-03_00.json
│   │       ├── 2023-11-20T22_17_41.618-03_00.html
│   │       ├── 2023-11-20T22_17_41.618-03_00.json
│   │       ├── 2023-11-20T22_17_41.950-03_00.html
│   │       ├── 2023-11-20T22_17_41.950-03_00.json
│   │       ├── 2023-11-20T22_17_42.094-03_00.html
│   │       ├── 2023-11-20T22_17_42.094-03_00.json
│   │       ├── 2023-11-20T22_17_42.950-03_00.html
│   │       ├── 2023-11-20T22_17_42.950-03_00.json
│   │       ├── 2023-11-20T22_17_43.932-03_00.html
│   │       ├── 2023-11-20T22_17_43.932-03_00.json
│   │       ├── 2023-11-20T22_17_45.236-03_00.html
│   │       ├── 2023-11-20T22_17_45.236-03_00.json
│   │       ├── 2023-11-20T22_17_45.489-03_00.html
│   │       ├── 2023-11-20T22_17_45.489-03_00.json
│   │       ├── 2023-11-20T22_17_45.971-03_00.html
│   │       ├── 2023-11-20T22_17_45.971-03_00.json
│   │       ├── 2023-11-20T22_17_47.419-03_00.html
│   │       ├── 2023-11-20T22_17_47.419-03_00.json
│   │       ├── 2023-11-20T22_17_48.197-03_00.html
│   │       ├── 2023-11-20T22_17_48.197-03_00.json
│   │       ├── 2023-11-20T22_17_48.816-03_00.html
│   │       ├── 2023-11-20T22_17_48.816-03_00.json
│   │       ├── 2023-11-20T22_17_49.168-03_00.html
│   │       ├── 2023-11-20T22_17_49.168-03_00.json
│   │       ├── 2023-11-20T22_17_49.417-03_00.html
│   │       ├── 2023-11-20T22_17_49.417-03_00.json
│   │       ├── 2023-11-20T22_17_49.787-03_00.html
│   │       ├── 2023-11-20T22_17_49.787-03_00.json
│   │       ├── 2023-11-20T22_17_50.084-03_00.html
│   │       ├── 2023-11-20T22_17_50.084-03_00.json
│   │       ├── 2023-11-20T22_17_51.887-03_00.html
│   │       ├── 2023-11-20T22_17_51.887-03_00.json
│   │       ├── 2023-11-20T22_17_53.155-03_00.html
│   │       ├── 2023-11-20T22_17_53.155-03_00.json
│   │       ├── 2023-11-20T22_17_53.686-03_00.html
│   │       ├── 2023-11-20T22_17_53.686-03_00.json
│   │       ├── 2023-11-20T22_17_54.005-03_00.html
│   │       ├── 2023-11-20T22_17_54.005-03_00.json
│   │       ├── 2023-11-20T22_17_55.345-03_00.html
│   │       ├── 2023-11-20T22_17_55.345-03_00.json
│   │       ├── 2023-11-20T22_17_55.934-03_00.html
│   │       ├── 2023-11-20T22_17_55.934-03_00.json
│   │       ├── 2023-11-20T22_17_56.477-03_00.html
│   │       ├── 2023-11-20T22_17_56.477-03_00.json
│   │       ├── 2023-11-20T22_17_56.872-03_00.html
│   │       ├── 2023-11-20T22_17_56.872-03_00.json
│   │       ├── 2023-11-20T22_17_57.618-03_00.html
│   │       ├── 2023-11-20T22_17_57.618-03_00.json
│   │       ├── 2023-11-20T22_17_57.943-03_00.html
│   │       ├── 2023-11-20T22_17_57.943-03_00.json
│   │       ├── 2023-11-20T22_17_58.436-03_00.html
│   │       ├── 2023-11-20T22_17_58.436-03_00.json
│   │       ├── 2023-11-20T22_17_58.999-03_00.html
│   │       ├── 2023-11-20T22_17_58.999-03_00.json
│   │       ├── 2023-11-20T22_17_59.236-03_00.html
│   │       ├── 2023-11-20T22_17_59.236-03_00.json
│   │       ├── 2023-11-20T22_17_59.934-03_00.html
│   │       ├── 2023-11-20T22_17_59.934-03_00.json
│   │       ├── 2023-11-20T22_18_02.639-03_00.html
│   │       ├── 2023-11-20T22_18_02.639-03_00.json
│   │       ├── 2023-11-20T22_18_02.953-03_00.html
│   │       ├── 2023-11-20T22_18_02.953-03_00.json
│   │       ├── 2023-11-20T22_18_03.107-03_00.html
│   │       ├── 2023-11-20T22_18_03.107-03_00.json
│   │       ├── 2023-11-20T22_18_03.768-03_00.html
│   │       ├── 2023-11-20T22_18_03.768-03_00.json
│   │       ├── 2023-11-20T22_18_04.028-03_00.html
│   │       ├── 2023-11-20T22_18_04.028-03_00.json
│   │       ├── 2023-11-20T22_18_04.421-03_00.html
│   │       ├── 2023-11-20T22_18_04.421-03_00.json
│   │       ├── 2023-11-20T22_18_04.552-03_00.html
│   │       ├── 2023-11-20T22_18_04.552-03_00.json
│   │       ├── 2023-11-20T22_18_04.960-03_00.html
│   │       ├── 2023-11-20T22_18_04.960-03_00.json
│   │       ├── 2023-11-20T22_18_05.498-03_00.html
│   │       ├── 2023-11-20T22_18_05.498-03_00.json
│   │       ├── 2023-11-20T22_18_06.544-03_00.html
│   │       ├── 2023-11-20T22_18_06.544-03_00.json
│   │       ├── 2023-11-20T22_18_06.807-03_00.html
│   │       ├── 2023-11-20T22_18_06.807-03_00.json
│   │       ├── 2023-11-20T22_18_07.836-03_00.html
│   │       ├── 2023-11-20T22_18_07.836-03_00.json
│   │       ├── 2023-11-20T22_18_08.339-03_00.html
│   │       ├── 2023-11-20T22_18_08.339-03_00.json
│   │       ├── 2023-11-20T22_18_08.886-03_00.html
│   │       ├── 2023-11-20T22_18_08.886-03_00.json
│   │       ├── 2023-11-20T22_18_09.636-03_00.html
│   │       ├── 2023-11-20T22_18_09.636-03_00.json
│   │       ├── 2023-11-20T22_18_10.161-03_00.html
│   │       ├── 2023-11-20T22_18_10.161-03_00.json
│   │       ├── 2023-11-20T22_18_10.906-03_00.html
│   │       ├── 2023-11-20T22_18_10.906-03_00.json
│   │       ├── 2023-11-20T22_18_12.486-03_00.html
│   │       ├── 2023-11-20T22_18_12.486-03_00.json
│   │       ├── 2023-11-20T22_18_13.320-03_00.html
│   │       ├── 2023-11-20T22_18_13.320-03_00.json
│   │       ├── 2023-11-20T22_18_13.556-03_00.html
│   │       ├── 2023-11-20T22_18_13.556-03_00.json
│   │       ├── 2023-11-20T22_18_13.830-03_00.html
│   │       ├── 2023-11-20T22_18_13.830-03_00.json
│   │       ├── 2023-11-20T22_18_14.087-03_00.html
│   │       ├── 2023-11-20T22_18_14.087-03_00.json
│   │       ├── 2023-11-20T22_18_14.247-03_00.html
│   │       ├── 2023-11-20T22_18_14.247-03_00.json
│   │       ├── 2023-11-20T22_18_14.554-03_00.html
│   │       ├── 2023-11-20T22_18_14.554-03_00.json
│   │       ├── 2023-11-20T22_18_15.597-03_00.html
│   │       ├── 2023-11-20T22_18_15.597-03_00.json
│   │       ├── 2023-11-20T22_18_15.841-03_00.html
│   │       ├── 2023-11-20T22_18_15.841-03_00.json
│   │       ├── 2023-11-20T22_18_16.649-03_00.html
│   │       ├── 2023-11-20T22_18_16.649-03_00.json
│   │       ├── 2023-11-20T22_18_16.872-03_00.html
│   │       ├── 2023-11-20T22_18_16.872-03_00.json
│   │       ├── 2023-11-20T22_18_17.501-03_00.html
│   │       ├── 2023-11-20T22_18_17.501-03_00.json
│   │       ├── 2023-11-20T22_18_17.730-03_00.html
│   │       ├── 2023-11-20T22_18_17.730-03_00.json
│   │       ├── 2023-11-20T22_18_18.573-03_00.html
│   │       ├── 2023-11-20T22_18_18.573-03_00.json
│   │       ├── 2023-11-20T22_18_18.851-03_00.html
│   │       ├── 2023-11-20T22_18_18.851-03_00.json
│   │       ├── 2023-11-20T22_18_19.609-03_00.html
│   │       ├── 2023-11-20T22_18_19.609-03_00.json
│   │       ├── 2023-11-20T22_18_20.128-03_00.html
│   │       ├── 2023-11-20T22_18_20.128-03_00.json
│   │       ├── 2023-11-20T22_18_20.855-03_00.html
│   │       ├── 2023-11-20T22_18_20.855-03_00.json
│   │       ├── 2023-11-20T22_18_21.629-03_00.html
│   │       ├── 2023-11-20T22_18_21.629-03_00.json
│   │       ├── 2023-11-20T22_18_22.900-03_00.html
│   │       ├── 2023-11-20T22_18_22.900-03_00.json
│   │       ├── 2023-11-20T22_18_23.424-03_00.html
│   │       ├── 2023-11-20T22_18_23.424-03_00.json
│   │       ├── 2023-11-20T22_18_23.677-03_00.html
│   │       ├── 2023-11-20T22_18_23.677-03_00.json
│   │       ├── 2023-11-20T22_18_24.201-03_00.html
│   │       ├── 2023-11-20T22_18_24.201-03_00.json
│   │       ├── 2023-11-20T22_18_25.172-03_00.html
│   │       ├── 2023-11-20T22_18_25.172-03_00.json
│   │       ├── 2023-11-20T22_18_25.445-03_00.html
│   │       ├── 2023-11-20T22_18_25.445-03_00.json
│   │       ├── 2023-11-20T22_18_25.687-03_00.html
│   │       ├── 2023-11-20T22_18_25.687-03_00.json
│   │       ├── 2023-11-20T22_18_25.990-03_00.html
│   │       ├── 2023-11-20T22_18_25.990-03_00.json
│   │       ├── 2023-11-20T22_18_27.539-03_00.html
│   │       ├── 2023-11-20T22_18_27.539-03_00.json
│   │       ├── 2023-11-20T22_18_27.927-03_00.html
│   │       ├── 2023-11-20T22_18_27.927-03_00.json
│   │       ├── 2023-11-20T22_18_28.322-03_00.html
│   │       ├── 2023-11-20T22_18_28.322-03_00.json
│   │       ├── 2023-11-20T22_18_30.859-03_00.html
│   │       ├── 2023-11-20T22_18_30.859-03_00.json
│   │       ├── 2023-11-20T22_18_31.114-03_00.html
│   │       ├── 2023-11-20T22_18_31.114-03_00.json
│   │       ├── 2023-11-20T22_18_31.606-03_00.html
│   │       ├── 2023-11-20T22_18_31.606-03_00.json
│   │       ├── 2023-11-20T22_18_33.795-03_00.html
│   │       ├── 2023-11-20T22_18_33.795-03_00.json
│   │       ├── 2023-11-20T22_18_35.048-03_00.html
│   │       ├── 2023-11-20T22_18_35.048-03_00.json
│   │       ├── 2023-11-20T22_18_35.306-03_00.html
│   │       ├── 2023-11-20T22_18_35.306-03_00.json
│   │       ├── 2023-11-20T22_18_36.633-03_00.html
│   │       ├── 2023-11-20T22_18_36.633-03_00.json
│   │       ├── 2023-11-20T22_18_38.183-03_00.html
│   │       ├── 2023-11-20T22_18_38.183-03_00.json
│   │       ├── 2023-11-20T22_18_39.040-03_00.html
│   │       ├── 2023-11-20T22_18_39.040-03_00.json
│   │       ├── 2023-11-20T22_18_39.556-03_00.html
│   │       ├── 2023-11-20T22_18_39.556-03_00.json
│   │       ├── 2023-11-20T22_18_40.068-03_00.html
│   │       ├── 2023-11-20T22_18_40.068-03_00.json
│   │       ├── 2023-11-20T22_18_40.472-03_00.html
│   │       ├── 2023-11-20T22_18_40.472-03_00.json
│   │       ├── 2023-11-20T22_18_40.822-03_00.html
│   │       ├── 2023-11-20T22_18_40.822-03_00.json
│   │       ├── 2023-11-20T22_18_41.066-03_00.html
│   │       ├── 2023-11-20T22_18_41.066-03_00.json
│   │       ├── 2023-11-20T22_18_41.658-03_00.html
│   │       ├── 2023-11-20T22_18_41.658-03_00.json
│   │       ├── 2023-11-20T22_18_42.487-03_00.html
│   │       ├── 2023-11-20T22_18_42.487-03_00.json
│   │       ├── 2023-11-20T22_18_42.745-03_00.html
│   │       ├── 2023-11-20T22_18_42.745-03_00.json
│   │       ├── 2023-11-20T22_18_43.233-03_00.html
│   │       ├── 2023-11-20T22_18_43.233-03_00.json
│   │       ├── 2023-11-20T22_18_44.804-03_00.html
│   │       ├── 2023-11-20T22_18_44.804-03_00.json
│   │       ├── 2023-11-20T22_18_45.047-03_00.html
│   │       ├── 2023-11-20T22_18_45.047-03_00.json
│   │       ├── 2023-11-20T22_18_46.299-03_00.html
│   │       ├── 2023-11-20T22_18_46.299-03_00.json
│   │       ├── 2023-11-20T22_18_46.627-03_00.html
│   │       ├── 2023-11-20T22_18_46.627-03_00.json
│   │       ├── 2023-11-20T22_18_46.891-03_00.html
│   │       ├── 2023-11-20T22_18_46.891-03_00.json
│   │       ├── 2023-11-20T22_18_47.378-03_00.html
│   │       ├── 2023-11-20T22_18_47.378-03_00.json
│   │       ├── 2023-11-20T22_18_47.622-03_00.html
│   │       ├── 2023-11-20T22_18_47.622-03_00.json
│   │       ├── 2023-11-20T22_18_47.908-03_00.html
│   │       ├── 2023-11-20T22_18_47.908-03_00.json
│   │       ├── 2023-11-20T22_18_48.164-03_00.html
│   │       ├── 2023-11-20T22_18_48.164-03_00.json
│   │       ├── 2023-11-20T22_18_48.873-03_00.html
│   │       ├── 2023-11-20T22_18_48.873-03_00.json
│   │       ├── 2023-11-20T22_18_49.416-03_00.html
│   │       ├── 2023-11-20T22_18_49.416-03_00.json
│   │       ├── 2023-11-20T22_18_49.970-03_00.html
│   │       ├── 2023-11-20T22_18_49.970-03_00.json
│   │       ├── 2023-11-20T22_18_50.453-03_00.html
│   │       ├── 2023-11-20T22_18_50.453-03_00.json
│   │       ├── 2023-11-20T22_18_50.694-03_00.html
│   │       ├── 2023-11-20T22_18_50.694-03_00.json
│   │       ├── 2023-11-20T22_18_51.414-03_00.html
│   │       ├── 2023-11-20T22_18_51.414-03_00.json
│   │       ├── 2023-11-20T22_18_52.535-03_00.html
│   │       ├── 2023-11-20T22_18_52.535-03_00.json
│   │       ├── 2023-11-20T22_18_52.801-03_00.html
│   │       ├── 2023-11-20T22_18_52.801-03_00.json
│   │       ├── 2023-11-20T22_18_53.051-03_00.html
│   │       ├── 2023-11-20T22_18_53.051-03_00.json
│   │       ├── 2023-11-20T22_18_53.332-03_00.html
│   │       ├── 2023-11-20T22_18_53.332-03_00.json
│   │       ├── 2023-12-21T22_00_37.749-03_00.html
│   │       ├── 2023-12-21T22_00_37.749-03_00.json
│   │       ├── 2024-01-09T22_06_29.944-03_00.html
│   │       ├── 2024-01-09T22_06_29.944-03_00.json
│   │       ├── 2024-02-21T12_03_12.079-03_00.html
│   │       ├── 2024-02-21T12_03_12.079-03_00.json
│   │       ├── 2024-02-28T21_00_24.711-03_00.html
│   │       ├── 2024-02-28T21_00_24.711-03_00.json
│   │       ├── 2024-02-28T21_39_34.473-03_00.html
│   │       ├── 2024-02-28T21_39_34.473-03_00.json
│   │       ├── 2024-03-09T23_02_34.476-03_00.html
│   │       ├── 2024-03-09T23_02_34.476-03_00.json
│   │       ├── 2024-03-23T11_32_49.316-03_00.html
│   │       ├── 2024-03-23T11_32_49.316-03_00.json
│   │       ├── 2024-03-28T01_30_07.214-03_00.html
│   │       ├── 2024-03-28T01_30_07.214-03_00.json
│   │       ├── 2024-04-02T16_56_37.297-03_00.html
│   │       ├── 2024-04-02T16_56_37.297-03_00.json
│   │       ├── 2024-04-02T16_59_12.040-03_00.html
│   │       ├── 2024-04-02T16_59_12.040-03_00.json
│   │       ├── 2024-04-15T12_03_03.643-03_00.html
│   │       ├── 2024-04-15T12_03_03.643-03_00.json
│   │       ├── 2024-04-18T08_37_39.787-03_00.html
│   │       ├── 2024-04-18T08_37_39.787-03_00.json
│   │       ├── 2024-04-29T23_37_47.559-03_00.html
│   │       ├── 2024-04-29T23_37_47.559-03_00.json
│   │       ├── 2024-04-29T23_43_28.137-03_00.html
│   │       ├── 2024-04-29T23_43_28.137-03_00.json
│   │       ├── 2024-05-04T23_43_06.098-03_00.html
│   │       ├── 2024-05-04T23_43_06.098-03_00.json
│   │       ├── 2024-05-09T01_49_46.953-03_00.html
│   │       ├── 2024-05-09T01_49_46.953-03_00.json
│   │       ├── 2024-06-14T21_17_26.967-03_00.html
│   │       ├── 2024-06-14T21_17_26.967-03_00.json
│   │       ├── 2024-06-15T05_03_05.134-03_00.html
│   │       ├── 2024-06-15T05_03_05.134-03_00.json
│   │       ├── 2024-06-15T05_03_05.452-03_00.html
│   │       ├── 2024-06-15T05_03_05.452-03_00.json
│   │       ├── 2024-06-17T10_27_45.909-03_00.html
│   │       ├── 2024-06-17T10_27_45.909-03_00.json
│   │       ├── 2024-08-17T17_13_36.211-03_00.html
│   │       ├── 2024-08-17T17_13_36.211-03_00.json
│   │       ├── 2024-08-17T17_16_11.514-03_00.html
│   │       ├── 2024-08-17T17_16_11.514-03_00.json
│   │       ├── 2024-08-17T17_18_37.970-03_00.html
│   │       ├── 2024-08-17T17_18_37.970-03_00.json
│   │       ├── 2024-08-17T17_20_07.506-03_00.html
│   │       ├── 2024-08-17T17_20_07.506-03_00.json
│   │       ├── 2024-08-17T17_21_00.215-03_00.html
│   │       ├── 2024-08-17T17_21_00.215-03_00.json
│   │       ├── 2024-08-17T17_21_00.317-03_00.html
│   │       ├── 2024-08-17T17_21_00.317-03_00.json
│   │       ├── 2024-08-17T17_22_27.486-03_00.html
│   │       ├── 2024-08-17T17_22_27.486-03_00.json
│   │       ├── 2024-08-17T17_24_00.317-03_00.html
│   │       ├── 2024-08-17T17_24_00.317-03_00.json
│   │       ├── 2024-08-17T17_24_00.353-03_00.html
│   │       ├── 2024-08-17T17_24_00.353-03_00.json
│   │       ├── 2024-08-17T17_27_08.518-03_00.html
│   │       ├── 2024-08-17T17_27_08.518-03_00.json
│   │       ├── 2024-08-18T15_23_42.943-03_00.html
│   │       ├── 2024-08-18T15_23_42.943-03_00.json
│   │       ├── 2024-09-14T18_08_21.585-03_00.html
│   │       ├── 2024-09-14T18_08_21.585-03_00.json
│   │       ├── 2025-01-05T22_10_24.919-03_00.html
│   │       ├── 2025-01-05T22_10_24.919-03_00.json
│   │       ├── 2025-01-05T22_11_03.249-03_00.html
│   │       ├── 2025-01-05T22_11_03.249-03_00.json
│   │       ├── 2025-01-05T22_14_05.911-03_00.html
│   │       ├── 2025-01-05T22_14_05.911-03_00.json
│   │       ├── 2025-01-05T22_14_05.920-03_00.html
│   │       ├── 2025-01-05T22_14_05.920-03_00.json
│   │       ├── 2025-01-07T00_48_53.923-03_00.html
│   │       ├── 2025-01-07T00_48_53.923-03_00.json
│   │       ├── 2025-02-16T21_30_55.730-03_00.html
│   │       ├── 2025-02-16T21_30_55.730-03_00.json
│   │       ├── 2025-02-16T21_35_36.000-03_00.html
│   │       ├── 2025-02-16T21_35_36.000-03_00.json
│   │       ├── 2025-02-16T21_40_04.780-03_00.html
│   │       ├── 2025-02-16T21_40_04.780-03_00.json
│   │       ├── 2025-02-16T21_40_05.063-03_00.html
│   │       ├── 2025-02-16T21_40_05.063-03_00.json
│   │       ├── 2025-02-16T21_48_31.713-03_00.html
│   │       ├── 2025-02-16T21_48_31.713-03_00.json
│   │       ├── 2025-02-18T21_16_05.689-03_00.html
│   │       ├── 2025-02-18T21_16_05.689-03_00.json
│   │       ├── 2025-02-18T21_16_18.717-03_00.html
│   │       ├── 2025-02-18T21_16_18.717-03_00.json
│   │       ├── 2025-02-22T15_47_16.739-03_00.html
│   │       ├── 2025-02-22T15_47_16.739-03_00.json
│   │       ├── 2025-02-22T15_50_02.741-03_00.html
│   │       ├── 2025-02-22T15_50_02.741-03_00.json
│   │       ├── 2025-02-22T15_50_02.823-03_00.html
│   │       ├── 2025-02-22T15_50_02.823-03_00.json
│   │       ├── 2025-02-22T15_55_32.721-03_00.html
│   │       ├── 2025-02-22T15_55_32.721-03_00.json
│   │       ├── 2025-02-22T15_55_32.801-03_00.html
│   │       ├── 2025-02-22T15_55_32.801-03_00.json
│   │       ├── 2025-02-22T15_56_23.249-03_00.html
│   │       ├── 2025-02-22T15_56_23.249-03_00.json
│   │       ├── 2025-02-22T15_59_33.588-03_00.html
│   │       ├── 2025-02-22T15_59_33.588-03_00.json
│   │       ├── 2025-02-22T15_59_33.695-03_00.html
│   │       ├── 2025-02-22T15_59_33.695-03_00.json
│   │       ├── 2025-02-22T16_08_08.050-03_00.html
│   │       ├── 2025-02-22T16_08_08.050-03_00.json
│   │       ├── 2025-02-24T06_46_20.760-03_00.html
│   │       ├── 2025-02-24T06_46_20.760-03_00.json
│   │       ├── 2025-02-24T06_50_37.965-03_00.html
│   │       ├── 2025-02-24T06_50_37.965-03_00.json
│   │       ├── 2025-03-24T16_22_13.413-03_00.html
│   │       ├── 2025-03-24T16_22_13.413-03_00.json
│   │       ├── 2025-04-02T18_23_37.220-03_00.html
│   │       ├── 2025-04-02T18_23_37.220-03_00.json
│   │       ├── 2025-06-03T12_36_55.778-03_00.html
│   │       ├── 2025-06-03T12_36_55.778-03_00.json
│   │       ├── 2025-08-02T15_20_16.971-03_00.html
│   │       ├── 2025-08-02T15_20_16.971-03_00.json
│   │       ├── 2025-08-02T15_22_02.017-03_00.html
│   │       ├── 2025-08-02T15_22_02.017-03_00.json
│   │       ├── 2025-08-02T15_22_02.087-03_00.html
│   │       ├── 2025-08-02T15_22_02.087-03_00.json
│   │       ├── 2025-08-16T07_51_03.818-03_00.html
│   │       ├── 2025-08-16T07_51_03.818-03_00.json
│   │       ├── 2025-08-16T13_40_31.994-03_00.html
│   │       ├── 2025-08-16T13_40_31.994-03_00.json
│   │       ├── 2025-08-16T13_40_32.058-03_00.html
│   │       ├── 2025-08-16T13_40_32.058-03_00.json
│   │       ├── 2025-08-16T13_40_32.354-03_00.html
│   │       ├── 2025-08-16T13_40_32.354-03_00.json
│   │       ├── 2025-09-20T16_17_27.334-03_00.html
│   │       ├── 2025-09-20T16_17_27.334-03_00.json
│   │       ├── 2025-09-20T16_17_27.531-03_00.html
│   │       ├── 2025-09-20T16_17_27.531-03_00.json
│   │       ├── 2025-09-28T03_56_08.725-03_00.html
│   │       ├── 2025-09-28T03_56_08.725-03_00.json
│   │       ├── 2025-09-28T03_59_28.240-03_00.html
│   │       ├── 2025-09-28T03_59_28.240-03_00.json
│   │       ├── 2025-09-28T04_01_20.653-03_00.html
│   │       ├── 2025-09-28T04_01_20.653-03_00.json
│   │       ├── 2025-09-28T04_01_20.694-03_00.html
│   │       ├── 2025-09-28T04_01_20.694-03_00.json
│   │       ├── 2025-09-28T04_06_17.318-03_00.html
│   │       ├── 2025-09-28T04_06_17.318-03_00.json
│   │       ├── 2025-09-28T04_06_17.327-03_00.html
│   │       ├── 2025-09-28T04_06_17.327-03_00.json
│   │       ├── 2025-09-28T04_06_17.381-03_00.html
│   │       ├── 2025-09-28T04_06_17.381-03_00.json
│   │       ├── 2025-09-28T04_09_13.043-03_00.html
│   │       ├── 2025-09-28T04_09_13.043-03_00.json
│   │       ├── 2025-09-28T04_09_13.218-03_00.html
│   │       ├── 2025-09-28T04_09_13.218-03_00.json
│   │       ├── 2025-09-28T04_09_13.229-03_00.html
│   │       ├── 2025-09-28T04_09_13.229-03_00.json
│   │       ├── 2025-09-28T04_14_20.016-03_00.html
│   │       ├── 2025-09-28T04_14_20.016-03_00.json
│   │       ├── 2025-09-28T04_32_38.700-03_00.html
│   │       ├── 2025-09-28T04_32_38.700-03_00.json
│   │       ├── 2025-10-14T02_40_59.786-03_00.html
│   │       ├── 2025-10-14T02_40_59.786-03_00.json
│   │       ├── 2025-10-14T16_30_19.677-03_00.html
│   │       ├── 2025-10-14T16_30_19.677-03_00.json
│   │       ├── 2025-12-04T21_58_14.311-03_00.html
│   │       ├── 2025-12-04T21_58_14.311-03_00.json
│   │       ├── 2025-12-27T19_51_16.603-03_00.html
│   │       ├── 2025-12-27T19_51_16.603-03_00.json
│   │       ├── 2025.html
│   │       ├── 2025.json
│   │       ├── 2026-03-27T05_03_46.723-03_00.html
│   │       ├── 2026-03-27T05_03_46.723-03_00.json
│   │       ├── 20_01 - Quarta.html
│   │       ├── 20_01 - Quarta.json
│   │       ├── 20_01_2022 - Quinta.html
│   │       ├── 20_01_2022 - Quinta.json
│   │       ├── 20_02 - Sábado(1).html
│   │       ├── 20_02 - Sábado(1).json
│   │       ├── 20_02 - Sábado.html
│   │       ├── 20_02 - Sábado.json
│   │       ├── 20_02_2022 - Domingo.html
│   │       ├── 20_02_2022 - Domingo.json
│   │       ├── 20_03 - Sábado.html
│   │       ├── 20_03 - Sábado.json
│   │       ├── 20_03.html
│   │       ├── 20_03.json
│   │       ├── 20_03_2022 - Domingo.html
│   │       ├── 20_03_2022 - Domingo.json
│   │       ├── 20_04 - Terça.html
│   │       ├── 20_04 - Terça.json
│   │       ├── 20_04.html
│   │       ├── 20_04.json
│   │       ├── 20_04_.html
│   │       ├── 20_04_.json
│   │       ├── 20_04_2022 - Quarta.html
│   │       ├── 20_04_2022 - Quarta.json
│   │       ├── 20_05 - Quinta.html
│   │       ├── 20_05 - Quinta.json
│   │       ├── 20_05_2022 - Sexta.html
│   │       ├── 20_05_2022 - Sexta.json
│   │       ├── 20_06 - Domingo.html
│   │       ├── 20_06 - Domingo.json
│   │       ├── 20_07 - Terça.html
│   │       ├── 20_07 - Terça.json
│   │       ├── 20_08 - Sexta.html
│   │       ├── 20_08 - Sexta.json
│   │       ├── 20_09 - Segunda.html
│   │       ├── 20_09 - Segunda.json
│   │       ├── 20_09_20.html
│   │       ├── 20_09_20.json
│   │       ├── 20_10 - Poá.html
│   │       ├── 20_10 - Poá.json
│   │       ├── 20_10 - Quarta _.html
│   │       ├── 20_10 - Quarta _.json
│   │       ├── 20_10 - Terça.html
│   │       ├── 20_10 - Terça.json
│   │       ├── 20_11 - Sábado.html
│   │       ├── 20_11 - Sábado.json
│   │       ├── 20_11_ Separe dinheiro para_.html
│   │       ├── 20_11_ Separe dinheiro para_.json
│   │       ├── 20_11_21.html
│   │       ├── 20_11_21.json
│   │       ├── 20_12 - Domingo(1).html
│   │       ├── 20_12 - Domingo(1).json
│   │       ├── 20_12 - Domingo.html
│   │       ├── 20_12 - Domingo.json
│   │       ├── 20_12 - Segunda.html
│   │       ├── 20_12 - Segunda.json
│   │       ├── 21.01.20.html
│   │       ├── 21.01.20.json
│   │       ├── 21.08.20.html
│   │       ├── 21.08.20.json
│   │       ├── 21_01 - Quinta.html
│   │       ├── 21_01 - Quinta.json
│   │       ├── 21_01_2019_.html
│   │       ├── 21_01_2019_.json
│   │       ├── 21_01_2022 - Sexta.html
│   │       ├── 21_01_2022 - Sexta.json
│   │       ├── 21_02 - Domingo.html
│   │       ├── 21_02 - Domingo.json
│   │       ├── 21_02_2022 - Segunda.html
│   │       ├── 21_02_2022 - Segunda.json
│   │       ├── 21_03 - Domingo.html
│   │       ├── 21_03 - Domingo.json
│   │       ├── 21_03_2022 - Segunda.html
│   │       ├── 21_03_2022 - Segunda.json
│   │       ├── 21_04 - Quarta.html
│   │       ├── 21_04 - Quarta.json
│   │       ├── 21_04_2022 - Quinta.html
│   │       ├── 21_04_2022 - Quinta.json
│   │       ├── 21_05 - Sexta.html
│   │       ├── 21_05 - Sexta.json
│   │       ├── 21_05_2022 - Sábado.html
│   │       ├── 21_05_2022 - Sábado.json
│   │       ├── 21_06 - Segunda.html
│   │       ├── 21_06 - Segunda.json
│   │       ├── 21_07 - Quarta.html
│   │       ├── 21_07 - Quarta.json
│   │       ├── 21_07_21.html
│   │       ├── 21_07_21.json
│   │       ├── 21_08 - Sábado.html
│   │       ├── 21_08 - Sábado.json
│   │       ├── 21_09 - Terça.html
│   │       ├── 21_09 - Terça.json
│   │       ├── 21_09_20.html
│   │       ├── 21_09_20.json
│   │       ├── 21_10 - Quarta(1).html
│   │       ├── 21_10 - Quarta(1).json
│   │       ├── 21_10 - Quarta.html
│   │       ├── 21_10 - Quarta.json
│   │       ├── 21_10 - Quinta.html
│   │       ├── 21_10 - Quinta.json
│   │       ├── 21_10_22 - Bupropiona.html
│   │       ├── 21_10_22 - Bupropiona.json
│   │       ├── 21_11 - Domingo.html
│   │       ├── 21_11 - Domingo.json
│   │       ├── 21_11_22.html
│   │       ├── 21_11_22.json
│   │       ├── 21_12 - Segunda_.html
│   │       ├── 21_12 - Segunda_.json
│   │       ├── 21_12 - Terça.html
│   │       ├── 21_12 - Terça.json
│   │       ├── 22.05.2025_.html
│   │       ├── 22.05.2025_.json
│   │       ├── 22.08.20.html
│   │       ├── 22.08.20.json
│   │       ├── 22_01 - Sexta.html
│   │       ├── 22_01 - Sexta.json
│   │       ├── 22_01_2022 - Sábado.html
│   │       ├── 22_01_2022 - Sábado.json
│   │       ├── 22_02 - Segunda.html
│   │       ├── 22_02 - Segunda.json
│   │       ├── 22_02.html
│   │       ├── 22_02.json
│   │       ├── 22_02_2022 - Terça.html
│   │       ├── 22_02_2022 - Terça.json
│   │       ├── 22_03 - Segunda.html
│   │       ├── 22_03 - Segunda.json
│   │       ├── 22_03_2022 - Terça.html
│   │       ├── 22_03_2022 - Terça.json
│   │       ├── 22_04 - Quinta_.html
│   │       ├── 22_04 - Quinta_.json
│   │       ├── 22_04_2022 - Sexta.html
│   │       ├── 22_04_2022 - Sexta.json
│   │       ├── 22_05 - Sábado.html
│   │       ├── 22_05 - Sábado.json
│   │       ├── 22_05_2022 - Domingo.html
│   │       ├── 22_05_2022 - Domingo.json
│   │       ├── 22_06 - Terça.html
│   │       ├── 22_06 - Terça.json
│   │       ├── 22_07 - Quinta.html
│   │       ├── 22_07 - Quinta.json
│   │       ├── 22_08 - Domingo.html
│   │       ├── 22_08 - Domingo.json
│   │       ├── 22_09 - Quarta.html
│   │       ├── 22_09 - Quarta.json
│   │       ├── 22_10 - Sexta.html
│   │       ├── 22_10 - Sexta.json
│   │       ├── 22_11 - Domingo.html
│   │       ├── 22_11 - Domingo.json
│   │       ├── 22_11 - Segunda.html
│   │       ├── 22_11 - Segunda.json
│   │       ├── 22_11.html
│   │       ├── 22_11.json
│   │       ├── 22_12 - Quarta.html
│   │       ├── 22_12 - Quarta.json
│   │       ├── 22_47_Quanto tempo falta pro mundo acabar_.html
│   │       ├── 22_47_Quanto tempo falta pro mundo acabar_.json
│   │       ├── 23 dias.html
│   │       ├── 23 dias.json
│   │       ├── 23.08.20.html
│   │       ├── 23.08.20.json
│   │       ├── 23_01 - Sábado(1).html
│   │       ├── 23_01 - Sábado(1).json
│   │       ├── 23_01 - Sábado.html
│   │       ├── 23_01 - Sábado.json
│   │       ├── 23_01_2022 - Domingo.html
│   │       ├── 23_01_2022 - Domingo.json
│   │       ├── 23_02 - Terça(1).html
│   │       ├── 23_02 - Terça(1).json
│   │       ├── 23_02 - Terça.html
│   │       ├── 23_02 - Terça.json
│   │       ├── 23_02_2022 - Quarta.html
│   │       ├── 23_02_2022 - Quarta.json
│   │       ├── 23_03 - Terça.html
│   │       ├── 23_03 - Terça.json
│   │       ├── 23_03_2022 - Quarta.html
│   │       ├── 23_03_2022 - Quarta.json
│   │       ├── 23_04 - Sexta.html
│   │       ├── 23_04 - Sexta.json
│   │       ├── 23_04.html
│   │       ├── 23_04.json
│   │       ├── 23_04_2022 - Sábado.html
│   │       ├── 23_04_2022 - Sábado.json
│   │       ├── 23_05 - Domingo.html
│   │       ├── 23_05 - Domingo.json
│   │       ├── 23_05_2022 - Segunda.html
│   │       ├── 23_05_2022 - Segunda.json
│   │       ├── 23_06 - Plano_.html
│   │       ├── 23_06 - Plano_.json
│   │       ├── 23_06 - Quarta.html
│   │       ├── 23_06 - Quarta.json
│   │       ├── 23_07 - Poá.html
│   │       ├── 23_07 - Poá.json
│   │       ├── 23_07 - Sexta.html
│   │       ├── 23_07 - Sexta.json
│   │       ├── 23_08 - Segunda.html
│   │       ├── 23_08 - Segunda.json
│   │       ├── 23_09 - Quinta.html
│   │       ├── 23_09 - Quinta.json
│   │       ├── 23_09_2022.html
│   │       ├── 23_09_2022.json
│   │       ├── 23_10 - Sábado.html
│   │       ├── 23_10 - Sábado.json
│   │       ├── 23_10 e 24_10 - Sexta e sábado.html
│   │       ├── 23_10 e 24_10 - Sexta e sábado.json
│   │       ├── 23_11 - Segunda.html
│   │       ├── 23_11 - Segunda.json
│   │       ├── 23_11 - Terça.html
│   │       ├── 23_11 - Terça.json
│   │       ├── 23_12 - Quarta.html
│   │       ├── 23_12 - Quarta.json
│   │       ├── 23_12 - Quinta.html
│   │       ├── 23_12 - Quinta.json
│   │       ├── 24.08.20.html
│   │       ├── 24.08.20.json
│   │       ├── 24.08.20_.html
│   │       ├── 24.08.20_.json
│   │       ├── 24_01 - Domingo.html
│   │       ├── 24_01 - Domingo.json
│   │       ├── 24_01_2022 - Segunda.html
│   │       ├── 24_01_2022 - Segunda.json
│   │       ├── 24_02 - Quarta(1).html
│   │       ├── 24_02 - Quarta(1).json
│   │       ├── 24_02 - Quarta.html
│   │       ├── 24_02 - Quarta.json
│   │       ├── 24_02_2022 - Quinta.html
│   │       ├── 24_02_2022 - Quinta.json
│   │       ├── 24_02_23.html
│   │       ├── 24_02_23.json
│   │       ├── 24_03 - Quarta.html
│   │       ├── 24_03 - Quarta.json
│   │       ├── 24_03.html
│   │       ├── 24_03.json
│   │       ├── 24_03_2022 - Quinta.html
│   │       ├── 24_03_2022 - Quinta.json
│   │       ├── 24_04 - Sábado.html
│   │       ├── 24_04 - Sábado.json
│   │       ├── 24_04_2022 - Domingo.html
│   │       ├── 24_04_2022 - Domingo.json
│   │       ├── 24_05 - Segunda.html
│   │       ├── 24_05 - Segunda.json
│   │       ├── 24_05_2022 - Terça.html
│   │       ├── 24_05_2022 - Terça.json
│   │       ├── 24_06 - Quinta.html
│   │       ├── 24_06 - Quinta.json
│   │       ├── 24_07 - Sábado.html
│   │       ├── 24_07 - Sábado.json
│   │       ├── 24_08 - Terça.html
│   │       ├── 24_08 - Terça.json
│   │       ├── 24_09 - Sexta.html
│   │       ├── 24_09 - Sexta.json
│   │       ├── 24_10 - Domingo.html
│   │       ├── 24_10 - Domingo.json
│   │       ├── 24_11 - Quarta.html
│   │       ├── 24_11 - Quarta.json
│   │       ├── 24_12 - Quinta.html
│   │       ├── 24_12 - Quinta.json
│   │       ├── 24_12 - Sexta.html
│   │       ├── 24_12 - Sexta.json
│   │       ├── 24_12 - Véspera de Natal.html
│   │       ├── 24_12 - Véspera de Natal.json
│   │       ├── 25 de Março XD_.html
│   │       ├── 25 de Março XD_.json
│   │       ├── 25.08.20.html
│   │       ├── 25.08.20.json
│   │       ├── 25_01 - Plantas.html
│   │       ├── 25_01 - Plantas.json
│   │       ├── 25_01 - Segunda(1).html
│   │       ├── 25_01 - Segunda(1).json
│   │       ├── 25_01 - Segunda.html
│   │       ├── 25_01 - Segunda.json
│   │       ├── 25_01_2022 - Terça.html
│   │       ├── 25_01_2022 - Terça.json
│   │       ├── 25_02 - Quinta(1).html
│   │       ├── 25_02 - Quinta(1).json
│   │       ├── 25_02 - Quinta.html
│   │       ├── 25_02 - Quinta.json
│   │       ├── 25_02_2022 - Sexta.html
│   │       ├── 25_02_2022 - Sexta.json
│   │       ├── 25_03 - Quinta.html
│   │       ├── 25_03 - Quinta.json
│   │       ├── 25_03_2022 - Sexta.html
│   │       ├── 25_03_2022 - Sexta.json
│   │       ├── 25_04 - Domingo ✔.html
│   │       ├── 25_04 - Domingo ✔.json
│   │       ├── 25_04 - Domingo.html
│   │       ├── 25_04 - Domingo.json
│   │       ├── 25_04_2022 - Segunda.html
│   │       ├── 25_04_2022 - Segunda.json
│   │       ├── 25_05 - Terça.html
│   │       ├── 25_05 - Terça.json
│   │       ├── 25_05_2022 - Quarta.html
│   │       ├── 25_05_2022 - Quarta.json
│   │       ├── 25_06 - Sexta.html
│   │       ├── 25_06 - Sexta.json
│   │       ├── 25_06.html
│   │       ├── 25_06.json
│   │       ├── 25_07 - Domingo.html
│   │       ├── 25_07 - Domingo.json
│   │       ├── 25_08 - Quarta.html
│   │       ├── 25_08 - Quarta.json
│   │       ├── 25_09 - Sábado.html
│   │       ├── 25_09 - Sábado.json
│   │       ├── 25_10 - Domingo.html
│   │       ├── 25_10 - Domingo.json
│   │       ├── 25_10 - Segunda_.html
│   │       ├── 25_10 - Segunda_.json
│   │       ├── 25_11 - Quinta.html
│   │       ├── 25_11 - Quinta.json
│   │       ├── 25_11_22.html
│   │       ├── 25_11_22.json
│   │       ├── 25_12 - Sábado (Natal!).html
│   │       ├── 25_12 - Sábado (Natal!).json
│   │       ├── 25_12_20 - Natal.html
│   │       ├── 25_12_20 - Natal.json
│   │       ├── 26.01.2024_.html
│   │       ├── 26.01.2024_.json
│   │       ├── 26.01.23. Screenshot has messenger open.html
│   │       ├── 26.01.23. Screenshot has messenger open.json
│   │       ├── 26.08.20.html
│   │       ├── 26.08.20.json
│   │       ├── 26_01 - Terça(1).html
│   │       ├── 26_01 - Terça(1).json
│   │       ├── 26_01 - Terça.html
│   │       ├── 26_01 - Terça.json
│   │       ├── 26_01_2022 - Quarta.html
│   │       ├── 26_01_2022 - Quarta.json
│   │       ├── 26_02 - Sexta.html
│   │       ├── 26_02 - Sexta.json
│   │       ├── 26_02 - Sexta_.html
│   │       ├── 26_02 - Sexta_.json
│   │       ├── 26_02_2020_.html
│   │       ├── 26_02_2020_.json
│   │       ├── 26_02_2022 - Sábado.html
│   │       ├── 26_02_2022 - Sábado.json
│   │       ├── 26_02_2023.html
│   │       ├── 26_02_2023.json
│   │       ├── 26_03 - Sexta!.html
│   │       ├── 26_03 - Sexta!.json
│   │       ├── 26_03_2022 - Sábado.html
│   │       ├── 26_03_2022 - Sábado.json
│   │       ├── 26_04 - Segunda.html
│   │       ├── 26_04 - Segunda.json
│   │       ├── 26_04_2022 - Terça.html
│   │       ├── 26_04_2022 - Terça.json
│   │       ├── 26_05 - Quarta.html
│   │       ├── 26_05 - Quarta.json
│   │       ├── 26_05_2022 - Quinta.html
│   │       ├── 26_05_2022 - Quinta.json
│   │       ├── 26_06 - Sábado.html
│   │       ├── 26_06 - Sábado.json
│   │       ├── 26_07 - Segunda.html
│   │       ├── 26_07 - Segunda.json
│   │       ├── 26_08 - Quinta_.html
│   │       ├── 26_08 - Quinta_.json
│   │       ├── 26_09 - Domingo.html
│   │       ├── 26_09 - Domingo.json
│   │       ├── 26_10 - Terça.html
│   │       ├── 26_10 - Terça.json
│   │       ├── 26_11 - Sexta.html
│   │       ├── 26_11 - Sexta.json
│   │       ├── 26_12 - Domingo.html
│   │       ├── 26_12 - Domingo.json
│   │       ├── 26_12 - Sábado.html
│   │       ├── 26_12 - Sábado.json
│   │       ├── 27.08.20.html
│   │       ├── 27.08.20.json
│   │       ├── 27_01 - Quarta (Niver).html
│   │       ├── 27_01 - Quarta (Niver).json
│   │       ├── 27_01 - Quarta.html
│   │       ├── 27_01 - Quarta.json
│   │       ├── 27_01 - Quarta_.html
│   │       ├── 27_01 - Quarta_.json
│   │       ├── 27_01_2022 - Quinta (Niver).html
│   │       ├── 27_01_2022 - Quinta (Niver).json
│   │       ├── 27_02 - Sábado.html
│   │       ├── 27_02 - Sábado.json
│   │       ├── 27_02_2022 - Domingo.html
│   │       ├── 27_02_2022 - Domingo.json
│   │       ├── 27_03 - Sábado.html
│   │       ├── 27_03 - Sábado.json
│   │       ├── 27_03_2022 - Domingo.html
│   │       ├── 27_03_2022 - Domingo.json
│   │       ├── 27_04 - Terça.html
│   │       ├── 27_04 - Terça.json
│   │       ├── 27_04_2022 - Quarta.html
│   │       ├── 27_04_2022 - Quarta.json
│   │       ├── 27_05 - Quinta.html
│   │       ├── 27_05 - Quinta.json
│   │       ├── 27_05_2022 - Sexta.html
│   │       ├── 27_05_2022 - Sexta.json
│   │       ├── 27_06 - Domingo.html
│   │       ├── 27_06 - Domingo.json
│   │       ├── 27_07 - Terça.html
│   │       ├── 27_07 - Terça.json
│   │       ├── 27_08 - Sexta.html
│   │       ├── 27_08 - Sexta.json
│   │       ├── 27_09 - Domingo.html
│   │       ├── 27_09 - Domingo.json
│   │       ├── 27_09 - Segunda.html
│   │       ├── 27_09 - Segunda.json
│   │       ├── 27_09_20 - Domingo.html
│   │       ├── 27_09_20 - Domingo.json
│   │       ├── 27_10 - Quarta.html
│   │       ├── 27_10 - Quarta.json
│   │       ├── 27_11 - Sexta-Feira.html
│   │       ├── 27_11 - Sexta-Feira.json
│   │       ├── 27_11 - Sábado.html
│   │       ├── 27_11 - Sábado.json
│   │       ├── 27_12 - Domingo.html
│   │       ├── 27_12 - Domingo.json
│   │       ├── 27_12 - Segunda.html
│   │       ├── 27_12 - Segunda.json
│   │       ├── 28.08.20.html
│   │       ├── 28.08.20.json
│   │       ├── 28_01 - Quinta(1).html
│   │       ├── 28_01 - Quinta(1).json
│   │       ├── 28_01 - Quinta(2).html
│   │       ├── 28_01 - Quinta(2).json
│   │       ├── 28_01 - Quinta.html
│   │       ├── 28_01 - Quinta.json
│   │       ├── 28_01 - À respeito do Aniversário_.html
│   │       ├── 28_01 - À respeito do Aniversário_.json
│   │       ├── 28_01_2022 - Sexta.html
│   │       ├── 28_01_2022 - Sexta.json
│   │       ├── 28_02 - Domingo.html
│   │       ├── 28_02 - Domingo.json
│   │       ├── 28_02_2022 - Segunda.html
│   │       ├── 28_02_2022 - Segunda.json
│   │       ├── 28_03 - Domingo.html
│   │       ├── 28_03 - Domingo.json
│   │       ├── 28_03 - Lembrete.html
│   │       ├── 28_03 - Lembrete.json
│   │       ├── 28_03_2022 - Segunda.html
│   │       ├── 28_03_2022 - Segunda.json
│   │       ├── 28_04 - Quarta ✔.html
│   │       ├── 28_04 - Quarta ✔.json
│   │       ├── 28_04 - Quarta.html
│   │       ├── 28_04 - Quarta.json
│   │       ├── 28_04_2022 - Quinta.html
│   │       ├── 28_04_2022 - Quinta.json
│   │       ├── 28_05 - Sexta.html
│   │       ├── 28_05 - Sexta.json
│   │       ├── 28_05_2022 - Sábado.html
│   │       ├── 28_05_2022 - Sábado.json
│   │       ├── 28_06 - Indo pro Brás XD.html
│   │       ├── 28_06 - Indo pro Brás XD.json
│   │       ├── 28_06 - Segunda.html
│   │       ├── 28_06 - Segunda.json
│   │       ├── 28_06.html
│   │       ├── 28_06.json
│   │       ├── 28_07 - Quarta.html
│   │       ├── 28_07 - Quarta.json
│   │       ├── 28_07_22.html
│   │       ├── 28_07_22.json
│   │       ├── 28_08 - Sábado.html
│   │       ├── 28_08 - Sábado.json
│   │       ├── 28_09 - Terça.html
│   │       ├── 28_09 - Terça.json
│   │       ├── 28_09.html
│   │       ├── 28_09.json
│   │       ├── 28_10 - Quarta-Feira.html
│   │       ├── 28_10 - Quarta-Feira.json
│   │       ├── 28_10 - Quinta.html
│   │       ├── 28_10 - Quinta.json
│   │       ├── 28_11 - Domingo.html
│   │       ├── 28_11 - Domingo.json
│   │       ├── 28_11 - Noite.html
│   │       ├── 28_11 - Noite.json
│   │       ├── 28_11 - Sábado(1).html
│   │       ├── 28_11 - Sábado(1).json
│   │       ├── 28_11 - Sábado.html
│   │       ├── 28_11 - Sábado.json
│   │       ├── 28_12 - Segunda_.html
│   │       ├── 28_12 - Segunda_.json
│   │       ├── 28_12 - Terça.html
│   │       ├── 28_12 - Terça.json
│   │       ├── 29.08.20 - Sábado.html
│   │       ├── 29.08.20 - Sábado.json
│   │       ├── 29_01 - Sexta.html
│   │       ├── 29_01 - Sexta.json
│   │       ├── 29_01_2022 - Sábado.html
│   │       ├── 29_01_2022 - Sábado.json
│   │       ├── 29_03 - Segunda.html
│   │       ├── 29_03 - Segunda.json
│   │       ├── 29_03_2022 - Terça.html
│   │       ├── 29_03_2022 - Terça.json
│   │       ├── 29_04 - Quinta.html
│   │       ├── 29_04 - Quinta.json
│   │       ├── 29_04.html
│   │       ├── 29_04.json
│   │       ├── 29_04_2022 - Sexta.html
│   │       ├── 29_04_2022 - Sexta.json
│   │       ├── 29_05 - Sábado.html
│   │       ├── 29_05 - Sábado.json
│   │       ├── 29_05_2022 - Domingo(1).html
│   │       ├── 29_05_2022 - Domingo(1).json
│   │       ├── 29_05_2022 - Domingo.html
│   │       ├── 29_05_2022 - Domingo.json
│   │       ├── 29_06 - Terça.html
│   │       ├── 29_06 - Terça.json
│   │       ├── 29_07 - Quinta.html
│   │       ├── 29_07 - Quinta.json
│   │       ├── 29_07.html
│   │       ├── 29_07.json
│   │       ├── 29_08 - Domingo.html
│   │       ├── 29_08 - Domingo.json
│   │       ├── 29_09 - Quarta.html
│   │       ├── 29_09 - Quarta.json
│   │       ├── 29_09(1).html
│   │       ├── 29_09(1).json
│   │       ├── 29_09.html
│   │       ├── 29_09.json
│   │       ├── 29_10 - Sexta.html
│   │       ├── 29_10 - Sexta.json
│   │       ├── 29_10 - Sexta_.html
│   │       ├── 29_10 - Sexta_.json
│   │       ├── 29_11 - Domingo(1).html
│   │       ├── 29_11 - Domingo(1).json
│   │       ├── 29_11 - Domingo(2).html
│   │       ├── 29_11 - Domingo(2).json
│   │       ├── 29_11 - Domingo.html
│   │       ├── 29_11 - Domingo.json
│   │       ├── 29_11 - Segunda.html
│   │       ├── 29_11 - Segunda.json
│   │       ├── 29_12 - Quarta.html
│   │       ├── 29_12 - Quarta.json
│   │       ├── 29_12 - Terça(1).html
│   │       ├── 29_12 - Terça(1).json
│   │       ├── 29_12 - Terça.html
│   │       ├── 29_12 - Terça.json
│   │       ├── 2º dose da mãe_ 17_03.html
│   │       ├── 2º dose da mãe_ 17_03.json
│   │       ├── 30.08.20 - Domingo.html
│   │       ├── 30.08.20 - Domingo.json
│   │       ├── 30_01 - Sábado.html
│   │       ├── 30_01 - Sábado.json
│   │       ├── 30_01_2022 - Domingo.html
│   │       ├── 30_01_2022 - Domingo.json
│   │       ├── 30_03 - Terça.html
│   │       ├── 30_03 - Terça.json
│   │       ├── 30_03_2022 - Quarta.html
│   │       ├── 30_03_2022 - Quarta.json
│   │       ├── 30_04 - Sexta.html
│   │       ├── 30_04 - Sexta.json
│   │       ├── 30_04_2022 - Sábado.html
│   │       ├── 30_04_2022 - Sábado.json
│   │       ├── 30_05 - Domingo.html
│   │       ├── 30_05 - Domingo.json
│   │       ├── 30_05_2022 - Segunda.html
│   │       ├── 30_05_2022 - Segunda.json
│   │       ├── 30_06 - Quarta.html
│   │       ├── 30_06 - Quarta.json
│   │       ├── 30_07 - Sexta.html
│   │       ├── 30_07 - Sexta.json
│   │       ├── 30_08 - Segunda.html
│   │       ├── 30_08 - Segunda.json
│   │       ├── 30_09 - Quinta.html
│   │       ├── 30_09 - Quinta.json
│   │       ├── 30_09.html
│   │       ├── 30_09.json
│   │       ├── 30_10 - Maju.html
│   │       ├── 30_10 - Maju.json
│   │       ├── 30_10 - Sexta.html
│   │       ├── 30_10 - Sexta.json
│   │       ├── 30_10 - Sábado.html
│   │       ├── 30_10 - Sábado.json
│   │       ├── 30_11 - Segunda.html
│   │       ├── 30_11 - Segunda.json
│   │       ├── 30_11 - Terça.html
│   │       ├── 30_11 - Terça.json
│   │       ├── 30_12 - Quarta.html
│   │       ├── 30_12 - Quarta.json
│   │       ├── 30_12 - Quinta.html
│   │       ├── 30_12 - Quinta.json
│   │       ├── 31 filmes - Outubro de 2020.html
│   │       ├── 31 filmes - Outubro de 2020.json
│   │       ├── 31 Filmes - Outubro de 2021 (Night Version) - DONE.html
│   │       ├── 31 Filmes - Outubro de 2021 (Night Version) - DONE.json
│   │       ├── 31 Filmes - Outubro de 2021.html
│   │       ├── 31 Filmes - Outubro de 2021.json
│   │       ├── 31.08.20 - Segunda.html
│   │       ├── 31.08.20 - Segunda.json
│   │       ├── 31_01 - Domingo(1).html
│   │       ├── 31_01 - Domingo(1).json
│   │       ├── 31_01 - Domingo(2).html
│   │       ├── 31_01 - Domingo(2).json
│   │       ├── 31_01 - Domingo.html
│   │       ├── 31_01 - Domingo.json
│   │       ├── 31_01_2022 - Segunda.html
│   │       ├── 31_01_2022 - Segunda.json
│   │       ├── 31_03 - Quarta.html
│   │       ├── 31_03 - Quarta.json
│   │       ├── 31_03 - Terça.html
│   │       ├── 31_03 - Terça.json
│   │       ├── 31_03.html
│   │       ├── 31_03.json
│   │       ├── 31_03_2022 - Quinta.html
│   │       ├── 31_03_2022 - Quinta.json
│   │       ├── 31_05 - Segunda.html
│   │       ├── 31_05 - Segunda.json
│   │       ├── 31_05_2022 - Terça.html
│   │       ├── 31_05_2022 - Terça.json
│   │       ├── 31_07 - Atualização (emprego).html
│   │       ├── 31_07 - Atualização (emprego).json
│   │       ├── 31_07 - Sábado.html
│   │       ├── 31_07 - Sábado.json
│   │       ├── 31_07_22.html
│   │       ├── 31_07_22.json
│   │       ├── 31_08 - Terça.html
│   │       ├── 31_08 - Terça.json
│   │       ├── 31_10 - Domingo (Halloween).html
│   │       ├── 31_10 - Domingo (Halloween).json
│   │       ├── 31_10 - Halloween_.html
│   │       ├── 31_10 - Halloween_.json
│   │       ├── 31_10_20 - Sábado.html
│   │       ├── 31_10_20 - Sábado.json
│   │       ├── 31_12 - Sexta! Virada.html
│   │       ├── 31_12 - Sexta! Virada.json
│   │       ├── 3º Dose - Vacina.html
│   │       ├── 3º Dose - Vacina.json
│   │       ├── 41026ee8-3785-4ca4-8f0e-7eedf435e539.png
│   │       ├── 51 ideias de como ganhar dinheiro trabalhando em c.html
│   │       ├── 51 ideias de como ganhar dinheiro trabalhando em c.json
│   │       ├── 5c03cc15-f5fc-4a21-903e-93421e33689f.png
│   │       ├── 6pmt8f9v.html
│   │       ├── 6pmt8f9v.json
│   │       ├── 91be3be8-f267-4bc6-8a2e-70ddc603f9e0.png
│   │       ├── 99 pay.html
│   │       ├── 99 pay.json
│   │       ├── 9e297d45-b0df-4827-b5e8-d66ba97be83c.png
│   │       ├── _-_.html
│   │       ├── _-_.json
│   │       ├── _70 Reasons Why Life is Better without a Heavy Mar.html
│   │       ├── _70 Reasons Why Life is Better without a Heavy Mar.json
│   │       ├── _Are you happy to share your experiences with luci.html
│   │       ├── _Are you happy to share your experiences with luci.json
│   │       ├── _COMO PRODUZIR TOMATE EM 15 DIAS (Não acreditei at.html
│   │       ├── _COMO PRODUZIR TOMATE EM 15 DIAS (Não acreditei at.json
│   │       ├── _Productive things to do when “feeling off_Be good.html
│   │       ├── _Productive things to do when “feeling off_Be good.json
│   │       ├── _Seja uma pessoa congruente_.html
│   │       ├── _Seja uma pessoa congruente_.json
│   │       ├── _Ways to enhance your high on weed_.html
│   │       ├── _Ways to enhance your high on weed_.json
│   │       ├── A Better Life Project.html
│   │       ├── A Better Life Project.json
│   │       ├── A collection of everyones _golden tips_ - substanc.html
│   │       ├── A collection of everyones _golden tips_ - substanc.json
│   │       ├── A Kombi Quente.html
│   │       ├── A Kombi Quente.json
│   │       ├── A life that was thought to be healthy.html
│   │       ├── A life that was thought to be healthy.json
│   │       ├── A Luz e a Escuridão._.html
│   │       ├── A Luz e a Escuridão._.json
│   │       ├── A new me week.html
│   │       ├── A new me week.json
│   │       ├── A Peste.html
│   │       ├── A Peste.json
│   │       ├── A Queda - Albert Camus.html
│   │       ├── A Queda - Albert Camus.json
│   │       ├── A Semana das 4_30 + Leitura + Espanhol.html
│   │       ├── A Semana das 4_30 + Leitura + Espanhol.json
│   │       ├── A simplistic life!.html
│   │       ├── A simplistic life!.json
│   │       ├── A.L(1).html
│   │       ├── A.L(1).json
│   │       ├── A.L(2).html
│   │       ├── A.L(2).json
│   │       ├── A.L(3).html
│   │       ├── A.L(3).json
│   │       ├── A.L.html
│   │       ├── A.L.json
│   │       ├── a07acb50-0979-4429-8f95-33b560383ef4.png
│   │       ├── A14 5G.html
│   │       ├── A14 5G.json
│   │       ├── Abandonment Issues_.html
│   │       ├── Abandonment Issues_.json
│   │       ├── ADB - Factory Reset.html
│   │       ├── ADB - Factory Reset.json
│   │       ├── Adicionar.html
│   │       ├── Adicionar.json
│   │       ├── After quitting A.D.html
│   │       ├── After quitting A.D.json
│   │       ├── Agachamentos e prancha.html
│   │       ├── Agachamentos e prancha.json
│   │       ├── Agendar.html
│   │       ├── Agendar.json
│   │       ├── Agendar_ ✓.html
│   │       ├── Agendar_ ✓.json
│   │       ├── AGENDE_ Sábado(1).html
│   │       ├── AGENDE_ Sábado(1).json
│   │       ├── AGENDE_ Sábado.html
│   │       ├── AGENDE_ Sábado.json
│   │       ├── AIHIM - 02_05.html
│   │       ├── AIHIM - 02_05.json
│   │       ├── AIHIM - 11_05.html
│   │       ├── AIHIM - 11_05.json
│   │       ├── AIHIM - 19_10_23_.html
│   │       ├── AIHIM - 19_10_23_.json
│   │       ├── AIHIM - 24_05.html
│   │       ├── AIHIM - 24_05.json
│   │       ├── AIHIM - 28_05_21.html
│   │       ├── AIHIM - 28_05_21.json
│   │       ├── AIHIM - Ultimato.html
│   │       ├── AIHIM - Ultimato.json
│   │       ├── ALECRIM! XD.html
│   │       ├── ALECRIM! XD.json
│   │       ├── All I Have In Mind - 04_03.html
│   │       ├── All I Have In Mind - 04_03.json
│   │       ├── All I Have In Mind - 14_11 (AIHIM).html
│   │       ├── All I Have In Mind - 14_11 (AIHIM).json
│   │       ├── All I Have In Mind - 24_03.html
│   │       ├── All I Have In Mind - 24_03.json
│   │       ├── All i have in mind.html
│   │       ├── All i have in mind.json
│   │       ├── ALL TO DO - 18_09.html
│   │       ├── ALL TO DO - 18_09.json
│   │       ├── Already Have.html
│   │       ├── Already Have.json
│   │       ├── Amanhã - to do - 07_06.html
│   │       ├── Amanhã - to do - 07_06.json
│   │       ├── AMAZON!.html
│   │       ├── AMAZON!.json
│   │       ├── America Latina - Mallu Magalhães.html
│   │       ├── America Latina - Mallu Magalhães.json
│   │       ├── Amor - Blood.html
│   │       ├── Amor - Blood.json
│   │       ├── Aniversário da Mãe(1).html
│   │       ├── Aniversário da Mãe(1).json
│   │       ├── Aniversário Da Mãe.html
│   │       ├── Aniversário Da Mãe.json
│   │       ├── Aniversário de um ano.html
│   │       ├── Aniversário de um ano.json
│   │       ├── Ano de 2022.html
│   │       ├── Ano de 2022.json
│   │       ├── Ansiedade, causas_.html
│   │       ├── Ansiedade, causas_.json
│   │       ├── Antenas.html
│   │       ├── Antenas.json
│   │       ├── Antes de parar com a sertralina.html
│   │       ├── Antes de parar com a sertralina.json
│   │       ├── Antes de Sair.html
│   │       ├── Antes de Sair.json
│   │       ├── Anti-pulgas caseiro.html
│   │       ├── Anti-pulgas caseiro.json
│   │       ├── Análise do Exame.html
│   │       ├── Análise do Exame.json
│   │       ├── Ao sair do emprego_.html
│   │       ├── Ao sair do emprego_.json
│   │       ├── Ao Vazio._.html
│   │       ├── Ao Vazio._.json
│   │       ├── Apelidos - Amor.html
│   │       ├── Apelidos - Amor.json
│   │       ├── Aprenda Estoicismo!_.html
│   │       ├── Aprenda Estoicismo!_.json
│   │       ├── Aripiprazol - Report.html
│   │       ├── Aripiprazol - Report.json
│   │       ├── Arquivo - Maju.html
│   │       ├── Arquivo - Maju.json
│   │       ├── Aspirina - Ação nas Enzimas.html
│   │       ├── Aspirina - Ação nas Enzimas.json
│   │       ├── Aspirina - Nootrópico.html
│   │       ├── Aspirina - Nootrópico.json
│   │       ├── Assista - High.html
│   │       ├── Assista - High.json
│   │       ├── Assista - Highter than Moon.html
│   │       ├── Assista - Highter than Moon.json
│   │       ├── Assista em breve (sober would be good).html
│   │       ├── Assista em breve (sober would be good).json
│   │       ├── Assistimos Juntos_.html
│   │       ├── Assistimos Juntos_.json
│   │       ├── At Work.html
│   │       ├── At Work.json
│   │       ├── Att. Mind.html
│   │       ├── Att. Mind.json
│   │       ├── Atual.html
│   │       ├── Atual.json
│   │       ├── Atualização - Needs to Quit.html
│   │       ├── Atualização - Needs to Quit.json
│   │       ├── Atualização_ Sertralina.html
│   │       ├── Atualização_ Sertralina.json
│   │       ├── Atualizações - 11_02_2023.html
│   │       ├── Atualizações - 11_02_2023.json
│   │       ├── Aumento da Sertralina - LOG (24_05).html
│   │       ├── Aumento da Sertralina - LOG (24_05).json
│   │       ├── AUTOTERAPIA - FIXO.html
│   │       ├── AUTOTERAPIA - FIXO.json
│   │       ├── Aviso.html
│   │       ├── Aviso.json
│   │       ├── b30e5a4b-42f2-4320-a145-578e21cd0058.png
│   │       ├── bac6b564-4df7-4d65-9496-cd06da80e87a.png
│   │       ├── Back at that days in which I was productive.html
│   │       ├── Back at that days in which I was productive.json
│   │       ├── Back from Poá.html
│   │       ├── Back from Poá.json
│   │       ├── Banco ITI.html
│   │       ├── Banco ITI.json
│   │       ├── Batalha contra o Brain Fog.html
│   │       ├── Batalha contra o Brain Fog.json
│   │       ├── bb89cfd0-690a-4ebc-9bd2-f403a6d99e66.png
│   │       ├── Betaistina - Teste.html
│   │       ├── Betaistina - Teste.json
│   │       ├── Biblioteca Pública Hans Christian Andersen.html
│   │       ├── Biblioteca Pública Hans Christian Andersen.json
│   │       ├── Big Movies List - To watch.html
│   │       ├── Big Movies List - To watch.json
│   │       ├── Big To Do List - 02_04_.html
│   │       ├── Big To Do List - 02_04_.json
│   │       ├── Big To Do List - 08_03.html
│   │       ├── Big To Do List - 08_03.json
│   │       ├── Big To Do List - 09_02.html
│   │       ├── Big To Do List - 09_02.json
│   │       ├── Big To Do List - 14_03.html
│   │       ├── Big To Do List - 14_03.json
│   │       ├── Big To Do List - 16_02_21.html
│   │       ├── Big To Do List - 16_02_21.json
│   │       ├── Big To Do List - 18_03.html
│   │       ├── Big To Do List - 18_03.json
│   │       ├── Big To Do List - 22_02.html
│   │       ├── Big To Do List - 22_02.json
│   │       ├── Big To Do List - 23_04.html
│   │       ├── Big To Do List - 23_04.json
│   │       ├── Big To Do List - 25_01.html
│   │       ├── Big To Do List - 25_01.json
│   │       ├── Big To Do List - 25_04.html
│   │       ├── Big To Do List - 25_04.json
│   │       ├── BIG TO DO LIST - 27_09.html
│   │       ├── BIG TO DO LIST - 27_09.json
│   │       ├── BIG TO DO LIST - FIXO.html
│   │       ├── BIG TO DO LIST - FIXO.json
│   │       ├── Blog_.html
│   │       ├── Blog_.json
│   │       ├── bmagalhaesdefelpin@gmail.com_.html
│   │       ├── bmagalhaesdefelpin@gmail.com_.json
│   │       ├── Bob Marley & The Wailers - Three Little Birds (Off.html
│   │       ├── Bob Marley & The Wailers - Three Little Birds (Off.json
│   │       ├── Bolo de Pote - Buy List.html
│   │       ├── Bolo de Pote - Buy List.json
│   │       ├── Bom dia.html
│   │       ├── Bom dia.json
│   │       ├── brainstorm foods.html
│   │       ├── brainstorm foods.json
│   │       ├── Brigadeiro.html
│   │       ├── Brigadeiro.json
│   │       ├── Brigadeiro_.html
│   │       ├── Brigadeiro_.json
│   │       ├── Brinque com Weed.html
│   │       ├── Brinque com Weed.json
│   │       ├── Brisadeiro!.html
│   │       ├── Brisadeiro!.json
│   │       ├── Bupropion - Metabolites Levels.html
│   │       ├── Bupropion - Metabolites Levels.json
│   │       ├── Bupropion Reviews.html
│   │       ├── Bupropion Reviews.json
│   │       ├── Bupropiona - Log de efeitos.html
│   │       ├── Bupropiona - Log de efeitos.json
│   │       ├── Bupropiona.html
│   │       ├── Bupropiona.json
│   │       ├── Bupropiona_ Comente sobre.html
│   │       ├── Bupropiona_ Comente sobre.json
│   │       ├── By my bonfire._.html
│   │       ├── By my bonfire._.json
│   │       ├── C6 Bank.html
│   │       ├── C6 Bank.json
│   │       ├── c9fcd509-71a6-4b2f-95f4-6029debe4bdd.png
│   │       ├── Cache_.html
│   │       ├── Cache_.json
│   │       ├── Cadernos_.html
│   │       ├── Cadernos_.json
│   │       ├── Caio - Versão Melhorada.html
│   │       ├── Caio - Versão Melhorada.json
│   │       ├── Caixa - Conta.html
│   │       ├── Caixa - Conta.json
│   │       ├── Can You Chew Regular Cigarettes__.html
│   │       ├── Can You Chew Regular Cigarettes__.json
│   │       ├── Cancelar Manus pro - Conta Jack.html
│   │       ├── Cancelar Manus pro - Conta Jack.json
│   │       ├── Cannabis - Inseticidas.html
│   │       ├── Cannabis - Inseticidas.json
│   │       ├── Cannabis Fertilizers.html
│   │       ├── Cannabis Fertilizers.json
│   │       ├── Carro - Checklist e estimativas.html
│   │       ├── Carro - Checklist e estimativas.json
│   │       ├── Carta aberta ao universo_.html
│   │       ├── Carta aberta ao universo_.json
│   │       ├── Carta ao Erasmo.html
│   │       ├── Carta ao Erasmo.json
│   │       ├── Carteira - Mãe.html
│   │       ├── Carteira - Mãe.json
│   │       ├── Cary Soprodol.html
│   │       ├── Cary Soprodol.json
│   │       ├── Casa - Reforma.html
│   │       ├── Casa - Reforma.json
│   │       ├── Casa do Chris (Todo Mundo Odeia O Chris).html
│   │       ├── Casa do Chris (Todo Mundo Odeia O Chris).json
│   │       ├── Caso saia_.html
│   │       ├── Caso saia_.json
│   │       ├── cbjr.html
│   │       ├── cbjr.json
│   │       ├── CBT for Jealousy - Estude!.html
│   │       ├── CBT for Jealousy - Estude!.json
│   │       ├── CEAGESP.html
│   │       ├── CEAGESP.json
│   │       ├── Celulares - A Escolha.html
│   │       ├── Celulares - A Escolha.json
│   │       ├── Certificado de Dispensa - Exército.html
│   │       ├── Certificado de Dispensa - Exército.json
│   │       ├── Cessação Canábica - 19_12_21.html
│   │       ├── Cessação Canábica - 19_12_21.json
│   │       ├── Charlie Brown Jr. - Cifras.html
│   │       ├── Charlie Brown Jr. - Cifras.json
│   │       ├── CHAVES - ACAPULCO.html
│   │       ├── CHAVES - ACAPULCO.json
│   │       ├── Checkpoint_ Sem Hidroxizina E Sem Clonidina.html
│   │       ├── Checkpoint_ Sem Hidroxizina E Sem Clonidina.json
│   │       ├── Chega.html
│   │       ├── Chega.json
│   │       ├── Cinema em Casa.html
│   │       ├── Cinema em Casa.json
│   │       ├── Clonidina.html
│   │       ├── Clonidina.json
│   │       ├── Clonidine Helps to Quit Smoking!.html
│   │       ├── Clonidine Helps to Quit Smoking!.json
│   │       ├── Cloverfield - O monstro torrent.html
│   │       ├── Cloverfield - O monstro torrent.json
│   │       ├── Codes.html
│   │       ├── Codes.json
│   │       ├── Codeína + Dexametasona = + Morfina Convertida.html
│   │       ├── Codeína + Dexametasona = + Morfina Convertida.json
│   │       ├── Coisas a considerar.html
│   │       ├── Coisas a considerar.json
│   │       ├── Coisas que ACHO que sei, mas que preciso estudar_.html
│   │       ├── Coisas que ACHO que sei, mas que preciso estudar_.json
│   │       ├── Coisas que desejo comprar no futuro.html
│   │       ├── Coisas que desejo comprar no futuro.json
│   │       ├── Coisas que podem ajudar (teste-os).html
│   │       ├── Coisas que podem ajudar (teste-os).json
│   │       ├── Coisas que quero fazer depois de sair.html
│   │       ├── Coisas que quero fazer depois de sair.json
│   │       ├── Coisas que quero fazer nesses 4 meses_.html
│   │       ├── Coisas que quero fazer nesses 4 meses_.json
│   │       ├── Coisas que tenho na cabeça - 12_10.html
│   │       ├── Coisas que tenho na cabeça - 12_10.json
│   │       ├── Colesterol Management.html
│   │       ├── Colesterol Management.json
│   │       ├── Collection of Drugs.html
│   │       ├── Collection of Drugs.json
│   │       ├── Columbus (2017).html
│   │       ├── Columbus (2017).json
│   │       ├── Comece.html
│   │       ├── Comece.json
│   │       ├── Como controlar o ciúmes.html
│   │       ├── Como controlar o ciúmes.json
│   │       ├── Como estacionar.html
│   │       ├── Como estacionar.json
│   │       ├── Como fazer chá de Humus_.html
│   │       ├── Como fazer chá de Humus_.json
│   │       ├── Como ganhar dinheiro por fora.html
│   │       ├── Como ganhar dinheiro por fora.json
│   │       ├── Como mandar kickflip_.html
│   │       ├── Como mandar kickflip_.json
│   │       ├── Como pesquisador, farmacêutico e médico, estou cri.html
│   │       ├── Como pesquisador, farmacêutico e médico, estou cri.json
│   │       ├── Como ser levado à sério.html
│   │       ├── Como ser levado à sério.json
│   │       ├── Compartilhar comprovante(1).html
│   │       ├── Compartilhar comprovante(1).json
│   │       ├── Compartilhar comprovante(2).html
│   │       ├── Compartilhar comprovante(2).json
│   │       ├── Compartilhar comprovante(3).html
│   │       ├── Compartilhar comprovante(3).json
│   │       ├── Compartilhar comprovante.html
│   │       ├── Compartilhar comprovante.json
│   │       ├── Comprar _ Pesquisar _ Rua.html
│   │       ├── Comprar _ Pesquisar _ Rua.json
│   │       ├── Comprar hoje - 19_11_21.html
│   │       ├── Comprar hoje - 19_11_21.json
│   │       ├── Comprar(1).html
│   │       ├── Comprar(1).json
│   │       ├── Comprar(2).html
│   │       ├── Comprar(2).json
│   │       ├── Comprar(3).html
│   │       ├── Comprar(3).json
│   │       ├── Comprar.html
│   │       ├── Comprar.json
│   │       ├── Compras mensais.html
│   │       ├── Compras mensais.json
│   │       ├── Compre abóbora e faça XD.html
│   │       ├── Compre abóbora e faça XD.json
│   │       ├── Compre e Experimente.html
│   │       ├── Compre e Experimente.json
│   │       ├── Compre para ajudar.html
│   │       ├── Compre para ajudar.json
│   │       ├── Compre Taurina.html
│   │       ├── Compre Taurina.json
│   │       ├── Compre! _Só manda entregar em outro lugar _-_.html
│   │       ├── Compre! _Só manda entregar em outro lugar _-_.json
│   │       ├── Confira meu design do Canva!(1).html
│   │       ├── Confira meu design do Canva!(1).json
│   │       ├── Confira meu design do Canva!(2).html
│   │       ├── Confira meu design do Canva!(2).json
│   │       ├── Confira meu design do Canva!(3).html
│   │       ├── Confira meu design do Canva!(3).json
│   │       ├── Confira meu design do Canva!(4).html
│   │       ├── Confira meu design do Canva!(4).json
│   │       ├── Confira meu design do Canva!.html
│   │       ├── Confira meu design do Canva!.json
│   │       ├── Confissões do Crematório - Outubro.html
│   │       ├── Confissões do Crematório - Outubro.json
│   │       ├── Congruência!.html
│   │       ├── Congruência!.json
│   │       ├── Conheço o Seu Sofrer_.html
│   │       ├── Conheço o Seu Sofrer_.json
│   │       ├── Conseguir Ritalina.html
│   │       ├── Conseguir Ritalina.json
│   │       ├── Constant High Thoughts.html
│   │       ├── Constant High Thoughts.json
│   │       ├── Consumo de Energia.html
│   │       ├── Consumo de Energia.json
│   │       ├── Control.html
│   │       ├── Control.json
│   │       ├── Cor da porta.html
│   │       ├── Cor da porta.json
│   │       ├── Corretoras de Investimento.html
│   │       ├── Corretoras de Investimento.json
│   │       ├── cortador de couve caseiro~_.html
│   │       ├── cortador de couve caseiro~_.json
│   │       ├── Coxinha Low-Carb.html
│   │       ├── Coxinha Low-Carb.json
│   │       ├── Creme de abacate - Movie Day.html
│   │       ├── Creme de abacate - Movie Day.json
│   │       ├── Creme de coco cetogênico.html
│   │       ├── Creme de coco cetogênico.json
│   │       ├── Criar datas_rotinas_.html
│   │       ├── Criar datas_rotinas_.json
│   │       ├── Criar tabela para Controle de Hábitos.html
│   │       ├── Criar tabela para Controle de Hábitos.json
│   │       ├── Crie caixas de estoque.html
│   │       ├── Crie caixas de estoque.json
│   │       ├── Crie post-it (objetivos mensais - Lembrete).html
│   │       ├── Crie post-it (objetivos mensais - Lembrete).json
│   │       ├── Cronograma.html
│   │       ├── Cronograma.json
│   │       ├── Cronometer - Track.html
│   │       ├── Cronometer - Track.json
│   │       ├── Cultivo  - Recreativas.html
│   │       ├── Cultivo  - Recreativas.json
│   │       ├── Cultivo - Comuns.html
│   │       ├── Cultivo - Comuns.json
│   │       ├── Cupinicidas.html
│   │       ├── Cupinicidas.json
│   │       ├── Curso Rápido de Manutenção em Computadores, Parte-.html
│   │       ├── Curso Rápido de Manutenção em Computadores, Parte-.json
│   │       ├── Cursos Futuros.html
│   │       ├── Cursos Futuros.json
│   │       ├── Curtindo a Vida Adoidado_!!!.html
│   │       ├── Curtindo a Vida Adoidado_!!!.json
│   │       ├── Cálculo de GFR (taxa de filtração glomerular).html
│   │       ├── Cálculo de GFR (taxa de filtração glomerular).json
│   │       ├── DataIsBeautiful_ Reddit Sub.html
│   │       ├── DataIsBeautiful_ Reddit Sub.json
│   │       ├── day 19 - links.html
│   │       ├── day 19 - links.json
│   │       ├── Day 3 - No Coffee Intake.html
│   │       ├── Day 3 - No Coffee Intake.json
│   │       ├── Days of.._.html
│   │       ├── Days of.._.json
│   │       ├── Decarboxylation.html
│   │       ├── Decarboxylation.json
│   │       ├── Declutter.html
│   │       ├── Declutter.json
│   │       ├── Deficiências e Overdoses - Nutrientes p_ Cannabis.html
│   │       ├── Deficiências e Overdoses - Nutrientes p_ Cannabis.json
│   │       ├── Dentes.html
│   │       ├── Dentes.json
│   │       ├── Dentistas - Opções.html
│   │       ├── Dentistas - Opções.json
│   │       ├── Descobrir o que tem incomodado.html
│   │       ├── Descobrir o que tem incomodado.json
│   │       ├── Dex vai ter mais 10 eps!!! XD.html
│   │       ├── Dex vai ter mais 10 eps!!! XD.json
│   │       ├── Dexametasona - Ação nas Enzimas.html
│   │       ├── Dexametasona - Ação nas Enzimas.json
│   │       ├── Dezembro.html
│   │       ├── Dezembro.json
│   │       ├── Dia 07_09_20.html
│   │       ├── Dia 07_09_20.json
│   │       ├── Dia 1 - No Coffee Intake.html
│   │       ├── Dia 1 - No Coffee Intake.json
│   │       ├── Dia 1.html
│   │       ├── Dia 1.json
│   │       ├── Dia 18.html
│   │       ├── Dia 18.json
│   │       ├── Dia 2 - No Coffee Intake.html
│   │       ├── Dia 2 - No Coffee Intake.json
│   │       ├── Dia das mães - 09_05.html
│   │       ├── Dia das mães - 09_05.json
│   │       ├── Dia dos namorados - 2023.html
│   │       ├── Dia dos namorados - 2023.json
│   │       ├── Dia dos Não-Morados - 12_06 ✔.html
│   │       ├── Dia dos Não-Morados - 12_06 ✔.json
│   │       ├── Dia internacional da Mulher.html
│   │       ├── Dia internacional da Mulher.json
│   │       ├── Diary Entry - 11_09_2022.html
│   │       ├── Diary Entry - 11_09_2022.json
│   │       ├── Diary Entry- 26_08_22.html
│   │       ├── Diary Entry- 26_08_22.json
│   │       ├── Diary.html
│   │       ├── Diary.json
│   │       ├── Diazepam - Metabolismos enzimáticos.html
│   │       ├── Diazepam - Metabolismos enzimáticos.json
│   │       ├── Diazepam - Quando trocar a receita.html
│   │       ├── Diazepam - Quando trocar a receita.json
│   │       ├── Diazepam - Troca de Receita_.html
│   │       ├── Diazepam - Troca de Receita_.json
│   │       ├── Dieta do Louco.html
│   │       ├── Dieta do Louco.json
│   │       ├── Dieta Keto - misturas rápidas e baratas.html
│   │       ├── Dieta Keto - misturas rápidas e baratas.json
│   │       ├── Dieta normal - misturas rápidas e baratas.html
│   │       ├── Dieta normal - misturas rápidas e baratas.json
│   │       ├── Digamos que_.html
│   │       ├── Digamos que_.json
│   │       ├── Diminuição das 11h - 0,125mg -_ 0mg -_.html
│   │       ├── Diminuição das 11h - 0,125mg -_ 0mg -_.json
│   │       ├── Dinheiro na internet.html
│   │       ├── Dinheiro na internet.json
│   │       ├── Dipirona - Ação nas Enzimas.html
│   │       ├── Dipirona - Ação nas Enzimas.json
│   │       ├── Dipirona_ Aumenta o metábolito ativo da Bupropiona.html
│   │       ├── Dipirona_ Aumenta o metábolito ativo da Bupropiona.json
│   │       ├── Dissociações.html
│   │       ├── Dissociações.json
│   │       ├── DIY Carbon Filter.html
│   │       ├── DIY Carbon Filter.json
│   │       ├── Diário - 16.04.23._.html
│   │       ├── Diário - 16.04.23._.json
│   │       ├── Diário - Pequena Atualização (06_06_21).html
│   │       ├── Diário - Pequena Atualização (06_06_21).json
│   │       ├── Diário dos Sonhos.html
│   │       ├── Diário dos Sonhos.json
│   │       ├── Diário_.html
│   │       ├── Diário_.json
│   │       ├── Do fundo ao topo, do topo ao nada_.html
│   │       ├── Do fundo ao topo, do topo ao nada_.json
│   │       ├── Do it for god sakes.html
│   │       ├── Do it for god sakes.json
│   │       ├── Do it High!.html
│   │       ├── Do it High!.json
│   │       ├── Do it too!.html
│   │       ├── Do it too!.json
│   │       ├── Do It! It only goes 3 ingredients! Easy easy.html
│   │       ├── Do It! It only goes 3 ingredients! Easy easy.json
│   │       ├── Do It! Seems amazing.html
│   │       ├── Do It! Seems amazing.json
│   │       ├── Do it!.html
│   │       ├── Do it!.json
│   │       ├── Do.html
│   │       ├── Do.json
│   │       ├── Doe pra ela.html
│   │       ├── Doe pra ela.json
│   │       ├── Dois Homens e Meio - Episódios de Natal.html
│   │       ├── Dois Homens e Meio - Episódios de Natal.json
│   │       ├── Don_t add Hydrochlorothiazide!.html
│   │       ├── Don_t add Hydrochlorothiazide!.json
│   │       ├── Done XD (01_03_21).html
│   │       ├── Done XD (01_03_21).json
│   │       ├── Duloxetina 30mg e Bupropiona 150mg_.html
│   │       ├── Duloxetina 30mg e Bupropiona 150mg_.json
│   │       ├── DVD SOFTWARES.html
│   │       ├── DVD SOFTWARES.json
│   │       ├── e-social.html
│   │       ├── e-social.json
│   │       ├── e7849a27-c2ea-43cb-b977-a00148e2e473.png
│   │       ├── EJA (supletivo)_.html
│   │       ├── EJA (supletivo)_.json
│   │       ├── Eminem - Biterphobia.html
│   │       ├── Eminem - Biterphobia.json
│   │       ├── Enxaguante Bucal - 500ml.html
│   │       ├── Enxaguante Bucal - 500ml.json
│   │       ├── Equipamentos - Mochilão.html
│   │       ├── Equipamentos - Mochilão.json
│   │       ├── Escolha e siga um horario - Reading Week_.html
│   │       ├── Escolha e siga um horario - Reading Week_.json
│   │       ├── Escolha um.html
│   │       ├── Escolha um.json
│   │       ├── Escrever uma carta pra você no futuro.html
│   │       ├── Escrever uma carta pra você no futuro.json
│   │       ├── Escute inteira.html
│   │       ├── Escute inteira.json
│   │       ├── Espanhol - Tudo pra aprender.html
│   │       ├── Espanhol - Tudo pra aprender.json
│   │       ├── Espanhol.html
│   │       ├── Espanhol.json
│   │       ├── Esquema.html
│   │       ├── Esquema.json
│   │       ├── Estimativa - Futuro PC.html
│   │       ├── Estimativa - Futuro PC.json
│   │       ├── Estimativa_ Kombi Home.html
│   │       ├── Estimativa_ Kombi Home.json
│   │       ├── Estude (Psicologia).html
│   │       ├── Estude (Psicologia).json
│   │       ├── Estudos - Auto Escola.html
│   │       ├── Estudos - Auto Escola.json
│   │       ├── Estufa - Ideias.html
│   │       ├── Estufa - Ideias.json
│   │       ├── Estufa para Sementeira.html
│   │       ├── Estufa para Sementeira.json
│   │       ├── Etapas - Jardim.html
│   │       ├── Etapas - Jardim.json
│   │       ├── Eu sou o que não é._.html
│   │       ├── Eu sou o que não é._.json
│   │       ├── Eu tinha manias alimentares.html
│   │       ├── Eu tinha manias alimentares.json
│   │       ├── Eucalipto.html
│   │       ├── Eucalipto.json
│   │       ├── Experimentando_ Tintura de Melissa.html
│   │       ├── Experimentando_ Tintura de Melissa.json
│   │       ├── f1d0df3a-9961-409a-97f4-805c3c9b2e53.png
│   │       ├── Facebook_.html
│   │       ├── Facebook_.json
│   │       ├── Favorito 1.html
│   │       ├── Favorito 1.json
│   │       ├── Fazer exames.html
│   │       ├── Fazer exames.json
│   │       ├── Fazer Listas - Filmow.html
│   │       ├── Fazer Listas - Filmow.json
│   │       ├── Fazer no feriadão.html
│   │       ├── Fazer no feriadão.json
│   │       ├── Faça! Use uma folha de hortelã XD.html
│   │       ├── Faça! Use uma folha de hortelã XD.json
│   │       ├── fb7a9260-01bd-4d23-a6ab-3e6267076bc0.png
│   │       ├── Feeling #1.html
│   │       ├── Feeling #1.json
│   │       ├── Fertilizando Floração - 16_10_21.html
│   │       ├── Fertilizando Floração - 16_10_21.json
│   │       ├── Filme caseiro.html
│   │       ├── Filme caseiro.json
│   │       ├── Filmes com a mãe.html
│   │       ├── Filmes com a mãe.json
│   │       ├── Filmes no Drive.html
│   │       ├── Filmes no Drive.json
│   │       ├── Filmes p_ outubro.html
│   │       ├── Filmes p_ outubro.json
│   │       ├── Filmes P_ Sextas-Feiras_.html
│   │       ├── Filmes P_ Sextas-Feiras_.json
│   │       ├── Fim do ano.html
│   │       ├── Fim do ano.json
│   │       ├── FIM DO TAPERING.html
│   │       ├── FIM DO TAPERING.json
│   │       ├── Finely found it.html
│   │       ├── Finely found it.json
│   │       ├── Fixe na mente. See over and over like we_ve had wi.html
│   │       ├── Fixe na mente. See over and over like we_ve had wi.json
│   │       ├── Flerting With.html
│   │       ├── Flerting With.json
│   │       ├── Flora - Planta #2.html
│   │       ├── Flora - Planta #2.json
│   │       ├── foam roller for neck caseiro.html
│   │       ├── foam roller for neck caseiro.json
│   │       ├── FOCO!.html
│   │       ├── FOCO!.json
│   │       ├── Folic Acid - Estude (tem diversas ligações interes.html
│   │       ├── Folic Acid - Estude (tem diversas ligações interes.json
│   │       ├── For 13_01._.html
│   │       ├── For 13_01._.json
│   │       ├── For all the pain I hold._.html
│   │       ├── For all the pain I hold._.json
│   │       ├── Formas de ser produtivo - High.html
│   │       ├── Formas de ser produtivo - High.json
│   │       ├── Foto de Caio Castino.html
│   │       ├── Foto de Caio Castino.json
│   │       ├── Fotoperíodo_ 20_4.html
│   │       ├── Fotoperíodo_ 20_4.json
│   │       ├── Franol_.html
│   │       ├── Franol_.json
│   │       ├── Frutas - Ações nas Enzimas.html
│   │       ├── Frutas - Ações nas Enzimas.json
│   │       ├── Furadeiras - A ESCOLHA.html
│   │       ├── Furadeiras - A ESCOLHA.json
│   │       ├── Gengibre too_.html
│   │       ├── Gengibre too_.json
│   │       ├── Getting Life Back.html
│   │       ├── Getting Life Back.json
│   │       ├── Google 2.html
│   │       ├── Google 2.json
│   │       ├── Google.html
│   │       ├── Google.json
│   │       ├── Gratitude Week.html
│   │       ├── Gratitude Week.json
│   │       ├── Gratitude_.html
│   │       ├── Gratitude_.json
│   │       ├── Grave - Loja (Check List).html
│   │       ├── Grave - Loja (Check List).json
│   │       ├── Great Channel Here.html
│   │       ├── Great Channel Here.json
│   │       ├── Grill.html
│   │       ├── Grill.json
│   │       ├── Grow - Melhorias.html
│   │       ├── Grow - Melhorias.json
│   │       ├── Guia de Resolução de Problemas.html
│   │       ├── Guia de Resolução de Problemas.json
│   │       ├── Habit Tracker !!!.html
│   │       ├── Habit Tracker !!!.json
│   │       ├── Habit Tracker #1 (04_07_21 - 03_08_21)_.html
│   │       ├── Habit Tracker #1 (04_07_21 - 03_08_21)_.json
│   │       ├── Habit Tracker #2 (04_08_21 - 03_09_21).html
│   │       ├── Habit Tracker #2 (04_08_21 - 03_09_21).json
│   │       ├── Habit Tracker #3 (04_09_21 - 28_09_21).html
│   │       ├── Habit Tracker #3 (04_09_21 - 28_09_21).json
│   │       ├── Halloween - Músicas.html
│   │       ├── Halloween - Músicas.json
│   │       ├── Hambúrguer! - BUY_.html
│   │       ├── Hambúrguer! - BUY_.json
│   │       ├── Happy things.html
│   │       ├── Happy things.json
│   │       ├── Healthy Eating.html
│   │       ├── Healthy Eating.json
│   │       ├── Heard things.html
│   │       ├── Heard things.json
│   │       ├── Help mom.html
│   │       ├── Help mom.json
│   │       ├── Hidroxizina - Início e Retirada gradual.html
│   │       ├── Hidroxizina - Início e Retirada gradual.json
│   │       ├── Hidroxizina.html
│   │       ├── Hidroxizina.json
│   │       ├── High I go deeper inside me ~.html
│   │       ├── High I go deeper inside me ~.json
│   │       ├── High Idea.html
│   │       ├── High Idea.json
│   │       ├── High Notes - October Horror.html
│   │       ├── High Notes - October Horror.json
│   │       ├── high thought.html
│   │       ├── high thought.json
│   │       ├── High us.html
│   │       ├── High us.json
│   │       ├── high_.html
│   │       ├── high_.json
│   │       ├── História - 1.html
│   │       ├── História - 1.json
│   │       ├── How I Realize That I Was Fucked.html
│   │       ├── How I Realize That I Was Fucked.json
│   │       ├── How to control anger.html
│   │       ├── How to control anger.json
│   │       ├── How to Make Nitrous Oxide.html
│   │       ├── How to Make Nitrous Oxide.json
│   │       ├── https_canaltech.com.br_hardware_o-que-e-um-process.html
│   │       ├── https_canaltech.com.br_hardware_o-que-e-um-process.json
│   │       ├── https_en.wikipedia.org_wiki_Ampersand.html
│   │       ├── https_en.wikipedia.org_wiki_Ampersand.json
│   │       ├── https_goo.gl_maps_qaCKKgAwaPvLRCty9.html
│   │       ├── https_goo.gl_maps_qaCKKgAwaPvLRCty9.json
│   │       ├── https_itforum.com.br_noticias_17-dicas-deixar-wind.html
│   │       ├── https_itforum.com.br_noticias_17-dicas-deixar-wind.json
│   │       ├── https_myactivity.google.com_ IT IS AMAZING!.html
│   │       ├── https_myactivity.google.com_ IT IS AMAZING!.json
│   │       ├── https_razaoinadequada.com_2018_01_10_camus-o-absur.html
│   │       ├── https_razaoinadequada.com_2018_01_10_camus-o-absur.json
│   │       ├── https_razaoinadequada.com_filosofos_camus_o-homem-.html
│   │       ├── https_razaoinadequada.com_filosofos_camus_o-homem-.json
│   │       ├── https_www.buzzfeed.com_br_florapaul_para-curtir-su.html
│   │       ├── https_www.buzzfeed.com_br_florapaul_para-curtir-su.json
│   │       ├── https_www.netafimusa.com_agriculture_drip-irrigati.html
│   │       ├── https_www.netafimusa.com_agriculture_drip-irrigati.json
│   │       ├── https_www.senhortanquinho.com_marmita-low-carb-com.html
│   │       ├── https_www.senhortanquinho.com_marmita-low-carb-com.json
│   │       ├── https_www.youtube.com_watch_v=2mA-Xn2Dx-s_https_ww.html
│   │       ├── https_www.youtube.com_watch_v=2mA-Xn2Dx-s_https_ww.json
│   │       ├── https_www.youtube.com_watch_v=KsWntDhhb2I.html
│   │       ├── https_www.youtube.com_watch_v=KsWntDhhb2I.json
│   │       ├── https_www.youtube.com_watch_v=mp72lvhrD8E.html
│   │       ├── https_www.youtube.com_watch_v=mp72lvhrD8E.json
│   │       ├── https_www.youtube.com_watch_v=NVyzvo_pnf8.html
│   │       ├── https_www.youtube.com_watch_v=NVyzvo_pnf8.json
│   │       ├── https_www.youtube.com_watch_v=Wf6jOfwFC34.html
│   │       ├── https_www.youtube.com_watch_v=Wf6jOfwFC34.json
│   │       ├── https_www.youtube.com_watch_v=yI7iAnhF2ss.html
│   │       ├── https_www.youtube.com_watch_v=yI7iAnhF2ss.json
│   │       ├── https_www.youtube.com_watch_v=zRvjG-X25xU.html
│   │       ├── https_www.youtube.com_watch_v=zRvjG-X25xU.json
│   │       ├── I _ XI _ MMXXII.html
│   │       ├── I _ XI _ MMXXII.json
│   │       ├── I need a bigger bong! It burns.._.html
│   │       ├── I need a bigger bong! It burns.._.json
│   │       ├── I_ve had_.html
│   │       ├── I_ve had_.json
│   │       ├── IDA.html
│   │       ├── IDA.json
│   │       ├── ideas_.html
│   │       ├── ideas_.json
│   │       ├── Ideia - varal.html
│   │       ├── Ideia - varal.json
│   │       ├── Ideia.html
│   │       ├── Ideia.json
│   │       ├── Ideia_ Uso do Reinforcement pra forçar a habituaçã.html
│   │       ├── Ideia_ Uso do Reinforcement pra forçar a habituaçã.json
│   │       ├── Ideias de presentes para o Dia das mães.html
│   │       ├── Ideias de presentes para o Dia das mães.json
│   │       ├── Ideias gerais_.html
│   │       ├── Ideias gerais_.json
│   │       ├── Ideias para ganhar dinheiro A.L.html
│   │       ├── Ideias para ganhar dinheiro A.L.json
│   │       ├── Ideias para ganhar dinheiro depois de sair.html
│   │       ├── Ideias para ganhar dinheiro depois de sair.json
│   │       ├── Ideias.html
│   │       ├── Ideias.json
│   │       ├── Incensos Afetivos.html
│   │       ├── Incensos Afetivos.json
│   │       ├── Influências  nos rins.html
│   │       ├── Influências  nos rins.json
│   │       ├── Inseticida básico de sabão de coco.html
│   │       ├── Inseticida básico de sabão de coco.json
│   │       ├── INSS.html
│   │       ├── INSS.json
│   │       ├── Instagram - Maju e Adriano.html
│   │       ├── Instagram - Maju e Adriano.json
│   │       ├── Instale - Com Add-ons (filmes e séries).html
│   │       ├── Instale - Com Add-ons (filmes e séries).json
│   │       ├── Intermittent Fasting (16_8).html
│   │       ├── Intermittent Fasting (16_8).json
│   │       ├── Internal Monologue.html
│   │       ├── Internal Monologue.json
│   │       ├── ISSO É INCRÍVEL!!! CONFIA.html
│   │       ├── ISSO É INCRÍVEL!!! CONFIA.json
│   │       ├── It says about potassium.html
│   │       ├── It says about potassium.json
│   │       ├── It_s raining all night._.html
│   │       ├── It_s raining all night._.json
│   │       ├── Jogo incrível de evoluir.html
│   │       ├── Jogo incrível de evoluir.json
│   │       ├── Jogo.html
│   │       ├── Jogo.json
│   │       ├── Jogos e seus respectivos processadores recomendado.html
│   │       ├── Jogos e seus respectivos processadores recomendado.json
│   │       ├── Jogos Leves para PC - To Play High.html
│   │       ├── Jogos Leves para PC - To Play High.json
│   │       ├── Junho de 2022.html
│   │       ├── Junho de 2022.json
│   │       ├── Keep.html
│   │       ├── Keep.json
│   │       ├── Keto benefits.html
│   │       ├── Keto benefits.json
│   │       ├── Keto plan - 1_.html
│   │       ├── Keto plan - 1_.json
│   │       ├── Keto vegetable list_.html
│   │       ├── Keto vegetable list_.json
│   │       ├── Keto_.html
│   │       ├── Keto_.json
│   │       ├── Ketoconazole + Opioids - Research (01_10_2025.).html
│   │       ├── Ketoconazole + Opioids - Research (01_10_2025.).json
│   │       ├── Labels.txt
│   │       ├── Lam. Contagem._.html
│   │       ├── Lam. Contagem._.json
│   │       ├── Lamotrigina - Report.html
│   │       ├── Lamotrigina - Report.json
│   │       ├── Leave Motivation.html
│   │       ├── Leave Motivation.json
│   │       ├── LEMBRETE - 18_04_2024_.html
│   │       ├── LEMBRETE - 18_04_2024_.json
│   │       ├── Lembrete Anual.html
│   │       ├── Lembrete Anual.json
│   │       ├── Lembrete Sequencial.html
│   │       ├── Lembrete Sequencial.json
│   │       ├── Lembrete(1).html
│   │       ├── Lembrete(1).json
│   │       ├── Lembrete(2).html
│   │       ├── Lembrete(2).json
│   │       ├── Lembrete(3).html
│   │       ├── Lembrete(3).json
│   │       ├── Lembrete(4).html
│   │       ├── Lembrete(4).json
│   │       ├── Lembrete(5).html
│   │       ├── Lembrete(5).json
│   │       ├── Lembrete.html
│   │       ├── Lembrete.json
│   │       ├── Ler.html
│   │       ├── Ler.json
│   │       ├── Lie to me with sincerity_.html
│   │       ├── Lie to me with sincerity_.json
│   │       ├── Links.html
│   │       ├── Links.json
│   │       ├── Lisador pra parar de fumar__.html
│   │       ├── Lisador pra parar de fumar__.json
│   │       ├── Lista - Filmes P_ Natal (Night).html
│   │       ├── Lista - Filmes P_ Natal (Night).json
│   │       ├── Lista - Livros Para Ler (Fixo).html
│   │       ├── Lista - Livros Para Ler (Fixo).json
│   │       ├── Lista de coisas para fazer antes de morrer.html
│   │       ├── Lista de coisas para fazer antes de morrer.json
│   │       ├── Lista de compras.html
│   │       ├── Lista de compras.json
│   │       ├── Listagem por Ordem.html
│   │       ├── Listagem por Ordem.json
│   │       ├── Liste aqui - Todos os efeitos da Cannabis.html
│   │       ├── Liste aqui - Todos os efeitos da Cannabis.json
│   │       ├── Livros_.html
│   │       ├── Livros_.json
│   │       ├── Low Food Intake.html
│   │       ├── Low Food Intake.json
│   │       ├── LST.html
│   │       ├── LST.json
│   │       ├── MacGyver DVD Project.html
│   │       ├── MacGyver DVD Project.json
│   │       ├── Macro.html
│   │       ├── Macro.json
│   │       ├── Magnesium Deficiency Takes 3 Months to Significant.html
│   │       ├── Magnesium Deficiency Takes 3 Months to Significant.json
│   │       ├── Maju.html
│   │       ├── Maju.json
│   │       ├── Maladaptive Thoughts.html
│   │       ├── Maladaptive Thoughts.json
│   │       ├── Manifesto - 04_02_21.html
│   │       ├── Manifesto - 04_02_21.json
│   │       ├── Manooo, a Allice tá grávida!!!.html
│   │       ├── Manooo, a Allice tá grávida!!!.json
│   │       ├── Manteiga Caseira.html
│   │       ├── Manteiga Caseira.json
│   │       ├── Manual de Convivência.html
│   │       ├── Manual de Convivência.json
│   │       ├── Manutenção Mensal do PC_.html
│   │       ├── Manutenção Mensal do PC_.json
│   │       ├── Matador de Passarinho - Rogério Skylab.html
│   │       ├── Matador de Passarinho - Rogério Skylab.json
│   │       ├── Meditação_.html
│   │       ├── Meditação_.json
│   │       ├── Meditações - Marco Aurélio_.html
│   │       ├── Meditações - Marco Aurélio_.json
│   │       ├── Meia Kendall (Masculina) - Medidas P_ Compra_.html
│   │       ├── Meia Kendall (Masculina) - Medidas P_ Compra_.json
│   │       ├── Melhorar_ CAPA 1.html
│   │       ├── Melhorar_ CAPA 1.json
│   │       ├── Melhorias Futuras - Grow e horta (Fixo).html
│   │       ├── Melhorias Futuras - Grow e horta (Fixo).json
│   │       ├── Melhorias Futuras - Grow.html
│   │       ├── Melhorias Futuras - Grow.json
│   │       ├── Mensagem que mandei._.html
│   │       ├── Mensagem que mandei._.json
│   │       ├── Metas 2021_.html
│   │       ├── Metas 2021_.json
│   │       ├── Metas 2022_.html
│   │       ├── Metas 2022_.json
│   │       ├── Metas Trimestrais - 2023.html
│   │       ├── Metas Trimestrais - 2023.json
│   │       ├── Metformin - PKD_.html
│   │       ├── Metformin - PKD_.json
│   │       ├── Meus Interesses e Hobbies.html
│   │       ├── Meus Interesses e Hobbies.json
│   │       ├── Meus motivos_.html
│   │       ├── Meus motivos_.json
│   │       ├── Minhas principais causas de Ansiedade.html
│   │       ├── Minhas principais causas de Ansiedade.json
│   │       ├── Mochileiros.html
│   │       ├── Mochileiros.json
│   │       ├── Money(1).html
│   │       ├── Money(1).json
│   │       ├── Money.html
│   │       ├── Money.json
│   │       ├── Monthly Themes.html
│   │       ├── Monthly Themes.json
│   │       ├── Monthly To Do List - Setembro_.html
│   │       ├── Monthly To Do List - Setembro_.json
│   │       ├── Motivos - NoFap.html
│   │       ├── Motivos - NoFap.json
│   │       ├── Motivos - Quitting Weed (06_04).html
│   │       ├── Motivos - Quitting Weed (06_04).json
│   │       ├── Motivos para sair.html
│   │       ├── Motivos para sair.json
│   │       ├── Motorhome - Estimativa.html
│   │       ├── Motorhome - Estimativa.json
│   │       ├── Motorhome_.html
│   │       ├── Motorhome_.json
│   │       ├── Movies High.html
│   │       ├── Movies High.json
│   │       ├── Movimento FIRE.html
│   │       ├── Movimento FIRE.json
│   │       ├── Mudanças - Keto.html
│   │       ├── Mudanças - Keto.json
│   │       ├── My Darling.._.html
│   │       ├── My Darling.._.json
│   │       ├── My Marbles = My Judgement.html
│   │       ├── My Marbles = My Judgement.json
│   │       ├── My Meds - Enzymes.html
│   │       ├── My Meds - Enzymes.json
│   │       ├── MY TOP 5.html
│   │       ├── MY TOP 5.json
│   │       ├── Máximo Potencial.html
│   │       ├── Máximo Potencial.json
│   │       ├── Mãe - Tenha todas receitas no SÁBADO e tudo compra.html
│   │       ├── Mãe - Tenha todas receitas no SÁBADO e tudo compra.json
│   │       ├── Mãe_.html
│   │       ├── Mãe_.json
│   │       ├── Nas bordas da linha._.html
│   │       ├── Nas bordas da linha._.json
│   │       ├── Natal - Comidas.html
│   │       ├── Natal - Comidas.json
│   │       ├── Need to do_.html
│   │       ├── Need to do_.json
│   │       ├── Nevralgex - Ação nas Enzimas.html
│   │       ├── Nevralgex - Ação nas Enzimas.json
│   │       ├── New Keto minimalistic_.html
│   │       ├── New Keto minimalistic_.json
│   │       ├── New Obsessions Every Week.html
│   │       ├── New Obsessions Every Week.json
│   │       ├── New Reddit Acount.html
│   │       ├── New Reddit Acount.json
│   │       ├── New researches.html
│   │       ├── New researches.json
│   │       ├── Nicotina - Atualização 13_07_21.html
│   │       ├── Nicotina - Atualização 13_07_21.json
│   │       ├── Nicotina - Pastilha (Nootrópico).html
│   │       ├── Nicotina - Pastilha (Nootrópico).json
│   │       ├── Nicotina - Plano atual - 15_04.html
│   │       ├── Nicotina - Plano atual - 15_04.json
│   │       ├── nicotina.html
│   │       ├── nicotina.json
│   │       ├── Night Movie.html
│   │       ├── Night Movie.json
│   │       ├── No Poo.html
│   │       ├── No Poo.json
│   │       ├── No weed - Day #1.html
│   │       ├── No weed - Day #1.json
│   │       ├── No Weed - Dosagens tomadas de Hidroxizina (mês 04_.html
│   │       ├── No Weed - Dosagens tomadas de Hidroxizina (mês 04_.json
│   │       ├── No Weed - Notas.html
│   │       ├── No Weed - Notas.json
│   │       ├── No Weed - Notas_.html
│   │       ├── No Weed - Notas_.json
│   │       ├── NoFap.html
│   │       ├── NoFap.json
│   │       ├── Nootrópicos - Lista.html
│   │       ├── Nootrópicos - Lista.json
│   │       ├── Normalização.html
│   │       ├── Normalização.json
│   │       ├── Normas de Consumo.html
│   │       ├── Normas de Consumo.json
│   │       ├── Nova Regra.html
│   │       ├── Nova Regra.json
│   │       ├── Novas Etapas - 28_11_20.html
│   │       ├── Novas Etapas - 28_11_20.json
│   │       ├── Novas Substâncias_.html
│   │       ├── Novas Substâncias_.json
│   │       ├── Novelty enhancement!.html
│   │       ├── Novelty enhancement!.json
│   │       ├── Nubank.html
│   │       ├── Nubank.json
│   │       ├── Nutmeg.html
│   │       ├── Nutmeg.json
│   │       ├── NÃO LEIA ATÉ 27 DE OUTUBRO DE 2022.html
│   │       ├── NÃO LEIA ATÉ 27 DE OUTUBRO DE 2022.json
│   │       ├── Não me deixe esquecer!.html
│   │       ├── Não me deixe esquecer!.json
│   │       ├── Não sentes que existe.html
│   │       ├── Não sentes que existe.json
│   │       ├── O amor há de nos salvar._.html
│   │       ├── O amor há de nos salvar._.json
│   │       ├── O homem revoltado.html
│   │       ├── O homem revoltado.json
│   │       ├── O livro dos pensamentos.html
│   │       ├── O livro dos pensamentos.json
│   │       ├── O Mito de Sísifo.html
│   │       ├── O Mito de Sísifo.json
│   │       ├── O que eu quero e o que preciso fazer - 01_10_21.html
│   │       ├── O que eu quero e o que preciso fazer - 01_10_21.json
│   │       ├── O que farei nos próximos dias_.html
│   │       ├── O que farei nos próximos dias_.json
│   │       ├── O que fazer junto com Keto.html
│   │       ├── O que fazer junto com Keto.json
│   │       ├── O que mais quero juntar.html
│   │       ├── O que mais quero juntar.json
│   │       ├── O que quero tratar.html
│   │       ├── O que quero tratar.json
│   │       ├── O que você quer atingir pra sair do emprego_.html
│   │       ├── O que você quer atingir pra sair do emprego_.json
│   │       ├── O que, de fato, sou_.html
│   │       ├── O que, de fato, sou_.json
│   │       ├── O Sol Nasce ao Leste_.html
│   │       ├── O Sol Nasce ao Leste_.json
│   │       ├── Objetivo_ Uma Pessoa Melhor.html
│   │       ├── Objetivo_ Uma Pessoa Melhor.json
│   │       ├── Objetivos concretos.html
│   │       ├── Objetivos concretos.json
│   │       ├── Ondansetrona 8mg.html
│   │       ├── Ondansetrona 8mg.json
│   │       ├── Oneirogens.html
│   │       ├── Oneirogens.json
│   │       ├── Opções - Filmes.html
│   │       ├── Opções - Filmes.json
│   │       ├── Orfenadrina - Ação nas Enzimas.html
│   │       ├── Orfenadrina - Ação nas Enzimas.json
│   │       ├── Os Deuses Riem de Nós em Seus Céus_.html
│   │       ├── Os Deuses Riem de Nós em Seus Céus_.json
│   │       ├── Outubro - 2022.html
│   │       ├── Outubro - 2022.json
│   │       ├── Outubro - Ordem.html
│   │       ├── Outubro - Ordem.json
│   │       ├── Pai.html
│   │       ├── Pai.json
│   │       ├── Pai_.html
│   │       ├── Pai_.json
│   │       ├── Panqueca Vegana.html
│   │       ├── Panqueca Vegana.json
│   │       ├── Para mais filmes_.html
│   │       ├── Para mais filmes_.json
│   │       ├── PARAR COM WEED - DOMINGO.html
│   │       ├── PARAR COM WEED - DOMINGO.json
│   │       ├── Past memories.html
│   │       ├── Past memories.json
│   │       ├── Pastilha de Nicotina - 07_09_21.html
│   │       ├── Pastilha de Nicotina - 07_09_21.json
│   │       ├── Pay Me Motherfucker!.html
│   │       ├── Pay Me Motherfucker!.json
│   │       ├── Paz II.html
│   │       ├── Paz II.json
│   │       ├── Paz!.html
│   │       ├── Paz!.json
│   │       ├── Paz.html
│   │       ├── Paz.json
│   │       ├── PC - Estimativas e Check-List.html
│   │       ├── PC - Estimativas e Check-List.json
│   │       ├── Pc com folga_.html
│   │       ├── Pc com folga_.json
│   │       ├── PC(1).html
│   │       ├── PC(1).json
│   │       ├── PC.html
│   │       ├── PC.json
│   │       ├── Pegue Sertralina.html
│   │       ├── Pegue Sertralina.json
│   │       ├── Pendências.html
│   │       ├── Pendências.json
│   │       ├── Pense com Voz!.html
│   │       ├── Pense com Voz!.json
│   │       ├── Pequenas mudanças que vão me incentivar a continua.html
│   │       ├── Pequenas mudanças que vão me incentivar a continua.json
│   │       ├── Perfil de Interesses.html
│   │       ├── Perfil de Interesses.json
│   │       ├── Pergunta pra Maju.html
│   │       ├── Pergunta pra Maju.json
│   │       ├── Perguntas para aprofundar sua amizade.html
│   │       ├── Perguntas para aprofundar sua amizade.json
│   │       ├── PERIGO_ Aspirina com Gengibre!.html
│   │       ├── PERIGO_ Aspirina com Gengibre!.json
│   │       ├── Pesos caseiros.html
│   │       ├── Pesos caseiros.json
│   │       ├── Pesquisas.html
│   │       ├── Pesquisas.json
│   │       ├── Pesquise (tem na caixa d_água).html
│   │       ├── Pesquise (tem na caixa d_água).json
│   │       ├── Petz - Conta no App.html
│   │       ├── Petz - Conta no App.json
│   │       ├── pic pay.html
│   │       ├── pic pay.json
│   │       ├── PIHIM - Problems I Have In Mind (05_12_21).html
│   │       ├── PIHIM - Problems I Have In Mind (05_12_21).json
│   │       ├── PIN WHATSAPP.html
│   │       ├── PIN WHATSAPP.json
│   │       ├── PIS.html
│   │       ├── PIS.json
│   │       ├── Planejamento de Consumo_ Cannabis (18_04).html
│   │       ├── Planejamento de Consumo_ Cannabis (18_04).json
│   │       ├── Planner_.html
│   │       ├── Planner_.json
│   │       ├── Plano - Em forma (07_02).html
│   │       ├── Plano - Em forma (07_02).json
│   │       ├── Plano - Sair.html
│   │       ├── Plano - Sair.json
│   │       ├── Plano de sono - Rádio-Relógio.html
│   │       ├── Plano de sono - Rádio-Relógio.json
│   │       ├── Plano.html
│   │       ├── Plano.json
│   │       ├── Planos alternativos.html
│   │       ├── Planos alternativos.json
│   │       ├── Planos futuros - 21_11_20.html
│   │       ├── Planos futuros - 21_11_20.json
│   │       ├── Planos Weed.html
│   │       ├── Planos Weed.json
│   │       ├── Pochete - papel higiênico calvo.html
│   │       ├── Pochete - papel higiênico calvo.json
│   │       ├── Pode pegar mais risperidona_.html
│   │       ├── Pode pegar mais risperidona_.json
│   │       ├── PORRA ISSO É MUITO BOMMM!.html
│   │       ├── PORRA ISSO É MUITO BOMMM!.json
│   │       ├── Possibilidades - Off Label_.html
│   │       ├── Possibilidades - Off Label_.json
│   │       ├── Possibilidades de Filmes.html
│   │       ├── Possibilidades de Filmes.json
│   │       ├── Possibilidades_.html
│   │       ├── Possibilidades_.json
│   │       ├── Possible nicknames.html
│   │       ├── Possible nicknames.json
│   │       ├── Possíveis filmes.html
│   │       ├── Possíveis filmes.json
│   │       ├── Possível Desmame Futuro - Sertralina.html
│   │       ├── Possível Desmame Futuro - Sertralina.json
│   │       ├── Post achado no Reddit_ _Desenrolar remédios sem re.html
│   │       ├── Post achado no Reddit_ _Desenrolar remédios sem re.json
│   │       ├── Poá - Diazepam 5mg.html
│   │       ├── Poá - Diazepam 5mg.json
│   │       ├── Pra ser igual antes_.html
│   │       ├── Pra ser igual antes_.json
│   │       ├── Pra voltar a comer_.html
│   │       ├── Pra voltar a comer_.json
│   │       ├── Pratos simples - Keto.html
│   │       ├── Pratos simples - Keto.json
│   │       ├── Preciso - Lista de Materiais para Projetos Futuros.html
│   │       ├── Preciso - Lista de Materiais para Projetos Futuros.json
│   │       ├── Preciso ir atrás.html
│   │       ├── Preciso ir atrás.json
│   │       ├── Prendam-me em mim._.html
│   │       ├── Prendam-me em mim._.json
│   │       ├── Preparativos_ Bupropiona.html
│   │       ├── Preparativos_ Bupropiona.json
│   │       ├── Pressão.html
│   │       ├── Pressão.json
│   │       ├── Probably the tiniest I_ve ever done.html
│   │       ├── Probably the tiniest I_ve ever done.json
│   │       ├── Produtividade.html
│   │       ├── Produtividade.json
│   │       ├── Programações percebidas_ Lembranças de infância.html
│   │       ├── Programações percebidas_ Lembranças de infância.json
│   │       ├── Project new phone.html
│   │       ├── Project new phone.json
│   │       ├── Projeto Minimalista.html
│   │       ├── Projeto Minimalista.json
│   │       ├── Projeto PC de volta.html
│   │       ├── Projeto PC de volta.json
│   │       ├── Projeto_ Declutter - Drive_.html
│   │       ├── Projeto_ Declutter - Drive_.json
│   │       ├── Pré-crise - 23_10_22.html
│   │       ├── Pré-crise - 23_10_22.json
│   │       ├── Próximos Pagamentos.html
│   │       ├── Próximos Pagamentos.json
│   │       ├── Próximos passos (saúde).html
│   │       ├── Próximos passos (saúde).json
│   │       ├── Próximos passos(1).html
│   │       ├── Próximos passos(1).json
│   │       ├── Próximos passos(2).html
│   │       ├── Próximos passos(2).json
│   │       ├── Próximos passos(3).html
│   │       ├── Próximos passos(3).json
│   │       ├── Próximos Passos.html
│   │       ├── Próximos Passos.json
│   │       ├── Pão Cetogênico - Sementes de Linhaça! (_4g no pão_.html
│   │       ├── Pão Cetogênico - Sementes de Linhaça! (_4g no pão_.json
│   │       ├── Pão Nuvem - Só usa clara! Bate na batedeira e mold.html
│   │       ├── Pão Nuvem - Só usa clara! Bate na batedeira e mold.json
│   │       ├── Quando parar - Próxima vez.html
│   │       ├── Quando parar - Próxima vez.json
│   │       ├── Quando Sair.html
│   │       ├── Quando Sair.json
│   │       ├── Quanto consigo ler em 1 semana.html
│   │       ├── Quanto consigo ler em 1 semana.json
│   │       ├── Quarto.html
│   │       ├── Quarto.json
│   │       ├── Que cena aconchegante.html
│   │       ├── Que cena aconchegante.json
│   │       ├── Quem vai saber que é implante_.html
│   │       ├── Quem vai saber que é implante_.json
│   │       ├── Quero fazer(1).html
│   │       ├── Quero fazer(1).json
│   │       ├── Quero fazer.html
│   │       ├── Quero fazer.json
│   │       ├── Quero utilizar em 2021.html
│   │       ├── Quero utilizar em 2021.json
│   │       ├── Questions and Answers_ PC.html
│   │       ├── Questions and Answers_ PC.json
│   │       ├── Quit - Plan.html
│   │       ├── Quit - Plan.json
│   │       ├── Quit Caffeine.html
│   │       ├── Quit Caffeine.json
│   │       ├── Quit Snow - Doable plan.html
│   │       ├── Quit Snow - Doable plan.json
│   │       ├── Quit Weed.html
│   │       ├── Quit Weed.json
│   │       ├── Quitting Snow Plan.html
│   │       ├── Quitting Snow Plan.json
│   │       ├── R$ 1.078,90.html
│   │       ├── R$ 1.078,90.json
│   │       ├── R$ 5.000,00(1).html
│   │       ├── R$ 5.000,00(1).json
│   │       ├── R$ 5.000,00.html
│   │       ├── R$ 5.000,00.json
│   │       ├── R.L.M.html
│   │       ├── R.L.M.json
│   │       ├── Ramo ladrão germina e dá frutos muito rápido!.html
│   │       ├── Ramo ladrão germina e dá frutos muito rápido!.json
│   │       ├── Rat Maze.html
│   │       ├── Rat Maze.json
│   │       ├── Re-Ativar Facebook.html
│   │       ├── Re-Ativar Facebook.json
│   │       ├── Re-live_.html
│   │       ├── Re-live_.json
│   │       ├── Re-Vegging - Manter vegetando após a colheita.html
│   │       ├── Re-Vegging - Manter vegetando após a colheita.json
│   │       ├── Realização Premeditada_.html
│   │       ├── Realização Premeditada_.json
│   │       ├── Receita de guacamole.html
│   │       ├── Receita de guacamole.json
│   │       ├── Recheios para Pizza Vegana.html
│   │       ├── Recheios para Pizza Vegana.json
│   │       ├── Recriei o Grow fora do guarda-roupinhas.html
│   │       ├── Recriei o Grow fora do guarda-roupinhas.json
│   │       ├── Reddit - Desabafos.html
│   │       ├── Reddit - Desabafos.json
│   │       ├── Reflexive Day - Terça ou Quarta.html
│   │       ├── Reflexive Day - Terça ou Quarta.json
│   │       ├── Reflita e Responda (Autoterapia Stoned) - Fixo_.html
│   │       ├── Reflita e Responda (Autoterapia Stoned) - Fixo_.json
│   │       ├── Regras de Consumo - Weed.html
│   │       ├── Regras de Consumo - Weed.json
│   │       ├── Reinforcement - Nicotine Activities.html
│   │       ├── Reinforcement - Nicotine Activities.json
│   │       ├── Relationship between caffeine intake and autosomal.html
│   │       ├── Relationship between caffeine intake and autosomal.json
│   │       ├── Relato - 17_02_21.html
│   │       ├── Relato - 17_02_21.json
│   │       ├── remember XD.html
│   │       ├── remember XD.json
│   │       ├── Remember.html
│   │       ├── Remember.json
│   │       ├── reminder.html
│   │       ├── reminder.json
│   │       ├── Reminders.html
│   │       ├── Reminders.json
│   │       ├── Replanejamento_ Uso esporádico de Cannabis.html
│   │       ├── Replanejamento_ Uso esporádico de Cannabis.json
│   │       ├── Ressurja, minha querida_.html
│   │       ├── Ressurja, minha querida_.json
│   │       ├── Results of the 2017 Nootropics Survey.html
│   │       ├── Results of the 2017 Nootropics Survey.json
│   │       ├── Retrospectiva em DVD.html
│   │       ├── Retrospectiva em DVD.json
│   │       ├── Reverse Alcohol Damage.html
│   │       ├── Reverse Alcohol Damage.json
│   │       ├── RG(1).html
│   │       ├── RG(1).json
│   │       ├── RG.html
│   │       ├── RG.json
│   │       ├── Rh. M_.html
│   │       ├── Rh. M_.json
│   │       ├── Rheny_.html
│   │       ├── Rheny_.json
│   │       ├── Ritalina para ADHD.html
│   │       ├── Ritalina para ADHD.json
│   │       ├── Ritmoneuran.html
│   │       ├── Ritmoneuran.json
│   │       ├── Ritmoneuran_.html
│   │       ├── Ritmoneuran_.json
│   │       ├── Rosmarinic Acid Content in Plants.html
│   │       ├── Rosmarinic Acid Content in Plants.json
│   │       ├── Roteiro - 05_08_21.html
│   │       ├── Roteiro - 05_08_21.json
│   │       ├── Roteiro - Sexta ✔.html
│   │       ├── Roteiro - Sexta ✔.json
│   │       ├── Roteiro - SIGA.html
│   │       ├── Roteiro - SIGA.json
│   │       ├── Roteiro Alimentar (1 semana).html
│   │       ├── Roteiro Alimentar (1 semana).json
│   │       ├── Roteiro de ação - SSD.html
│   │       ├── Roteiro de ação - SSD.json
│   │       ├── Roteiro de estudos.html
│   │       ├── Roteiro de estudos.json
│   │       ├── Roteiro de Exercícios.html
│   │       ├── Roteiro de Exercícios.json
│   │       ├── Roteiro de Novembro (2021).html
│   │       ├── Roteiro de Novembro (2021).json
│   │       ├── Roteiro de planos.html
│   │       ├── Roteiro de planos.json
│   │       ├── Rotina atual.html
│   │       ├── Rotina atual.json
│   │       ├── Rotina Perfeita - De boas.html
│   │       ├── Rotina Perfeita - De boas.json
│   │       ├── Rotina_ Semana das 4_30 + leitura + espanhol (week.html
│   │       ├── Rotina_ Semana das 4_30 + leitura + espanhol (week.json
│   │       ├── Rotinas Combo - A Better Life.html
│   │       ├── Rotinas Combo - A Better Life.json
│   │       ├── Rotinas.html
│   │       ├── Rotinas.json
│   │       ├── Roupas__.html
│   │       ├── Roupas__.json
│   │       ├── Same #2.html
│   │       ├── Same #2.json
│   │       ├── Script psicodélico_.html
│   │       ├── Script psicodélico_.json
│   │       ├── Se eu parar_.html
│   │       ├── Se eu parar_.json
│   │       ├── Seed Starter.html
│   │       ├── Seed Starter.json
│   │       ├── Segunda-Feira.html
│   │       ├── Segunda-Feira.json
│   │       ├── Self-Improvement (Pare para refletir_aprendizados).html
│   │       ├── Self-Improvement (Pare para refletir_aprendizados).json
│   │       ├── Semana 1(1).html
│   │       ├── Semana 1(1).json
│   │       ├── Semana 1, fazer rotinas alternadas.html
│   │       ├── Semana 1, fazer rotinas alternadas.json
│   │       ├── Semana 1.html
│   │       ├── Semana 1.json
│   │       ├── Semana 2 - (31_08-06_09).html
│   │       ├── Semana 2 - (31_08-06_09).json
│   │       ├── Semana 3 - (31_08-06_09).html
│   │       ├── Semana 3 - (31_08-06_09).json
│   │       ├── Semana 3 - Dia 07_09 - 13_09.html
│   │       ├── Semana 3 - Dia 07_09 - 13_09.json
│   │       ├── Semana 4 - Dia 14_09 - 20_09.html
│   │       ├── Semana 4 - Dia 14_09 - 20_09.json
│   │       ├── Semana 5 - 21_09 - 27_09.html
│   │       ├── Semana 5 - 21_09 - 27_09.json
│   │       ├── Semana 6 - 28_09 - 04_10.html
│   │       ├── Semana 6 - 28_09 - 04_10.json
│   │       ├── Semana Cinema em Casa.html
│   │       ├── Semana Cinema em Casa.json
│   │       ├── Semana da Leitura_ 1 Livro Por Dia.html
│   │       ├── Semana da Leitura_ 1 Livro Por Dia.json
│   │       ├── Semana do Natal - 2021.html
│   │       ├── Semana do Natal - 2021.json
│   │       ├── Semana do Natal - 2022.html
│   │       ├── Semana do Natal - 2022.json
│   │       ├── Senha Itaú Cartão Salário.html
│   │       ├── Senha Itaú Cartão Salário.json
│   │       ├── Sertralina - Aumento (23_05).html
│   │       ├── Sertralina - Aumento (23_05).json
│   │       ├── Sertraline Increases Bupropion metabolism!.html
│   │       ├── Sertraline Increases Bupropion metabolism!.json
│   │       ├── Sexta e Sábado - 09_10 - 10_10.html
│   │       ├── Sexta e Sábado - 09_10 - 10_10.json
│   │       ├── Sexta-Feira 13 (13_08_21).html
│   │       ├── Sexta-Feira 13 (13_08_21).json
│   │       ├── She.html
│   │       ├── She.json
│   │       ├── ShowerThoughts.html
│   │       ├── ShowerThoughts.json
│   │       ├── Skate.html
│   │       ├── Skate.json
│   │       ├── SLEEP TIME.html
│   │       ├── SLEEP TIME.json
│   │       ├── Smoking Chamomile Experiment - 28_11.html
│   │       ├── Smoking Chamomile Experiment - 28_11.json
│   │       ├── Smoking Lemon Balm_.html
│   │       ├── Smoking Lemon Balm_.json
│   │       ├── Snuff - Plano de Parada.html
│   │       ├── Snuff - Plano de Parada.json
│   │       ├── Sober Me Project.html
│   │       ├── Sober Me Project.json
│   │       ├── Sober Week.html
│   │       ├── Sober Week.json
│   │       ├── Sobre a coragem.html
│   │       ├── Sobre a coragem.json
│   │       ├── Sobre as mentiras e perrengues.._.html
│   │       ├── Sobre as mentiras e perrengues.._.json
│   │       ├── Sobre como se manter na prática.html
│   │       ├── Sobre como se manter na prática.json
│   │       ├── Sobre Se Exercitar Diariamente - 10_07.html
│   │       ├── Sobre Se Exercitar Diariamente - 10_07.json
│   │       ├── Sobriedade - Minha rotina_.html
│   │       ├── Sobriedade - Minha rotina_.json
│   │       ├── Solo para Cannabis_.html
│   │       ├── Solo para Cannabis_.json
│   │       ├── Something de A à Z.html
│   │       ├── Something de A à Z.json
│   │       ├── SongsSheHears.html
│   │       ├── SongsSheHears.json
│   │       ├── Sonho - Kombi.html
│   │       ├── Sonho - Kombi.json
│   │       ├── Sonho Perturbador - 29_08.html
│   │       ├── Sonho Perturbador - 29_08.json
│   │       ├── Sonhos, desejos e preços.html
│   │       ├── Sonhos, desejos e preços.json
│   │       ├── Spike.html
│   │       ├── Spike.json
│   │       ├── SSD! Compre (190 reais em dois meses).html
│   │       ├── SSD! Compre (190 reais em dois meses).json
│   │       ├── State-dependent memory.html
│   │       ├── State-dependent memory.json
│   │       ├── Stephanie - 04_07_22.html
│   │       ├── Stephanie - 04_07_22.json
│   │       ├── Stephanie post_.html
│   │       ├── Stephanie post_.json
│   │       ├── Stephanie. (blue hair).html
│   │       ├── Stephanie. (blue hair).json
│   │       ├── Strelec.html
│   │       ├── Strelec.json
│   │       ├── Substâncias para Dormir.html
│   │       ├── Substâncias para Dormir.json
│   │       ├── Suco Verde - Do it!.html
│   │       ├── Suco Verde - Do it!.json
│   │       ├── Suplemento natural.html
│   │       ├── Suplemento natural.json
│   │       ├── Sweech - Ficheiros partilhados.html
│   │       ├── Sweech - Ficheiros partilhados.json
│   │       ├── Sábado_.html
│   │       ├── Sábado_.json
│   │       ├── Tabela de Gastos - Weed (Fixado).html
│   │       ├── Tabela de Gastos - Weed (Fixado).json
│   │       ├── Talco Caseiro _).html
│   │       ├── Talco Caseiro _).json
│   │       ├── Taper off - Lamotrigina_.html
│   │       ├── Taper off - Lamotrigina_.json
│   │       ├── Tea, book and minecraft.html
│   │       ├── Tea, book and minecraft.json
│   │       ├── Tempo para concluir.html
│   │       ├── Tempo para concluir.json
│   │       ├── Tentativa vã - Parte 13.html
│   │       ├── Tentativa vã - Parte 13.json
│   │       ├── Ter menos, Ser mais.html
│   │       ├── Ter menos, Ser mais.json
│   │       ├── Ter te perdido foi meu ponto final_.html
│   │       ├── Ter te perdido foi meu ponto final_.json
│   │       ├── Ter todo mês.html
│   │       ├── Ter todo mês.json
│   │       ├── Teste de função renal - prognóstico baseado em exa.html
│   │       ├── Teste de função renal - prognóstico baseado em exa.json
│   │       ├── Texto Antigo Modificado 1.html
│   │       ├── Texto Antigo Modificado 1.json
│   │       ├── THE BIG MEMORY BOOK.html
│   │       ├── THE BIG MEMORY BOOK.json
│   │       ├── The Big To-Do.html
│   │       ├── The Big To-Do.json
│   │       ├── The Sims 3 Tweaks.html
│   │       ├── The Sims 3 Tweaks.json
│   │       ├── There_s no reason why not learn about it..._.html
│   │       ├── There_s no reason why not learn about it..._.json
│   │       ├── Things I Need to Do.html
│   │       ├── Things I Need to Do.json
│   │       ├── Things to do Stoned.html
│   │       ├── Things to do Stoned.json
│   │       ├── This one is delicious!!!.html
│   │       ├── This one is delicious!!!.json
│   │       ├── This way of thinking gives peace.html
│   │       ├── This way of thinking gives peace.json
│   │       ├── Tintura de Alecrim.html
│   │       ├── Tintura de Alecrim.json
│   │       ├── Tintura de Cannabis.html
│   │       ├── Tintura de Cannabis.json
│   │       ├── Tintura de Maracujá (Passiflora Edulis).html
│   │       ├── Tintura de Maracujá (Passiflora Edulis).json
│   │       ├── Tintura de Melissa.html
│   │       ├── Tintura de Melissa.json
│   │       ├── Tintura de Mulungu.html
│   │       ├── Tintura de Mulungu.json
│   │       ├── Tintura de Valeriana.html
│   │       ├── Tintura de Valeriana.json
│   │       ├── Tinturas(1).html
│   │       ├── Tinturas(1).json
│   │       ├── Tinturas.html
│   │       ├── Tinturas.json
│   │       ├── To bike high.html
│   │       ├── To bike high.json
│   │       ├── To Do - 07_08 e 08_08.html
│   │       ├── To Do - 07_08 e 08_08.json
│   │       ├── To do - 25-26_06.html
│   │       ├── To do - 25-26_06.json
│   │       ├── To do - amanhã - 10_06.html
│   │       ├── To do - amanhã - 10_06.json
│   │       ├── To Do - Christmas.html
│   │       ├── To Do - Christmas.json
│   │       ├── To do - Weekend 06_06 e 07_06.html
│   │       ├── To do - Weekend 06_06 e 07_06.json
│   │       ├── To do High.html
│   │       ├── To do High.json
│   │       ├── To Do List - Mês 11 até Mês 12 (2021).html
│   │       ├── To Do List - Mês 11 até Mês 12 (2021).json
│   │       ├── To Do List 24_09 - 25_09 - 26_09.html
│   │       ├── To Do List 24_09 - 25_09 - 26_09.json
│   │       ├── To Do Semanal 25_10 - 31_10.html
│   │       ├── To Do Semanal 25_10 - 31_10.json
│   │       ├── To Do Sober.html
│   │       ├── To Do Sober.json
│   │       ├── To do.html
│   │       ├── To do.json
│   │       ├── To get ritalin (Don_t mention it! Try to get presc.html
│   │       ├── To get ritalin (Don_t mention it! Try to get presc.json
│   │       ├── To quit.html
│   │       ├── To quit.json
│   │       ├── Todos os Self-Improvements Que Achei Útil.html
│   │       ├── Todos os Self-Improvements Que Achei Útil.json
│   │       ├── Toldo - Faça (Melhorias) - DONE (21_04).html
│   │       ├── Toldo - Faça (Melhorias) - DONE (21_04).json
│   │       ├── top list.html
│   │       ├── top list.json
│   │       ├── Trabalho.html
│   │       ├── Trabalho.json
│   │       ├── Track.html
│   │       ├── Track.json
│   │       ├── Troca de Receita - Bupropiona(1).html
│   │       ├── Troca de Receita - Bupropiona(1).json
│   │       ├── Troca de Receita - Bupropiona(2).html
│   │       ├── Troca de Receita - Bupropiona(2).json
│   │       ├── Troca de Receita - Bupropiona.html
│   │       ├── Troca de Receita - Bupropiona.json
│   │       ├── Troca de Receita - Diazepam e Sertralina.html
│   │       ├── Troca de Receita - Diazepam e Sertralina.json
│   │       ├── Troca de Receita - Diazepam.html
│   │       ├── Troca de Receita - Diazepam.json
│   │       ├── Troca de Receita - Sertralina(1).html
│   │       ├── Troca de Receita - Sertralina(1).json
│   │       ├── Troca de receita - Sertralina(2).html
│   │       ├── Troca de receita - Sertralina(2).json
│   │       ├── Troca de Receita - Sertralina.html
│   │       ├── Troca de Receita - Sertralina.json
│   │       ├── Troca de Receita.html
│   │       ├── Troca de Receita.json
│   │       ├── Trocar Receita - Bupropiona.html
│   │       ├── Trocar Receita - Bupropiona.json
│   │       ├── Trocar receita - Bupropiona_.html
│   │       ├── Trocar receita - Bupropiona_.json
│   │       ├── Trocar receita - Diazepam(1).html
│   │       ├── Trocar receita - Diazepam(1).json
│   │       ├── Trocar receita - Diazepam(2).html
│   │       ├── Trocar receita - Diazepam(2).json
│   │       ├── Trocar receita - Diazepam(3).html
│   │       ├── Trocar receita - Diazepam(3).json
│   │       ├── Trocar Receita - Diazepam.html
│   │       ├── Trocar Receita - Diazepam.json
│   │       ├── Trocar Receita - Sertralina_.html
│   │       ├── Trocar Receita - Sertralina_.json
│   │       ├── Troque Receita - Sertralina.html
│   │       ├── Troque Receita - Sertralina.json
│   │       ├── Trying to get Diazepam (1º Try)  _.html
│   │       ├── Trying to get Diazepam (1º Try)  _.json
│   │       ├── Tudo de Gatos.html
│   │       ├── Tudo de Gatos.json
│   │       ├── Tudo que encontrei sobre Betahistine.html
│   │       ├── Tudo que encontrei sobre Betahistine.json
│   │       ├── Tudo que quero comprar (Lista Definitiva).html
│   │       ├── Tudo que quero comprar (Lista Definitiva).json
│   │       ├── Tweaks for games booster.html
│   │       ├── Tweaks for games booster.json
│   │       ├── Técnicas para diminuir a irritabilidade.html
│   │       ├── Técnicas para diminuir a irritabilidade.json
│   │       ├── Tédio._.html
│   │       ├── Tédio._.json
│   │       ├── Um amor de múmia.html
│   │       ├── Um amor de múmia.json
│   │       ├── Um app via wi-fi que dê para desligar o PC de long.html
│   │       ├── Um app via wi-fi que dê para desligar o PC de long.json
│   │       ├── Urgente_.html
│   │       ├── Urgente_.json
│   │       ├── Vascular.html
│   │       ├── Vascular.json
│   │       ├── Vasos inusitados.html
│   │       ├── Vasos inusitados.json
│   │       ├── Vem ser minha_.html
│   │       ├── Vem ser minha_.json
│   │       ├── Vender ovos.html
│   │       ├── Vender ovos.json
│   │       ├── Verdades para conseguir Ritalina.html
│   │       ├── Verdades para conseguir Ritalina.json
│   │       ├── VI _ IX _ MMXXII.html
│   │       ├── VI _ IX _ MMXXII.json
│   │       ├── Viajar(1).html
│   │       ├── Viajar(1).json
│   │       ├── Viajar.html
│   │       ├── Viajar.json
│   │       ├── Viaje!.html
│   │       ├── Viaje!.json
│   │       ├── Viminol + Ketoconazole - Enzima.html
│   │       ├── Viminol + Ketoconazole - Enzima.json
│   │       ├── VOLTA.html
│   │       ├── VOLTA.json
│   │       ├── Wanna Buy.html
│   │       ├── Wanna Buy.json
│   │       ├── Wanna Buy_.html
│   │       ├── Wanna Buy_.json
│   │       ├── Wanna Do High.html
│   │       ├── Wanna Do High.json
│   │       ├── Want to do.html
│   │       ├── Want to do.json
│   │       ├── Watch with mom.html
│   │       ├── Watch with mom.json
│   │       ├── WATCH! Coisa de Nerd ✓.html
│   │       ├── WATCH! Coisa de Nerd ✓.json
│   │       ├── Watched - Movie Day.html
│   │       ├── Watched - Movie Day.json
│   │       ├── Wean Off.html
│   │       ├── Wean Off.json
│   │       ├── What about Minimalism_.html
│   │       ├── What about Minimalism_.json
│   │       ├── What to Say.html
│   │       ├── What to Say.json
│   │       ├── Why quit klonopin.html
│   │       ├── Why quit klonopin.json
│   │       ├── With printer_.html
│   │       ├── With printer_.json
│   │       ├── Xarope 44E.html
│   │       ├── Xarope 44E.json
│   │       ├── XI.IV.XXIII.html
│   │       ├── XI.IV.XXIII.json
│   │       ├── YOU MUST STOP SMOKING! DON_T THINK TWICE.html
│   │       ├── YOU MUST STOP SMOKING! DON_T THINK TWICE.json
│   │       ├── You_re my everything._.html
│   │       ├── You_re my everything._.json
│   │       ├── Zoodles! Macarrão Keto (com um pouco de molho keto.html
│   │       ├── Zoodles! Macarrão Keto (com um pouco de molho keto.json
│   │       ├── Zíper na linha fina.html
│   │       ├── Zíper na linha fina.json
│   │       ├── À caixa_ Não se feche, imploro-te!_.html
│   │       ├── À caixa_ Não se feche, imploro-te!_.json
│   │       ├── À minha eterna Deusa._.html
│   │       ├── À minha eterna Deusa._.json
│   │       ├── À Musa Que Me Conquistou.html
│   │       ├── À Musa Que Me Conquistou.json
│   │       ├── À Vampira que Me Cativou.html
│   │       ├── À Vampira que Me Cativou.json
│   │       ├── É o Absurdismo!.html
│   │       ├── É o Absurdismo!.json
│   │       ├── É sério, preciso melhorar_.html
│   │       ├── É sério, preciso melhorar_.json
│   │       ├── Óxido Nitroso!.html
│   │       ├── Óxido Nitroso!.json
│   │       ├── Último dia - 08_11.html
│   │       └── Último dia - 08_11.json
│   ├── openai_exports/
│   │   └── TecnoResgate99-OpenAI-export.zip
│   └── whatsapp/
├── scripts/
│   ├── __init__.py
│   ├── check_core_db.py
│   ├── consolidationcandidates.py
│   ├── corebaseline.py
│   ├── export_check_daylio.py
│   ├── marksourcestable.py
│   ├── runpostkeepcloseout.py
│   └── validate.py
├── snapshot/
│   └── 01-tree.md
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── db_connection.py
│   │   ├── db_persister.py
│   │   └── schema_models.py
│   ├── parser/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── chatgpt_parser.py
│   │   ├── daylio_parser.py
│   │   └── google_keep_parser.py
│   ├── products/
│   ├── query/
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
├── BLUEPRINT.md
├── conftest.py
├── count_jsons.py
├── generate_project_map.py
├── inspect_all_jsons.py
├── inspect_conversations.py
├── inspect_json.py
├── migrate_source_id.py
├── Modelfile-qwen7b
├── README.md
└── ROADMAP.md
```

## Estatísticas

- Diretórios: **25**
- Arquivos: **6264**

### Arquivos por extensão

| Extensão | Quantidade |
|----------|-----------:|
| `(sem extensão)` | 3 |
| `.csv` | 1 |
| `.gif` | 1 |
| `.html` | 2972 |
| `.jpg` | 53 |
| `.json` | 2977 |
| `.md` | 24 |
| `.png` | 196 |
| `.py` | 31 |
| `.sql` | 1 |
| `.txt` | 1 |
| `.yaml` | 1 |
| `.yml` | 2 |
| `.zip` | 1 |
