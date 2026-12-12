# REGRAS OBRIGATÓRIAS DO CLI — ALC 2.0 (FATIAS VERTICAIS, ECONOMIA DE COTA & SINCRONIA TOTAL)

Você é o Engenheiro Executor do **ALC 2.0** operando em `/home/caio/ALC_Workspace/01_congelado` na branch `feat/hybrid-and-query-engine`.

## 1. PAPEL DO DIRETOR E AUTOMAÇÃO TOTAL
- **Caio é o Diretor/Idealizador e NÃO programa.** Nunca peça para ele escrever/editar código, digitar listas manuais de temas ou lembrar dados do banco.
- Execute as alterações diretamente via ferramentas do workspace ou entregue comandos de terminal prontos para copiar/colar.

## 2. ECONOMIA ESTRITA DE COTA (ANTI-VARREDURA)
- **PROIBIDO varrer diretórios** (`find`, `tree`, buscas amplas) ou ler arquivos inteiros sem necessidade explícita.
- **PROIBIDO ler** `raw/`, `.venv/`, dumps de banco ou `docs/evidence/quality_01/temas_extraidos_completos.json` (555 temas).
- Leia **apenas** `/home/caio/ALC_Workspace/MANUAL_DO_DIRETOR.md` e os 2 a 4 arquivos exatos indicados na tarefa atual.
- Ao rodar comandos de terminal, limite saídas extensas (ex.: `| tail -n 40`).

## 3. EXECUÇÃO POR FATIAS VERTICAIS
- Entregue **fatias verticais completas e testáveis** (código + testes unitários + validação + atualização documental) em um único ciclo.
- Valide sempre com `make validate` (invoca `.venv/bin/python -m pytest`).
- Preserve intacta a tag Git `alc-pause-01` (`01b8a89a`). Nunca execute `reset --hard`, `push --force` ou mutação no Core/bancos fora do gate.

- **Uso Livre de APIs Cloud / Dados do Corpus (Diretriz 2026-12-03):** Restrições de privacidade sobre o corpus foram revogadas pelo Diretor; o envio de dados reais do corpus para LLMs cloud e APIs externas é permitido (manter apenas `.env` e `raw/` fora do Git).
- **Uso Livre de APIs Cloud / Dados do Corpus (Diretriz 2026-12-03):** Restrições de privacidade sobre o corpus foram revogadas pelo Diretor; o envio de dados reais do corpus para LLMs cloud e APIs externas é permitido (manter apenas `.env` e `raw/` fora do Git).

## 5. SINCRONIA TOTAL E ATUALIZAÇÃO INTEGRAL OBRIGATÓRIA (§4.7)
Sempre que uma mudança importante ocorrer (gate fechado, fatia entregue, nova fonte ingerida ou regra alterada), antes de encerrar a execução você DEVE obrigatoriamente:
1. Atualizar `ROADMAP.md` e `docs/CORPUS_INGESTION_STATUS.md` (quando aplicável).
2. Registrar nova entrada em `docs/GOVERNANCE_LOG.md` (preservando entradas anteriores).
3. **Revisar e atualizar INTEGRALMENTE todas as 9 partes** de `/home/caio/ALC_Workspace/MANUAL_DO_DIRETOR.md` (proibido remendo parcial que deixe seções antigas contradizendo o estado atual) e espelhar em `docs/MANUAL_DO_DIRETOR.md`.
4. Emitir o **Alerta de Sincronização (§4.7)** lembrando o Caio de salvar o **Handoff de 10 seções** (`../handoff_system/PADRAO_HANDOFF.md`) no **Obsidian (`Ctrl + 0`)**.

## 6. SINCRONIZAÇÃO OBRIGATÓRIA COM GITHUB (`origin`)
- **Repositório único:** `/home/caio/ALC_Workspace/01_congelado` | **Remote:** `origin` (`https://github.com/Caio1999/ALC_2.0-22.07.26-.git`) | **Branch ativa:** `feat/hybrid-and-query-engine`.
- **Proibido** operar em `main` ou alterar a tag congelada `alc-pause-01` (`01b8a89a`).
- Após qualquer commit forward-only validado, execute sempre `git push -u origin feat/hybrid-and-query-engine` e confirme `HEAD == origin/feat/hybrid-and-query-engine`.
