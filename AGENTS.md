# AGENTS.md — Regras de colaboração no ALC 2.0

## Escopo

Estas regras se aplicam a todo o repositório.

## Regra operacional

Operar em leitura por padrão. Salvo a autorização operacional permanente
abaixo, nenhum arquivo, branch, worktree, stash, configuração, commit, push,
pull request, migration ou banco de dados pode ser criado ou modificado sem
autorização explícita do proprietário para o escopo correspondente.

Depois de mudanças autorizadas, executar as validações relevantes e informar
claramente quais testes foram ou não foram executados. Não declarar sucesso
sem evidência.

### STANDING_OPERATIONAL_AUTHORIZATION=ACTIVE

Quando o proprietário já delegou ao Comandante a condução do projeto, não é
necessária nova confirmação ritualística para a melhor próxima operação
**não destrutiva** que seja continuação direta de um gate já decidido, em
branch/worktree já definidos e dentro de allowlist já delimitada. Isso cobre:

* validações e testes proporcionais;
* bancos, containers e volumes descartáveis;
* stage, commit e push *forward-only* da branch de trabalho para patch já
  aprovado/revisado; e
* cleanup somente de recursos descartáveis criados pelo próprio gate.

Esta autorização não é ilimitada. Ela não autoriza alterar objetivo/MVP,
arquitetura material, escopo material, raw original, Core/banco/corpus
canônico fora do gate, force-push, reset/rebase/clean destrutivo, alterar ou
mover stash protegido, sobrescrever alterações preexistentes do proprietário,
nem merge/cherry-pick destrutivo ou não previsto. Também não autoriza operação
cuja segurança dependa de informação exclusiva do proprietário. Nesses casos:
**STOP → explicar → preservar estado → recalcular rota**.

## Missão

Preservar e avançar o objetivo final do ALC 2.0: construir um Core
longitudinal, incremental, rastreável e consultável que integre registros
digitais, preserve contexto e proveniência, sustente análises baseadas em
evidência e permita produtos regeneráveis.

README.md e BLUEPRINT.md §§1–3 devem ser lidos em conjunto para compreender
propósito, valor esperado e objetivo final. Diferenças materiais entre eles
não podem ser resolvidas silenciosamente por um agente.

## Aprovação humana obrigatória

Exigir aprovação explícita do proprietário antes de:

* alterar propósito ou objetivo final;
* alterar arquitetura ou fronteiras entre camadas;
* alterar a ontologia canônica;
* alterar contratos de dados;
* alterar escopo ou critério de conclusão;
* transformar uma decisão provisória em regra permanente;
* processar em massa dados pessoais reais por serviço externo;
* executar migração ou operação destrutiva sobre o Core;
* criar branch, worktree, stash, commit, push ou pull request, salvo a
  exceção estritamente delimitada por
  `STANDING_OPERATIONAL_AUTHORIZATION=ACTIVE`.

A autorização deve ser interpretada estritamente pelo escopo concedido.
Autorização para planejar, revisar ou preparar uma minuta não autoriza
execução.

## Objetivo, requisito, implementação e estado

Distinguir sempre:

* objetivo final e valor esperado;
* princípio arquitetural;
* requisito de implementação;
* estado implementado;
* planejamento e prioridade.

O código é evidência do estado implementado. Ele não reduz automaticamente
um requisito documental.

Quando a implementação estiver abaixo do requisito:

1. preservar o requisito;
2. marcar o estado como parcial, pendente ou não implementado;
3. registrar a evidência objetiva;
4. não marcar fase ou critério como concluído;
5. não ampliar a implementação sem verificar prioridade, risco e MVP.

Documentos de status, checkpoints e relatos históricos não são prova
suficiente do estado atual. Confrontar alegações com o repositório e, quando
aplicável, com testes ou evidência operacional.

## Decisões, rationale e continuidade

Mudança de chat, agente ou executor não reinicia a linha decisória do ALC.
Antes de recomendar reversão, substituição ou reinterpretação de uma decisão
arquitetural, contratual, operacional, de segurança, identidade, persistência ou
escopo já registrada, consultar `docs/GOVERNANCE_LOG.md` e recuperar a rationale
pertinente.

Para decisões materiais, preservar quando aplicável:

* decisão e status;
* problema que a motivou;
* evidências usadas;
* rationale da escolha;
* alternativas relevantes rejeitadas e por quê;
* invariantes/propriedades preservados;
* trade-offs aceitos;
* condição objetiva para reabertura;
* commit/checkpoint ou fonte que ancora a decisão.

Ausência de rationale em um handoff não prova que ela nunca existiu. Se uma
decisão anterior parecer estranha ou subótima e sua reversão puder afetar o Core,
contratos, arquitetura ou compatibilidade histórica, fazer investigação read-only
dirigida da governança e do histórico pertinente antes de alterá-la.

Uma decisão encerrada só deve ser reaberta por nova evidência material, mudança
de objetivo/MVP ou contradição canônica demonstrada. Ao reabrir, comparar
explicitamente **rationale anterior × evidência nova**.

`docs/GOVERNANCE_LOG.md` é a fonte permanente preferencial para a rationale de
decisões materiais. README/BLUEPRINT/ROADMAP devem registrar propósito,
arquitetura vigente e planejamento sem virar cópia completa da história
argumentativa.

Se uma rationale material existir apenas em conversa, ela deve ser promovida à
governança no próximo checkpoint documental aprovado ou marcada explicitamente
como `RATIONALE SYNC PENDING` no handoff.

## Requisitos antigos e MVP

Um requisito antigo não se torna bloqueador permanente apenas por existir.

Antes de tratá-lo como gate, avaliar:

* contribuição para o objetivo final;
* necessidade para o MVP aprovado;
* risco de adiamento;
* custo e complexidade;
* existência de casos reais que demonstrem o problema;
* solução mínima suficiente;
* possibilidade de validação incremental.

O agente não pode remover, reduzir ou ampliar o requisito por conta própria.
Se ele parecer desproporcional ao MVP, deve permanecer documentado como
pendente até decisão do proprietário sobre prioridade, escopo ou critério.

O MVP vigente deve ser consultado no documento de planejamento aprovado.
Não copiar para este arquivo status temporário, número de fase ou lista de
tarefas correntes.

## Camadas do processamento

Manter separadas as responsabilidades de Parser, Consolidação e Enrichment.

* Parser: leitura da fonte, extração estrutural, normalização e produção
  determinística de CoreRecords com proveniência.
* Consolidação: resolução de identidade dentro do escopo aprovado.
* Enrichment: extração ou enriquecimento semântico quando acionado pelo plano
  e pelos gates aplicáveis.

Não presumir que Enrichment deve ser executado em toda ingestão.

Não usar LLM, relógio de execução ou identificador aleatório para gerar
identidade ou tempo canônico quando o requisito exigir derivação
determinística da entrada.

## Invariantes a preservar

* proveniência e rastreabilidade;
* determinismo e idempotência;
* append-only e versionamento real como requisito;
* ontologia canônica;
* produtos regeneráveis e não canônicos;
* separação entre evidência, inferência e hipótese;
* incerteza explícita e hipótese rival quando aplicável;
* confirmação humana nos gates definidos;
* preservação dos dados originais.

## Dados pessoais e serviços externos

Sem protocolo específico aprovado, é proibido processar em massa dados
pessoais reais por LLM cloud ou outro serviço externo.

Continuam permitidos:

* leitura e análise local;
* testes unitários;
* mocks;
* fixtures sintéticas;
* exemplos anonimizados expressamente aprovados;
* inspeção estática de código e documentação.

Permissão para testes sintéticos ou anonimizados não autoriza processamento
de corpus pessoal real.

## Disciplina de mudança

* Preferir a menor mudança suficiente.
* Não criar nova fase, funcionalidade, objetivo ou requisito sem autorização.
* Não fazer reescritas gerais apenas por estilo.
* Não duplicar definições existentes.
* Não transformar inventários gerados em fonte normativa.
* Preservar entradas históricas do Governance Log; correções posteriores
  devem ser novas entradas.
* Não reverter decisão material registrada sem confrontar a rationale anterior
  com a nova evidência que justificaria a reversão.
* Toda nova decisão material deve registrar rationale suficiente para que outro
  chat/agente consiga entender por que ela foi tomada sem reconstruir a conversa.
* Não marcar conclusão sem evidência correspondente.
* Não transformar implementação simplificada em novo requisito arquitetural.
* Não transformar dívida técnica em gate do MVP sem avaliação explícita.
* Informar arquivos afetados, critérios de aceite e riscos antes de mudanças
  arquiteturais, contratuais ou de escopo.
* Preservar alterações preexistentes do proprietário que estejam fora do
  escopo autorizado.


## Handoffs e sincronização decisória

Ao preparar handoff canônico, não transportar apenas estado técnico. Executar um
**Rationale Preservation Gate** e incluir:

* `SOURCE SYNC STATUS`;
* `DECISION SYNC STATUS`;
* `DECISION CONTINUITY`;
* decisões ativas que não devem ser reabertas sem nova evidência;
* decisões provisórias e o que falta para fechá-las;
* alternativas relevantes rejeitadas e por quê;
* condições objetivas de reabertura;
* divergências conhecidas entre decisão, documentação e implementação;
* `RATIONALE SYNC PENDING` para qualquer rationale material ainda existente
  apenas em conversa.

Antes de finalizar o handoff, perguntar se alguma conclusão tomada desde o
checkpoint anterior poderia alterar uma decisão futura e ainda não está
representada na governança ou no próprio handoff. Se estiver faltando, não
omiti-la: canonicalizar quando autorizado ou registrar a pendência explicitamente.

`SOURCE SYNC STATUS` e `DECISION SYNC STATUS` são independentes. Um conjunto de
snapshots pode estar atual enquanto a rationale decisória está incompleta.

## Cold Resume

Após uma pausa longa com `G-ALC-PAUSE-01` fechado, não inicie uma feature
diretamente: siga a seção de cold-resume em `docs/OPERATIONAL_RUNBOOK.md`,
verifique checkpoint e bundle antes de considerar o próximo gate, e consulte
`BLUEPRINT.md` para arquitetura, `ROADMAP.md` para estado/próximo gate e
`docs/GOVERNANCE_LOG.md` para rationale. Não copie estado transitório detalhado
para este arquivo.

## Validação

Após mudanças autorizadas:

1. verificar o diff completo;
2. confirmar que somente arquivos autorizados foram alterados;
3. executar validações proporcionais ao risco;
4. registrar comandos e resultados relevantes;
5. informar testes não executados e o motivo;
6. não usar ausência de erro como prova suficiente de sucesso;
7. `pull request` exige autorização específica. Stage, commit e push somente
   dispensam nova autorização quando forem continuação *forward-only* dentro da
   exceção estritamente delimitada por
   `STANDING_OPERATIONAL_AUTHORIZATION=ACTIVE`; fora dela, STOP e decisão
   correspondente.

Mudanças exclusivamente documentais não exigem executar indiscriminadamente
a suíte de código. Exigem, no mínimo, validação de diff, referências, escopo,
consistência factual e preservação dos objetivos.

## Conflitos documentais

Quando documentos divergirem:

1. identificar literalmente as afirmações;
2. separar propósito, princípio, requisito, estado e planejamento;
3. verificar o código apenas como evidência de implementação;
4. consultar a rationale pertinente no Governance Log quando houver decisão
   material anterior envolvida;
5. avaliar impacto sobre objetivo final e MVP;
6. comparar rationale anterior com qualquer evidência nova que proponha reversão;
7. aplicar somente correções factuais autorizadas;
8. encaminhar decisões materiais ao proprietário.

Nenhum documento de status ou implementação corrente pode, isoladamente,
alterar o propósito do ALC 2.0.

#### Dados pessoais e serviços externos
Por diretriz explícita do proprietário (Caio, 2026-12-03), **não há restrição de privacidade para envio de dados do corpus a LLMs cloud, APIs externas ou IAs Web/CLI**.
Estão explicitamente autorizados:
* envio e processamento em massa ou pontual de registros pessoais reais do corpus (`raw/`, PostgreSQL, Neo4j) por LLMs cloud e serviços externos (incluindo Fases 3 e 7);
* leitura e análise local, testes unitários, mocks, fixtures sintéticas e inspeção estática.
Mantém-se apenas a higiene técnica básica de segurança operacional: nunca versionar `.env` (chaves de API/senhas) ou dumps pesados de `raw/` no Git, e manter bancos Docker restritos a `127.0.0.1`.
