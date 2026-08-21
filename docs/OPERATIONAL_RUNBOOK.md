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
