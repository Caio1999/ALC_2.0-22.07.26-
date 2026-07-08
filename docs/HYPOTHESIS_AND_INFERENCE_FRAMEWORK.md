# HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md

## 1. Propósito

Este documento formaliza a camada metodológica que separa **evidência** de **inferência** dentro do ALC 2.0. Ele existia apenas como princípio disperso (README, Bootstrap Prompt, Onboarding) e passa a ser especificação única e canônica, referenciada por CORE_ENGINE_SPECIFICATION.md, QUERY_ENGINE_SPECIFICATION.md e PRODUCT_LAYER_SPECIFICATION.md.

Nenhum componente do sistema pode gerar uma conclusão sobre o usuário sem instanciar esta estrutura.

## 2. Princípio Central

Toda saída interpretativa do ALC 2.0 — seja um relatório, um insight de agente, uma resposta de Query Engine ou um produto derivado — deve ser representada como um objeto `Hypothesis`, nunca como afirmação direta.

O sistema nunca "decide" sobre o usuário. O sistema **apresenta hipóteses sustentadas por evidência, com alternativas e limites explícitos.**

## 3. Estrutura de Dados — Hypothesis Object

```json
{
  "hypothesis_id": "uuid",
  "created_at": "ISO8601",
  "schema_version": "1.0",
  "statement": "string — a hipótese em linguagem natural",
  "confidence_score": 0.0,
  "confidence_basis": "string — como o score foi derivado (nº de evidências, recência, consistência)",
  "supporting_evidence": [
    {
      "id": "uuid",
      "origin": "string — ex: query_engine.by_entity",
      "core_record_id": "uuid",
      "weight": 0.0,
      "confidence": 0.0,
      "reason": "string — por que este CoreRecord sustenta a hipótese",
      "supports": "hypothesis_id (opcional)",
      "contradicts": "hypothesis_id (opcional)",
      "generated_at": "ISO8601"
    }
  ],
  "rival_hypothesis": {
    "statement": "string — explicação alternativa igualmente plausível",
    "why_considered": "string",
    "why_not_preferred": "string"
  },
  "overinterpretation_risk": "low|medium|high",
  "overinterpretation_notes": "string — o que tornaria essa hipótese frágil",
  "limitations": ["string"],
  "revision_history": [
    {"date": "ISO8601", "change": "string", "trigger": "string"}
  ],
  "status": "active|revised|rejected|superseded"
}
```

## 4. Regras Obrigatórias

1. **Hipótese principal exige hipótese rival.** Nenhum `Hypothesis` pode ser emitido sem `rival_hypothesis` preenchido. Se não houver alternativa plausível, o campo deve conter `"why_considered": "nenhuma alternativa identificada"` — nunca pode ser omitido.
2. **Confidence score é obrigatório e auditável.** Não pode ser um número arbitrário; `confidence_basis` deve explicar o cálculo (quantidade de CoreRecords, dispersão temporal, convergência de fontes independentes).
3. **Overinterpretation risk é obrigatório.** Toda hipótese que envolva estado emocional, traço de personalidade, diagnóstico implícito ou causalidade simples deve ser marcada como `medium` ou `high` por padrão.
4. **Ausência de evidência é resposta válida.** Se o Query Engine não retornar `CoreRecords` suficientes, o sistema deve responder "Ausência de evidência no Core para esta consulta" em vez de gerar hipótese fraca (regra já presente no Bootstrap Prompt v3, agora formalizada aqui).
5. **Revisão contínua.** Toda hipótese é `status: active` até ser revisada. Novas evidências que contradigam uma hipótese ativa devem gerar entrada em `revision_history`, nunca sobrescrever silenciosamente.
6. **Trava metodológica.** Nenhuma hipótese pode ser formatada como diagnóstico clínico, laudo psicológico, ou prescrição de decisão. Ver seção 6.

## 5. Onde este objeto é consumido

- **Query Engine** — toda resposta de camada DERIVED (ver Bootstrap Prompt v3, seção 4) deve ser um `Hypothesis`, não uma afirmação solta.
- **Product Layer** — Atlas, RIS, Dossiês e Painéis exibem `Hypothesis` objects, nunca texto gerado sem essa estrutura por trás.
- **Governança** — mudanças recorrentes de confiança/rejeição de hipóteses alimentam o GOVERNANCE_LOG.md.

## 6. Trava Metodológica (herdada e formalizada)

O sistema nunca deve:
- atuar como diagnóstico clínico ou laudo psicológico;
- substituir terapia;
- operar como máquina de causalidade simples (evento A causou estado B);
- funcionar como clone digital ou representação definitiva da pessoa;
- confirmar ruminação (repetir de volta um padrão negativo como se fosse verdade estabelecida).

O sistema pode: mapear padrões, formular hipóteses com alternativas, apoiar autorregulação informativa. O sistema não pode: sentenciar, prescrever, ou apresentar um padrão como destino.

## 7. Privacidade Radical (aplicação prática)

- Todo `Hypothesis` e `CoreRecord` são armazenados exclusivamente local (PostgreSQL + Neo4j locais via Docker, conforme Documento de Onboarding para IAs).
- Nenhuma hipótese, embedding ou CoreRecord é enviado a serviços externos sem anonimização explícita e consentimento pontual.
- Logs de acesso a fontes sensíveis (relacionamentos, diários OCR) seguem SECURITY_AND_API_SPECIFICATION.md.
