# ALC 2.0 OPERATIONAL RUNBOOK

## 1. Protocolo de Recuperação (Rollback/Restore)
- **PostgreSQL:** o mecanismo de preservação suportado é `pg_dump` online em formato custom. A recuperação é `pg_restore` em PostgreSQL limpo e compatível. A criação material do dump ocorrerá somente no Slice C; a prova de restore ocorrerá somente no Slice D.
- **Neo4j Community:** backup online não está disponível. O caminho de preservação suportado é `neo4j-admin database dump`; a database deve estar offline/não montada. A recuperação correspondente é database load em Neo4j compatível e descartável. O Slice C executará o dump offline controlado; o Slice D provará load/restore. Não há semântica de hot backup neste deployment.
- **Procedimento:** Sempre restaurar ambos para o mesmo timestamp de backup para manter a integridade referencial entre o JSONB (Postgres) e o Grafo (Neo4j).

## 2. Manutenção e Migrações
- **Imutabilidade:** O sistema é append-only. NUNCA altere registros existentes.
- **Migração de Schema:** Caso a estrutura do JSON mude, adicione um campo `schema_version` e trate a compatibilidade na camada do Parser.
- **Schema PostgreSQL novo:** suba PostgreSQL e execute `docker compose -f infra/docker-compose.yml --env-file .env --profile migrations run --rm flyway migrate`; em seguida execute `validate`. O serviço Flyway Open Source, fixado em versão, é o único caminho de DDL permanente e lê `infra/migrations/` como volume read-only.
- **Banco PostgreSQL existente:** não execute `migrate` diretamente se não houver `flyway_schema_history`. Primeiro faça backup verificado e rode `./scripts/postgres_migrations.ps1 -Action preflight`; ele só aceita a estrutura V1 conhecida, com `source_id` opcional, e não grava no banco. Com autorização operacional explícita, `./scripts/postgres_migrations.ps1 -Action adopt` executa `baseline -baselineVersion=1`, `migrate` e `validate`. Falha no preflight, checksum ou `source_id` duplicado interrompe o fluxo sem correção automática de dados.
- **Nunca:** habilitar `baselineOnMigrate`, usar `clean`/`repair`, executar a adoção contra o banco pessoal sem autorização, ou manter script paralelo de `ALTER TABLE`.
- **Logs:** Os logs estão centralizados no `docker-compose logs -f`.

## 3. Diagnóstico de Falhas
- **Falha na Ingestão:** Verificar o arquivo `ingestion.log`. Se o registro estiver como `quarantine`, analisar o `content` no PostgreSQL para identificar erros de formato no contrato JSON.
- **Falha no Query Engine:** Verificar logs de conexão Bolt entre Query Engine e Neo4j.

## 4. G-ALC-PAUSE-01 — Hibernation and Cold Resume

Este é o ponto operacional único para hibernação e cold-resume; ele é um
índice/procedimento e não substitui as fontes canônicas.

### A. Authority Map

- propósito e setup básico: `README.md`;
- arquitetura vigente: `BLUEPRINT.md`;
- estado de execução e próximo gate: `ROADMAP.md`;
- rationale e condições de reabertura: `docs/GOVERNANCE_LOG.md`;
- segurança e boundaries operacionais: `AGENTS.md`;
- fontes, raws e status de ingestão: `docs/CORPUS_INGESTION_STATUS.md`;
- restore e cold-resume: este arquivo.

### B. Current Pause Control State

```text
G_ALC_PAUSE_01_STATUS=IN_PROGRESS_DEGRADED_HIBERNATION
LAST_DEVELOPMENT_HEAD=3ecd6b6db064ed50f29b9b6b57307b83d889d908
CURRENT_PRESERVATION_HEAD=27c63504e7ce4d8174eac29b6701c45c15d85091
LAST_CLOSED_GATE=G-MVP-SEMANTIC-01D
NEXT_CANONICAL_GATE=G-MVP-SEMANTIC-QUALITY-01
NEXT_GATE_EXECUTED=FROZEN_UNTIL_COLD_RESUME
PAUSE_HEAD=PENDING
PAUSE_TAG=PENDING
RECOVERY_BUNDLE=DEGRADED_VERIFIED
POSTGRES_BACKUP=VERIFIED
NEO4J_BACKUP=MISSING_BLOCKER
MODEL_PRESERVATION=VERIFIED
RAW_CANDIDATES=VERIFIED_CANDIDATE_ONLY
GIT_PRE_FREEZE_BUNDLE=VERIFIED
CHECKSUM_VERIFICATION=PASS
RESTORE_PROOF=NOT_EXECUTED
COLD_RESUME_PROOF=NOT_EXECUTED
NEXT_ON_RESUME=NEO4J_BACKUP_REPAIR
RECOVERY_ROOT_CURRENT_MACHINE=C:\Users\Caio\Documents\ALC_PAUSE_01_RECOVERY
```

### C. Hard Resume Boundary

O locator `RECOVERY_ROOT_CURRENT_MACHINE` é metadata operacional desta máquina,
não um destino portável de recovery. Uma IA retomando não deve executar
`G-MVP-SEMANTIC-QUALITY-01` nem trabalho de feature. Deve primeiro verificar os
checksums do bundle, resolver o backup Neo4j ausente, executar o Slice D de
restore proof e completar os Slices E/F. Somente então poderá considerar
`NEXT_CANONICAL_GATE`. Enquanto `G-ALC-PAUSE-01` não estiver fechado, não alegar
cold-resume completo. O método aprovado permanece `pg_dump` custom para
PostgreSQL e `neo4j-admin database dump` offline para Neo4j Community; este
checkpoint não documenta fix especulativo de permissão.

### D. State Classes Confirmed by Preflight

- Git, documentação e migrations: base versionada/reconstruível.
- PostgreSQL e Neo4j: estado persistente que exige preservação verificada até
  que restore ou regeneração seja provado.
- raws: status de recovery não resolvido; não inferir de documentação antiga.
- artefato semântico do modelo: identidade canônica existe; caminho durável de
  recuperação material está pendente.
- config/secrets: `.env` local existe; classificação de recovery está pendente;
  nunca copiar valores secretos para documentação.
- estado derivado: regenerabilidade arquitetural não prova regenerabilidade
  operacional atual.

### E. Pause Recovery Inputs

- Python base comprovado: `3.12.10`.
- Imagens recuperáveis por RepoDigest: `pgvector/pgvector@sha256:1d533553fefe4f12e5d80c7b80622ba0c382abb5758856f52983d8789179f0fb`; `neo4j@sha256:2e7e4eea5bc1eec581a3097c018dfeb3747f3638e67a963c10554825c31c1425`; `flyway/flyway@sha256:3cc7587dcb678b67ab822984197237f84dfc65e0b19b98c52ea84d6ef8be1f4a`.
- Modelo: `intfloat/multilingual-e5-small` em `614241f622f53c4eeff9890bdc4f31cfecc418b3`, manifest material `b61c0dea1d7e8925e6bd8e1ccd46218eea8b09d96160f9971f63bd8b35a80d8b`; seus bytes entrarão no bundle externo de recovery.
- Senhas de banco são `RECREATE_VALUE`, não material de backup. [`.env.example`](../.env.example) descreve somente a forma da configuração.
- Git permanece o control plane versionado. PostgreSQL e Neo4j permanecem `MUST_BACKUP_CURRENT_STATE` até a prova de restore do Slice D.

### F. Future Slice Boundary

Ambiente, raws, modelo, backup e restore serão fechados somente em slices
posteriores. Este slice não define comandos de backup ainda não validados.
