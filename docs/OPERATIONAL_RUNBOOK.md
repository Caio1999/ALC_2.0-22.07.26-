# ALC 2.0 OPERATIONAL RUNBOOK

## 1. Protocolo de Recuperação (Rollback/Restore)
- **PostgreSQL:** o mecanismo de preservação suportado é `pg_dump` online em formato custom; o Slice C produziu e preservou o dump. A recuperação é `pg_restore` em PostgreSQL limpo e compatível; o Slice D demonstrou o restore descartável com a baseline esperada.
- **Neo4j Community:** este deployment não usa backup online. O caminho de preservação suportado é `neo4j-admin database dump`: o serviço/database canônico deve estar offline/parado durante o dump. No deployment atualmente validado, o processo administrativo usa a mesma imagem compatível e UID/GID `7474`, podendo montar temporariamente o store canônico RW somente enquanto o serviço canônico está parado; isto não autoriza `chmod`/`chown` nem mutação lógica do store. A recuperação correspondente é `neo4j-admin database load` em data volume compatível e exclusivamente descartável; nunca executar load sobre o volume canônico. O Slice C produziu o dump offline e o Slice D demonstrou load/restore descartável. Não há semântica de hot backup neste deployment.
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
G_ALC_PAUSE_01_STATUS=CLOSED_ACCEPTED
LAST_DEVELOPMENT_HEAD=3ecd6b6db064ed50f29b9b6b57307b83d889d908
LAST_CLOSED_DEVELOPMENT_GATE=G-MVP-SEMANTIC-01D
NEXT_CANONICAL_GATE=G-MVP-SEMANTIC-QUALITY-01
QUALITY_01_STATUS=NOT_EXECUTED
SLICE_E=CLOSED / ACCEPTED / PUBLISHED
SLICE_E_REVIEWED_PUBLICATION_HEAD=cb879203e51bb3ad8d2131483b54a7069889d448
SLICE_F=CLOSED_ACCEPTED_PASS
POST_PUBLICATION_STATE_SYNC_CONTENT=COMPLETE
CHECKPOINT_IDENTITY_AUTHORITY=GIT_HEAD + UPSTREAM + RECOVERY_MANIFEST + GIT_BUNDLE + SHA256SUMS + PAUSE_TAG
PAUSE_TAG_NAME=alc-pause-01
PAUSE_TAG_IDENTITY=VERIFY_EXTERNALLY
RECOVERY_COHORT=20260902
RECOVERY_BUNDLE=MATERIAL_PRESERVATION_COMPLETE
POSTGRES_BACKUP=VERIFIED
POSTGRES_RESTORE_PROOF=PASS
NEO4J_BACKUP=VERIFIED
NEO4J_RESTORE_PROOF=PASS
NEO4J_SIGNATURE_CHECK=NOT_REPRODUCED
MODEL_PRESERVATION=PRESERVED
RAW_CANDIDATES=VERIFIED_CANDIDATE_ONLY
GIT_PRE_FREEZE_BUNDLE=VERIFIED
RECOVERY_INTEGRITY=VERIFY_CURRENT_MANIFEST_BUNDLE_AND_SHA256SUMS
RESTORE_PROOF=PASS
COLD_RESUME_PROOF=PASS
RECOVERY_ROOT_CURRENT_MACHINE=C:\Users\Caio\Documents\ALC_PAUSE_01_RECOVERY
```

### C. Post-Pause Development Boundary

O locator `RECOVERY_ROOT_CURRENT_MACHINE` é metadata operacional desta máquina,
não um destino portável de recovery. A pausa está fechada e o próximo gate
canônico é `G-MVP-SEMANTIC-QUALITY-01`, que continua `NOT_EXECUTED`. Antes de
iniciá-lo após esta hibernação, aplicar a verificação mínima da seção J; não
repetir Slices C/D nem restaurar qualquer banco canônico.

### D. State Classes Confirmed by Preflight

- Git, documentação e migrations: base versionada/reconstruível.
- PostgreSQL e Neo4j: preservação material e restore descartável foram
  comprovados no cohort `20260902`; nunca restaurar sobre volumes canônicos.
- raws Daylio e ChatGPT: cópias verificadas `CANDIDATE_ONLY`; identidade
  histórica não comprovada e, portanto, não há regeneração from-raw provada.
- artefato semântico do modelo: material preservado e autenticado; não inferir
  que a preservação do Core dependa dos raws candidatos.
- config/secrets: `.env` local existe; classificação de recovery está pendente;
  nunca copiar valores secretos para documentação.
- estado derivado: regenerabilidade arquitetural não prova regenerabilidade
  operacional atual.

### E. Pause Recovery Inputs

- Python base comprovado: `3.12.10`.
- Imagens recuperáveis por RepoDigest: `pgvector/pgvector@sha256:1d533553fefe4f12e5d80c7b80622ba0c382abb5758856f52983d8789179f0fb`; `neo4j@sha256:2e7e4eea5bc1eec581a3097c018dfeb3747f3638e67a963c10554825c31c1425`; `flyway/flyway@sha256:3cc7587dcb678b67ab822984197237f84dfc65e0b19b98c52ea84d6ef8be1f4a`.
- Modelo: `intfloat/multilingual-e5-small` em `614241f622f53c4eeff9890bdc4f31cfecc418b3`, manifest material `b61c0dea1d7e8925e6bd8e1ccd46218eea8b09d96160f9971f63bd8b35a80d8b`; bytes preservados e autenticados no cohort de recovery.
- Senhas de banco são `RECREATE_VALUE`, não material de backup. [`.env.example`](../.env.example) descreve somente a forma da configuração.
- Git permanece o control plane versionado. A identidade e a integridade do
  checkpoint corrente devem ser resolvidas externamente pelo HEAD, upstream,
  manifest, bundle e por todas as entradas presentes em `SHA256SUMS`, sem
  pressupor cardinalidade fixa.

### F. Recovery Cohort 20260902 — Completed Material Preservation

- PostgreSQL: `databases/postgresql/alc_pause_01_postgresql_20260902.dump`
  (52.389.648 bytes; SHA-256
  `f745bde58d72467c36cb2346d4bb57de1fd7988e0c49ad8dac769385ff57f99d`)
  passou `pg_restore --list` e restore descartável. Baseline restaurada:
  7.984 CoreRecords, 1 `embedding_spec`, 24.131 embedding rows, 7.982
  CoreRecords cobertos e Flyway V1–V4.
- Neo4j: `databases/neo4j/neo4j-recovery-proof-20260902.dump` (14.631.157
  bytes; SHA-256
  `3e60b9005acdfbbfb6fcfa9f986a87627eb74fdfa3859570ebea4b567337ebbf`)
  passou restore descartável. Baseline restaurada: 24.337 nós, 7.986
  `CoreRecord`, 3.995 `Entity`, 12.356 `Event` e 29.121 relacionamentos.
  `SIGNATURE_CHECK=NOT_REPRODUCED`; as invariantes explícitas requeridas
  coincidiram integralmente.

### G. Neo4j Offline Dump and Restore Procedure

- Para dump offline, usar a mesma imagem Neo4j compatível como UID/GID `7474`
  e montar o volume canônico RW apenas durante o dump, com o serviço Neo4j
  canônico parado. Não executar `chmod`/`chown`, nem substituir dump/load
  suportado por cópia manual, export/APOC ou mecanismo Enterprise.
- O dump canônico do recovery bundle é imutável. Se `neo4j-admin database load
  neo4j --from-path` não descobrir um arquivo de nome descritivo, criar apenas
  uma cópia/alias efêmero byte-identical chamada `neo4j.dump`, confirmar o
  SHA-256 idêntico ao artifact canônico antes do load e removê-la após a prova.
- O load é exclusivamente descartável: nunca carregar em volume/store
  canônico.

### H. Historical Pause Boundary — Satisfied

Material preservation, restore proof, publicação revisada do Slice E e Slice F
independente estão concluídos. A antiga boundary pré-Slice-F foi satisfeita sem
repetir Slices C/D, sem restaurar bancos canônicos e sem mutações durante o
Slice F. O conteúdo versionado não codifica a identidade do próprio checkpoint:
ela permanece autoridade externa.

### I. Historical Pre-Slice-F Read-Only Verification Gate — Passed

Antes da execução agora concluída do Slice F, foi verificado exclusivamente em
modo read-only, sem repetir os Slices C ou D:

1. a branch ativa é a branch esperada;
2. o HEAD real é obtido do Git;
3. o upstream real é obtido do Git;
4. `HEAD == upstream` é demonstrado;
5. o manifest de recovery corrente é localizado;
6. o manifest aponta para o HEAD real;
7. o bundle corrente contém o HEAD real na ref da branch esperada;
8. todas as entradas presentes em `SHA256SUMS` são validadas, sem cardinalidade
   fixa presumida;
9. o recovery cohort é `20260902`;
10. o cold-resume ainda não foi executado;
11. a tag de pausa ainda está ausente;
12. `G-MVP-SEMANTIC-QUALITY-01` não foi executado.

Falha ou ambiguidade em qualquer item implicava `STOP`, preservação do estado e
diagnóstico antes de nova ação. Todos os itens passaram; o resultado histórico
é `SLICE_F=CLOSED_ACCEPTED_PASS` e `COLD_RESUME_PROOF=PASS`.

### J. Minimum Boundary Before Quality-01

Antes de iniciar `G-MVP-SEMANTIC-QUALITY-01` após esta hibernação:

1. obter a tag `alc-pause-01`;
2. verificar que ela resolve para o closure checkpoint preservado no recovery
   manifest;
3. verificar que a ref remota da tag existe;
4. verificar recovery manifest, bundle e `SHA256SUMS` se houver dúvida ou
   retomada após nova pausa;
5. confirmar que Quality-01 continua `NOT_EXECUTED`.

Não repetir Slices C/D, não restaurar banco canônico e não exigir que o HEAD
da branch permaneça para sempre igual à tag depois que o desenvolvimento
avançar.
