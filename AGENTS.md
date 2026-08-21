# AGENTS.md — Regras de colaboração no ALC 2.0

## Escopo

Estas regras se aplicam a todo o repositório.

## Regra operacional

Operar em leitura por padrão. Nenhum arquivo, branch, worktree, stash,
configuração, commit, push, pull request, migration ou banco de dados pode
ser criado ou modificado sem autorização explícita do proprietário para o
escopo correspondente.

Depois de mudanças autorizadas, executar as validações relevantes e informar
claramente quais testes foram ou não foram executados. Não declarar sucesso
sem evidência.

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
* criar branch, worktree, stash, commit, push ou pull request.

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
* Não marcar conclusão sem evidência correspondente.
* Não transformar implementação simplificada em novo requisito arquitetural.
* Não transformar dívida técnica em gate do MVP sem avaliação explícita.
* Informar arquivos afetados, critérios de aceite e riscos antes de mudanças
  arquiteturais, contratuais ou de escopo.
* Preservar alterações preexistentes do proprietário que estejam fora do
  escopo autorizado.

## Validação

Após mudanças autorizadas:

1. verificar o diff completo;
2. confirmar que somente arquivos autorizados foram alterados;
3. executar validações proporcionais ao risco;
4. registrar comandos e resultados relevantes;
5. informar testes não executados e o motivo;
6. não usar ausência de erro como prova suficiente de sucesso;
7. não fazer commit, push ou pull request sem autorização específica.

Mudanças exclusivamente documentais não exigem executar indiscriminadamente
a suíte de código. Exigem, no mínimo, validação de diff, referências, escopo,
consistência factual e preservação dos objetivos.

## Conflitos documentais

Quando documentos divergirem:

1. identificar literalmente as afirmações;
2. separar propósito, princípio, requisito, estado e planejamento;
3. verificar o código apenas como evidência de implementação;
4. avaliar impacto sobre objetivo final e MVP;
5. aplicar somente correções factuais autorizadas;
6. encaminhar decisões materiais ao proprietário.

Nenhum documento de status ou implementação corrente pode, isoladamente,
alterar o propósito do ALC 2.0.
