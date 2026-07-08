# DATA_DICTIONARY.md — ALC 2.0

> **Este arquivo não é mais uma fonte de verdade.** Ele existia como uma segunda
> definição de tipos de entidade, divergente e incompleta em relação a
> `ONTOLOGY.md` (Blueprint §12, achado #1 da auditoria de convergência).
>
> A partir desta revisão, `DATA_DICTIONARY.md` é apenas um **índice de
> navegação rápida** — a definição completa e única vive em `ONTOLOGY.md`.

## Onde encontrar cada coisa

| Preciso de... | Ir para |
|---|---|
| Lista completa de tipos de entidade e atributos obrigatórios | `ONTOLOGY.md` §2 |
| Tipos de evento canônicos | `ONTOLOGY.md` §3 |
| Tipos de relação (gerais e físico/espaciais) | `ONTOLOGY.md` §4 |
| Regras de identidade/deduplicação de entidades | `ONTOLOGY.md` §5 |
| Estrutura JSON completa de um `CoreRecord` | `SCHEMA - DATA CONTRACT.json` |
| Contratos Pydantic (`Entity`, `Event`, `Relation`, `Evidence`, `Hypothesis`) | `src/core/schema_models.py` |

## Regra de manutenção

Se você (humano ou IA) estiver prestes a adicionar um novo tipo de entidade,
evento ou relação aqui: **não o faça**. Adicione em `ONTOLOGY.md`, na seção
correta, e deixe este arquivo como está. Duas fontes de verdade para o mesmo
conceito é exatamente o problema que esta correção resolve.
