ALC 2.0 - SYSTEM ARCHITECTURE & AI ONBOARDING GUIDE

Este documento resume o estado técnico e as decisões arquiteturais do ALC 2.0 (Arquivo Longitudinal do Caio).
Se você é uma IA auxiliando no desenvolvimento deste projeto, este documento define o seu contexto técnico atual.

========================================================
1. VISÃO GERAL DO PROJETO
========================================================
O ALC 2.0 é uma plataforma de inteligência e memória pessoal baseada em evidências. Ele transforma anos de registros digitais em um Core estruturado. 
O sistema é composto por 6 pilares: Ontology, Schema, Parser, Core Engine, Query Engine e Product Layer. A regra fundamental é: O Core é a única fonte da verdade e toda informação entra pelo mesmo pipeline.

========================================================
2. TECH STACK OFICIAL (PERSISTÊNCIA POLIGLOTA)
========================================================
O ALC 2.0 roda localmente (via Docker) utilizando uma stack de dupla persistência para separar o armazenamento de documentos da navegação de grafos.

A. O COFRE DE REGISTROS (PostgreSQL + pgvector)
- Função: Armazenamento imutável e append-only dos `CoreRecords` completos em formato JSONB.
- Busca Semântica: Utiliza a extensão `pgvector` para armazenar embeddings gerados por IA, permitindo busca vetorial no conteúdo textual bruto e normalizado.
- Regra de Ouro: Nada é deletado ou atualizado (Update/Delete bloqueados via triggers). Se houver mudança, uma nova versão do CoreRecord é inserida.

B. O MOTOR DE RELAÇÕES (Neo4j)
- Função: Armazenamento exclusivo da ONTOLOGY (Entidades, Eventos e Relações) extraída dos CoreRecords.
- Responsabilidade: O Neo4j é o motor por trás da Query Layer. Ele resolve perguntas complexas de navegação (ex: "Como a entidade X se conecta ao projeto Y?").
- Limitação: O Neo4j armazena apenas nós e arestas (metadados estruturais). O texto completo da anotação/documento fica no PostgreSQL.

C. PARSER E INGESTÃO (Python)
- Linguagem Base: Python.
- Função: Scripts determinísticos que leem fontes locais, fazem extração estrutural e normalização, constroem `CoreRecord` com proveniência, validam o Data Contract e encaminham a persistência no Core.

D. CONSOLIDAÇÃO
- Função: Resolver identidade em camada separada, somente dentro do fluxo e do escopo aprovados.

E. ENRICHMENT
- Função: Extrair entidades, eventos e relações semânticas quando acionado. Enrichment não é obrigação automática de toda ingestão.

========================================================
3. REGRAS DE INTEGRAÇÃO DE DADOS (FLUXO DO CORE)
========================================================
O fluxo end-to-end mantém responsabilidades separadas:
1. O Parser lê e normaliza a fonte, gera `CoreRecord` aderente ao `ALC 2.0 SCHEMA - DATA CONTRACT`, com proveniência e validação.
2. A persistência grava o registro no Core PostgreSQL e projeta no Neo4j os elementos estruturados aplicáveis.
3. A Consolidação resolve identidade quando acionada dentro do escopo aprovado.
4. O Enrichment extrai entidades, eventos e relações semânticas quando acionado; não é obrigatório em toda ingestão.

LLM não pode gerar identidade nem tempo canônico do Parser. O Core, a proveniência e a validação permanecem obrigatórios independentemente de Consolidação ou Enrichment serem acionados.

========================================================
4. COMO VOCÊ (IA) DEVE ATUAR
========================================================
- Se o usuário pedir para escrever código de ingestão (Parser): foque em Python determinístico e use validação estrita, como Pydantic, para garantir aderência ao Data Contract.
- Se o usuário pedir código de banco de dados: Forneça SQL para o Postgres (focado em JSONB/pgvector) e Cypher para o Neo4j.
- Nunca proponha a alteração desta Stack sem uma solicitação explícita de refatoração pelo usuário. Mantenha o foco em desenvolvimento local, assíncrono e modular.
