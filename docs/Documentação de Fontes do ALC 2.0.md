# **Documento de Especificação de Fontes: ALC 2.0**

Este documento formaliza o catálogo de fontes de dados que compõem o Arquivo Longitudinal do Caio (ALC 2.0). As fontes listadas abaixo devem ser processadas através do pipeline de ingestão obrigatório, conforme definido em PARSER\_SPECIFICATION.md.

## **1\. Catálogo de Fontes**

| Categoria | Fonte | Formato/Origem | Descrição   |
| :---- | :---- | :---- | :---- |
| Social/Comunicação | Facebook Messenger (Relacionamento) | Export (2014-2017) | Histórico de conversas com namorada (fase 1). |
| Social/Comunicação | WhatsApp (Relacionamento) | Export (2022-Atual) | Histórico de conversas com namorada (fase 2). |
| Social/Comunicação | WhatsApp (Geral) | Export (crypto15.db) | Diversas conversas extraídas via ferramenta GitHub. |
| Social/Comunicação | Facebook Messenger (Geral) | Export | Histórico de anos de conversas. |
| Produtividade/Notas | Google Keep | Takeout Export | Notas pessoais e lembretes. |
| Produtividade/Notas | Daylio | Export | Registro de humor e atividades. |
| Produtividade/Notas | Diários OCR (idailydiary) | Prints/OCR | Digitalização de diários legados. |
| IA/Digital | OpenAI (ChatGPT) | Multi-account Exports | Conversas de anos em múltiplas contas. |
| IA/Digital | Outras IAs (ex: Gemini) | Exports | Interações com outros modelos de linguagem. |
| Navegação | Histórico de Navegadores | Exports | Rastros de navegação web. |

## **2\. Diretrizes de Processamento (Pipeline)**

* **Rastreabilidade:** Toda fonte acima deve manter metadados rigorosos de proveniência ao ser convertida em *CoreRecords*.  
* **Tratamento de Dados:** Fontes como *crypto15.db* e *Prints OCR* exigem etapas prévias de descompressão/conversão antes de entrarem no Parser.  
* **Incrementalidade:** A ingestão deve priorizar dados novos ou não processados para evitar duplicidade no Core.

## **3\. Governança e Segurança**

Dada a natureza sensível de conversas privadas e histórico de vida pessoal, o acesso a estas fontes brutas no *Storage Layer* deve seguir as políticas de isolamento definidas em SECURITY\_AND\_API\_SPECIFICATION.md.