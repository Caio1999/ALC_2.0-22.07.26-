# ALC 2.0 API & SECURITY SPECIFICATION

> **Nota de escopo (adicionada nesta revisão de convergência):** este documento
> descreve um cenário de **API exposta, múltiplos usuários e compartilhamento
> familiar** — nenhuma dessas features existe em nenhuma fase do `ROADMAP.md`
> (Fases -1 a 8), e o `BLUEPRINT.md` §4.7 define o ALC 2.0 como um sistema
> **local-first, single-user**, sem porta exposta além do `localhost` do Docker.
> Trate este documento como **especificação para uma camada futura e opcional**,
> não como requisito atual. O modelo de segurança **em vigor hoje** é:
> `.env` e `raw/` nunca versionados (`.gitignore`), PostgreSQL/Neo4j expostos
> apenas em `localhost` via `infra/docker-compose.yml`, e nenhum acesso de
> rede externo ao Core. Se e quando uma API real for planejada, ela deve
> primeiro ganhar uma fase própria no `ROADMAP.md` antes deste documento ser
> promovido a especificação vinculante.

Este documento define as diretrizes de segurança, controle de acesso e exposição de APIs para uma eventual versão futura do ALC 2.0 com múltiplos usuários ou acesso remoto.
O ALC é um repositório centralizado da vida digital do usuário. Portanto, a regra fundamental de segurança é: o Core é fechado por padrão; toda e qualquer interação externa deve ser explicitamente autorizada, autenticada e escopada.

========================================================
## 1. AUTENTICAÇÃO DA PRODUCT LAYER (FRONT-END)
========================================================
A camada de produtos (dashboards, timelines, dossiês) não armazena dados próprios, mas projeta informações altamente sensíveis do Core.
- **Autenticação em Duas Etapas (2FA)**: o acesso administrativo a qualquer interface gerada pela Product Layer exige obrigatoriamente a verificação em duas etapas (2FA) vinculada ao dispositivo do proprietário.
- **Sessões Efêmeras**: tokens de sessão da interface devem ter validade curta. O sistema não deve manter instâncias logadas indefinidamente.

========================================================
## 2. ACESSO DE TERCEIROS E CONECTORES DE IA
========================================================
Um ALC 2.0 com integrações automatizadas para ingestão e consulta (conectores de código, agentes de LLM, webhooks de serviços em nuvem) exigiria:
Nenhum serviço externo acessa os bancos de dados (PostgreSQL/Neo4j) diretamente. Todo tráfego passaria pela API do Core Engine.

### 2.1 Chaves de API de Escopo Restrito (Scoped Keys)
Toda aplicação externa receberia um token único com permissões granulares:
- **Ingestion-Only**: permite apenas enviar pacotes JSON ao Parser. Não pode ler o Core.
- **Read-Only (Subgrafo Específico)**: permite consultar o Query Engine, mas com restrição a um domínio específico da Ontologia.
- **Revogabilidade**: todas as integrações e dispositivos verificados listados em um painel de segurança para revogação imediata (Kill Switch).

========================================================
## 3. CONTROLE DE ACESSO BASEADO EM FUNÇÃO (RBAC) E COMPARTILHAMENTO
========================================================
Um cenário multiusuário suportaria grupos de permissão:

### 3.1 Grupos Familiares ou Colaborativos
- Contas secundárias criadas no ALC para facilitar acesso compartilhado.
- Membros de um grupo colaborativo possuiriam, por padrão, permissão de visualização (Read-Only) restrita aos produtos derivados que o Administrador (Root) explicitamente delegar.
- Usuários convidados nunca poderiam acionar reprocessamentos do Parser ou alterar a ontologia do sistema.

========================================================
## 4. PREVENÇÃO DE CORRUPÇÃO DE DADOS (esta parte já é válida hoje)
========================================================
- **Proteção ampla contra mutação**: permanece como requisito que PostgreSQL e Neo4j sejam protegidos contra alterações destrutivas. Hoje, os triggers `trg_block_update` e `trg_block_delete` de `infra/migrations/V1__initial_core_schema.sql` cobrem somente `UPDATE` e `DELETE` em `core_records`. Não há prova de bloqueio de `DROP` nem de proteção equivalente no Neo4j.
- **Imutabilidade e versionamento real do Core**: qualquer correção deve gerar um novo `CoreRecord` e apontar para a versão anterior (`previous_version_id`), preservando os dados originais. Os campos e o suporte estrutural existem em `src/core/schema_models.py` e no schema PostgreSQL, mas o fluxo real de criação de nova versão continua pendente.

========================================================
FIM DO DOCUMENTO
