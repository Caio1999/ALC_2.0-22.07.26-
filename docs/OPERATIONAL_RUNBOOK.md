# ALC 2.0 OPERATIONAL RUNBOOK

## 1. Protocolo de Recuperação (Rollback/Restore)
- **PostgreSQL:** Realizar dump diário via `pg_dump`. Em caso de corrupção, restaurar via `pg_restore` em um container limpo.
- **Neo4j:** Backup via `neo4j-admin backup`.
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
G_ALC_PAUSE_01_STATUS=IN_PROGRESS
LAST_DEVELOPMENT_HEAD=3ecd6b6db064ed50f29b9b6b57307b83d889d908
LAST_CLOSED_GATE=G-MVP-SEMANTIC-01D
NEXT_CANONICAL_GATE=G-MVP-SEMANTIC-QUALITY-01
NEXT_GATE_EXECUTED=false
PAUSE_HEAD=PENDING
PAUSE_TAG=PENDING
RECOVERY_BUNDLE=PENDING
RESTORE_PROOF=PENDING
COLD_RESUME_PROOF=PENDING
```

### C. Hard Resume Boundary

Uma IA retomando deve verificar `PAUSE_HEAD`/tag/bundle quando existirem,
verificar a integridade do bundle, reconstruir ou restaurar conforme este
runbook, executar acceptance checks de retomada e consultar novamente Roadmap e
Governance. Somente então poderá considerar `NEXT_CANONICAL_GATE`. Enquanto
`G-ALC-PAUSE-01` não estiver fechado, não alegar cold-resume completo.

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

### E. Future Slice Boundary

Ambiente, raws, modelo, backup e restore serão fechados somente em slices
posteriores. Este slice não define comandos de backup ainda não validados.
