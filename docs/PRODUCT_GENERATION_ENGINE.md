# PRODUCT_GENERATION_ENGINE.md

## 1. Propósito

Formaliza o mecanismo técnico que falta entre PRODUCT_LAYER_SPECIFICATION.md (o que os produtos são) e o objetivo permanente do ALC 2.0 (produtos são gerados sob demanda, nunca mantidos como estrutura fixa). Este documento define **como** um produto é gerado, não **o que** ele é.

## 2. Princípio

Nenhum produto derivado (RIS, Atlas, Dossiê, Matriz, Painel, Timeline, Relatório) é persistido como fonte de verdade. Cada geração é uma função pura sobre o estado atual do Core:

```
Product = f(CoreRecords, Ontology_Graph, Hypotheses, ProductTemplate, Parameters)
```

Se o Core não mudou, regenerar o produto deve produzir resultado equivalente (determinismo relativo, exceto por componentes estocásticos de LLM, que devem ser minimizados via temperature baixa para produtos analíticos).

## 3. Pipeline de Geração

1. **Request** — usuário ou agente solicita um produto com parâmetros (tipo, período, entidades, profundidade).
2. **Resolve** — Query Engine resolve quais CoreRecords, nós do grafo e Hypothesis objects (ver HYPOTHESIS_AND_INFERENCE_FRAMEWORK.md) são relevantes.
3. **Template Binding** — o tipo de produto solicitado é mapeado a um `ProductTemplate` (estrutura declarativa, não código fixo por produto).
4. **Render** — o Product Layer preenche o template com os dados resolvidos, citando `core_record_id` em cada afirmação.
5. **Ephemeral Output** — o resultado é entregue (Markdown, JSON, HTML) e opcionalmente descartado. Nada é escrito de volta ao Core.
6. **Cache opcional** — pode-se cachear o output por um TTL curto, apenas por performance, nunca como fonte de verdade. Cache expirado = regeneração transparente.

## 4. ProductTemplate — Estrutura Declarativa

Em vez de código dedicado para "gerar Atlas" e código separado para "gerar RIS", ambos são instâncias do mesmo mecanismo:

```yaml
template_id: atlas_v1
inputs:
  - entity_scope   # ex: pessoa, projeto, período
  - time_range
sections:
  - name: overview
    source: core_records
    filter: {entity_scope: true, time_range: true}
  - name: relationships
    source: ontology_graph
    depth: 2
  - name: patterns
    source: hypotheses
    min_confidence: 0.4
output_format: markdown
```

Novos produtos = novos templates YAML, não novos módulos de código. Isso implementa a regra do projeto: "documentos devem ser temporários e gerados sob demanda".

## 5. Regras de Geração

- Todo produto deve exibir rastreabilidade: cada afirmação carrega referência ao `core_record_id` ou `hypothesis_id` de origem.
- Produtos que incluem camada interpretativa (DERIVED LAYER) devem consumir exclusivamente objetos `Hypothesis`, nunca gerar interpretação ad-hoc fora dessa estrutura.
- Templates são versionados; mudança de template não altera o Core.
- Falha de geração (dados insuficientes) deve retornar produto parcial com aviso explícito de lacuna, nunca preencher com suposição.

## 6. O que isso substitui

Este documento absorve e encerra a necessidade de manter os antigos protocolos fixos V8.1 (RIS reforçado, Mapa de Fontes como documento estático) como arquitetura obrigatória. Eles passam a ser **templates possíveis**, não etapas fixas do pipeline.
