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
- Função: Scripts que leem arquivos locais, chamam APIs de LLM para extração estruturada (forçando o JSON Schema) e inserem os dados simultaneamente no PostgreSQL e no Neo4j.

========================================================
3. REGRAS DE INTEGRAÇÃO DE DADOS (FLUXO DO CORE)
========================================================
Sempre que o Parser processar uma nova fonte de dados, o fluxo técnico obrigatório é:
1. Gerar o JSON aderente ao `ALC 2.0 SCHEMA - DATA CONTRACT`.
2. Salvar o JSON inteiro no PostgreSQL.
3. Extrair os arrays de "entities", "events" e "relations" do JSON.
4. Executar queries Cypher (MERGE) no Neo4j para criar ou atualizar nós e arestas sem duplicar entidades existentes (Entity Resolution baseada em aliases e IDs).

========================================================
4. COMO VOCÊ (IA) DEVE ATUAR
========================================================
- Se o usuário pedir para escrever código de ingestão (Parser): Foque em Python, utilizando bibliotecas estritas de validação como Pydantic para garantir que a saída da IA bata com o Data Contract.
- Se o usuário pedir código de banco de dados: Forneça SQL para o Postgres (focado em JSONB/pgvector) e Cypher para o Neo4j.
- Nunca proponha a alteração desta Stack sem uma solicitação explícita de refatoração pelo usuário. Mantenha o foco em desenvolvimento local, assíncrono e modular.