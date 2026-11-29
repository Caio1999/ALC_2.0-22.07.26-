# Relatório Técnico Oficial (V3 — Extração Sem Teto) — G-MVP-SEMANTIC-QUALITY-01

## 1. Integridade e Ambiente de Execução
- **Modo:** 100% Local, Offline (`HF_HUB_OFFLINE=1`), PostgreSQL `readonly=True`.
- **Imutabilidade:** Nenhum arquivo em `01_congelado/` ou registro no Core foi modificado.
- **Corpus avaliado:** `7836` registros elegíveis (`334` filtrados por ruído meta-técnico ALC; `5313` úteis após limpeza estrutural).
- **Total de Temas Extraídos Automaticamente:** `555` temas substantivos (sem teto artificial; catálogo completo em `temas_extraidos_completos.json`).
- **Spec Canônica no Banco:** `bbb4dcab20c43c6e4d87b2a50b4224831da314f336b3ae28bfbae1311d1c33b2` (Python `3.12.10`).
- **Spec Nativa no Linux Mint:** `6b270b5fe050c39a2530984e1c47e0f603446ceff7b50489c2ffbea3bd818ce9` (Python `3.12.3`, pesos e bibliotecas idênticos).

## 2. Métricas Objetivas Consolidadas
- **Recall@1 (Cross-Chunk, N=50):** `82.0%` (41/50)
- **Recall@3 (Cross-Chunk, N=50):** `88.0%` (44/50)
- **Recall@5 (Cross-Chunk, N=50):** `90.0%` (45/50)
- **MRR (Mean Reciprocal Rank):** `0.8483`
- **Precision@5 Temática Média (sobre todos os 555 temas):** `42.1%`
- **Latência End-to-End (encode CPU + pgvector exact, 610 queries):** p50=`100.81 ms` | p95=`232.55 ms`

## 3. Calibração de Similaridade e Threshold
- **Todos os 555 temas reais (Top-1 similarity):** mín=`0.8236` | média=`0.8773` | máx=`0.9485`
- **Controle fora de domínio (Top-1 similarity):** média=`0.8637` | máx=`0.8744`
- **Threshold empírico sugerido:** `0.8759` (distância cosseno máxima: `0.1241`)

## 4. Catálogo Completo dos 555 Temas Extraídos e Avaliados
| ID | Termos Extraídos (Query Automática) | Docs Est. | Sim Top-1 | Precision@5 |
|---|---|---:|---:|---:|
| T001 | `dormi sono cansaço 8h-9h sim` | 136 | 0.8909 | 100% (5/5) |
| T002 | `encontro mast darling sexo 300mg` | 174 | 0.8997 | 80% (4/5) |
| T003 | `irritabilidade tristeza apatia --- alta` | 164 | 0.8820 | 80% (4/5) |
| T004 | `nicotina 600mg 30mg 6h-7h cimetidina` | 136 | 0.8961 | 100% (5/5) |
| T005 | `fontes informações caio users prompt` | 686 | 0.8999 | 100% (5/5) |
| T006 | `talvez usuário garantir parece citações` | 706 | 0.8970 | 100% (5/5) |
| T007 | `rheny fomos fui mãe divertido` | 111 | 0.8921 | 100% (5/5) |
| T008 | `ódio ciúmes discutimos foda-se cachorros` | 65 | 0.8717 | 0% (0/5) |
| T009 | `projeto powershell csv zip txt` | 569 | 0.9195 | 100% (5/5) |
| T010 | `tédio ansiedade dor emocional` | 45 | 0.8929 | 100% (5/5) |
| T011 | `verificar oficiais shizuku buscando confirmar` | 449 | 0.8871 | 100% (5/5) |
| T012 | `disse antes tempo apenas mim` | 111 | 0.8665 | 40% (2/5) |
| T013 | `tomei didn diazepam 20mg acordei` | 61 | 0.8785 | 80% (4/5) |
| T014 | `necessário criar incluir citar instruções` | 456 | 0.9008 | 100% (5/5) |
| T015 | `script adb conteúdo final código` | 462 | 0.8958 | 100% (5/5) |
| T016 | `chat novo project texto precisa` | 304 | 0.9124 | 100% (5/5) |
| T017 | `radical conversando she viemos incrível` | 45 | 0.8774 | 80% (4/5) |
| T018 | `linhas linha citação fonte caioaiarchive` | 373 | 0.8978 | 60% (3/5) |
| T019 | `uso dados crise cafeína resposta` | 660 | 0.8931 | 100% (5/5) |
| T020 | `buscar confiáveis audio_asset_pointer expiry_datetime pubmed` | 283 | 0.8957 | 60% (3/5) |
| T021 | `200mg saudades` | 37 | 0.8864 | 80% (4/5) |
| T022 | `casa pai real ficar comprei` | 117 | 0.8596 | 40% (2/5) |
| T023 | `ontem entrei desmame 50mg` | 47 | 0.8817 | 0% (0/5) |
| T024 | `downloads passo abrir data erro` | 158 | 0.8958 | 100% (5/5) |
| T025 | `versão amor completo todos deve` | 423 | 0.8615 | 60% (3/5) |
| T026 | `pdf gerar páginas documento docx` | 165 | 0.8852 | 100% (5/5) |
| T027 | `detalhes usamos oferecer usarei` | 233 | 0.8772 | 0% (0/5) |
| T028 | `quer importante ableton opção dentro` | 372 | 0.8968 | 100% (5/5) |
| T029 | `vamos write-host próximo resultado ps1` | 277 | 0.8930 | 80% (4/5) |
| T030 | `podemos precisamos passos devemos planejando` | 239 | 0.8752 | 40% (2/5) |
| T031 | `python usando scripts api criação` | 274 | 0.9092 | 100% (5/5) |
| T032 | `olanzapina cocaína risco contexto aripiprazol` | 123 | 0.9153 | 100% (5/5) |
| T033 | `10mg caps` | 31 | 0.8828 | 40% (2/5) |
| T034 | `libido zinco cite forte baixa` | 36 | 0.8896 | 100% (5/5) |
| T035 | `ver device problema celular devices` | 274 | 0.8873 | 100% (5/5) |
| T036 | `análise json subir analisar html` | 373 | 0.8965 | 100% (5/5) |
| T037 | `fizemos gozei terminamos` | 52 | 0.8620 | 0% (0/5) |
| T038 | `após são dias efeito dose` | 302 | 0.8926 | 100% (5/5) |
| T039 | `5mg 60mg depakene` | 30 | 0.8856 | 60% (3/5) |
| T040 | `pesquisa busca resultados relevantes bpd` | 232 | 0.8897 | 100% (5/5) |
| T041 | `indo enquanto cogumelos veterinário` | 50 | 0.8730 | 100% (5/5) |
| T042 | `procurar atualizadas achar variações precisas` | 220 | 0.8915 | 20% (1/5) |
| T043 | `fornecer detalhadas solicitado atualizados utilizar` | 201 | 0.8914 | 20% (1/5) |
| T044 | `corretamente shell pandoc connect garantindo` | 294 | 0.8813 | 80% (4/5) |
| T045 | `need file files portuguese like` | 155 | 0.8855 | 80% (4/5) |
| T046 | `amiga ficou vez violão explicar` | 26 | 0.8714 | 100% (5/5) |
| T047 | `seria quanto acho comprar possível` | 365 | 0.8771 | 20% (1/5) |
| T048 | `considerando mencionar sertralina entanto kwh` | 311 | 0.8874 | 80% (4/5) |
| T049 | `pacote cubase objetivo mnt denso` | 153 | 0.8908 | 100% (5/5) |
| T050 | `referências abstract amplie citadas` | 177 | 0.8899 | 60% (3/5) |
| T051 | `partição write disco windows testdisk` | 120 | 0.9202 | 100% (5/5) |
| T052 | `comecei duloxetina 25mg 240mg ando` | 26 | 0.8952 | 60% (3/5) |
| T053 | `subi chatgpt dois` | 32 | 0.8848 | 100% (5/5) |
| T054 | `encontrar procurando` | 147 | 0.8733 | 60% (3/5) |
| T055 | `dar pregabalina ponto alguns line-in` | 189 | 0.8870 | 100% (5/5) |
| T056 | `asset_pointer sediment size_bytes gizmo sanitized` | 94 | 0.8940 | 100% (5/5) |
| T057 | `pronto principal baixar sandbox cole` | 164 | 0.8726 | 60% (3/5) |
| T058 | `todas primeiro vst3 acordes visualização` | 150 | 0.9008 | 100% (5/5) |
| T059 | `números mclick obter marcadores incluem` | 133 | 0.9023 | 100% (5/5) |
| T060 | `amanhã parte estado reduzir central` | 45 | 0.8553 | 80% (4/5) |
| T061 | `evitar riscos dormir necessidade mês` | 320 | 0.8832 | 60% (3/5) |
| T062 | `caso minutos via midi usb` | 399 | 0.8709 | 100% (5/5) |
| T063 | `opções guitarra guitar alternativas plugins` | 221 | 0.8930 | 100% (5/5) |
| T064 | `todo sistema simples fica qualquer` | 165 | 0.8851 | 40% (2/5) |
| T065 | `tentar dmde setor inicialização boot` | 257 | 0.9248 | 100% (5/5) |
| T066 | `precisar ouvir virtual pagar sonho` | 200 | 0.8664 | 0% (0/5) |
| T067 | `upload sources` | 134 | 0.8617 | 80% (4/5) |
| T068 | `segurança medicamentos substâncias quetiapina útil` | 336 | 0.9078 | 100% (5/5) |
| T069 | `pasta ocr local atual comando` | 296 | 0.8972 | 100% (5/5) |
| T070 | `web extensões vídeo pesquisou ram` | 154 | 0.8904 | 80% (4/5) |
| T071 | `esteja cansado sentindo tendo planilha` | 141 | 0.8760 | 20% (1/5) |
| T072 | `ajudar podem especialmente explique raiva` | 169 | 0.8812 | 100% (5/5) |
| T073 | `base etapa apagar conversa iniciar` | 385 | 0.8803 | 100% (5/5) |
| T074 | `além disso querer ajude lxd` | 245 | 0.8869 | 0% (0/5) |
| T075 | `fiz medo merda` | 32 | 0.8803 | 40% (2/5) |
| T076 | `precise obw` | 121 | 0.8368 | 0% (0/5) |
| T077 | `oficial página claude cinema documentação` | 191 | 0.8863 | 100% (5/5) |
| T078 | `boa provavelmente lamotrigina ideia pouco` | 246 | 0.9018 | 100% (5/5) |
| T079 | `veio irritado consegui wilson felicidade` | 77 | 0.8548 | 0% (0/5) |
| T080 | `diretamente teclado hipomania música inglês` | 249 | 0.8815 | 60% (3/5) |
| T081 | `_04_indices_relatorios estrutura relatorio técnico caminho` | 196 | 0.9086 | 100% (5/5) |
| T082 | `noite vezes acordar sedação eixo` | 79 | 0.8899 | 100% (5/5) |
| T083 | `please language` | 19 | 0.8574 | 60% (3/5) |
| T084 | `markdown conversão converter libreoffice snapshot` | 149 | 0.9059 | 100% (5/5) |
| T085 | `espaço seguro filecite próxima ffmpeg` | 174 | 0.8879 | 100% (5/5) |
| T086 | `incluindo transtorno detalhado tabelas receptores` | 228 | 0.8787 | 60% (3/5) |
| T087 | `sugerir continuar devo facebook frente` | 188 | 0.8789 | 100% (5/5) |
| T088 | `pensando porra` | 113 | 0.8650 | 20% (1/5) |
| T089 | `estar comigo sei saber frase` | 216 | 0.8738 | 20% (1/5) |
| T090 | `efeitos tratamento paranoia estudos doses` | 185 | 0.8945 | 100% (5/5) |
| T091 | `pediu desculpas falei rude` | 98 | 0.8907 | 60% (3/5) |
| T092 | `baixo cordas colocar duas direto` | 238 | 0.8838 | 100% (5/5) |
| T093 | `adicionar piezos utilizando nativo adicione` | 174 | 0.8684 | 20% (1/5) |
| T094 | `image_asset_pointer fovea asset_pointer_link container_pixel_height container_pixel_width` | 55 | 0.9200 | 100% (5/5) |
| T095 | `dalle emu_omit_glimpse_image emu_patches_override is_no_auth_placeholder lpe_delta_encoding_channel` | 55 | 0.9288 | 100% (5/5) |
| T096 | `lpe_keep_patch_ijhw watermarked_asset_pointer height generation width` | 55 | 0.9093 | 100% (5/5) |
| T097 | `desde cofre gosto suspense` | 97 | 0.8667 | 100% (5/5) |
| T098 | `processo abas cpu renderização tirou` | 177 | 0.8787 | 100% (5/5) |
| T099 | `formato namorada openai_conversations_2026 mensagens conversas` | 234 | 0.9044 | 60% (3/5) |
| T100 | `ntfs tela backup print tamanho` | 102 | 0.8985 | 100% (5/5) |
| T101 | `relatório matriz evidências evidência atualizar` | 233 | 0.9040 | 100% (5/5) |
| T102 | `começar exatamente voltamos swap maju` | 157 | 0.8887 | 100% (5/5) |
| T103 | `online demorou faithcore-os estando` | 69 | 0.8925 | 100% (5/5) |
| T104 | `entender passou sou queria variant` | 138 | 0.8795 | 60% (3/5) |
| T105 | `responder chamou falou pessoa dizendo` | 143 | 0.8780 | 60% (3/5) |
| T106 | `deu certo abra irmos` | 67 | 0.8719 | 0% (0/5) |
| T107 | `versões` | 98 | 0.8907 | 60% (3/5) |
| T108 | `mandar mensagem grande faça aparecer` | 119 | 0.8736 | 100% (5/5) |
| T109 | `seguir copilot plug` | 150 | 0.8656 | 40% (2/5) |
| T110 | `analisando` | 191 | 0.8848 | 0% (0/5) |
| T111 | `devido truncada exibição` | 99 | 0.8840 | 80% (4/5) |
| T112 | `tive holambra` | 32 | 0.8391 | 40% (2/5) |
| T113 | `levar dexter existe maior psiquiatra` | 79 | 0.8580 | 100% (5/5) |
| T114 | `embora possa sinto perdi crises` | 168 | 0.8690 | 40% (2/5) |
| T115 | `irei` | 24 | 0.8441 | 0% (0/5) |
| T116 | `memantina relevante tdah bupropiona interações` | 72 | 0.9069 | 100% (5/5) |
| T117 | `might but without include using` | 92 | 0.8511 | 60% (3/5) |
| T118 | `calma sensação` | 43 | 0.8700 | 0% (0/5) |
| T119 | `conforme gasta` | 151 | 0.8512 | 20% (1/5) |
| T120 | `falar relação quase dizer tentando` | 63 | 0.8796 | 80% (4/5) |
| T121 | `favor fala verdade` | 34 | 0.8723 | 40% (2/5) |
| T122 | `tabela resumo elicit leitura off-label` | 182 | 0.9126 | 100% (5/5) |
| T123 | `tratar separar controle demais segura` | 116 | 0.8841 | 80% (4/5) |
| T124 | `lista clique candidatos pastas notas` | 243 | 0.8919 | 100% (5/5) |
| T125 | `monitor total chrome consumo botão` | 89 | 0.8945 | 100% (5/5) |
| T126 | `rodar colar exports manualmente log` | 200 | 0.8808 | 80% (4/5) |
| T127 | `manter vivaldi remover extensão principais` | 255 | 0.9010 | 100% (5/5) |
| T128 | `download sdcard zy22k49kjg android_backup pull` | 93 | 0.9136 | 100% (5/5) |
| T129 | `foco objetivos metilfenidato lisdexanfetamina brasil` | 172 | 0.9126 | 100% (5/5) |
| T130 | `perfeito android esp32 cmd app` | 202 | 0.8963 | 80% (4/5) |
| T131 | `pergunta energia clonidina borderline médico` | 175 | 0.9015 | 100% (5/5) |
| T132 | `saída entrada identificar filme compressor` | 207 | 0.8854 | 100% (5/5) |
| T133 | `poderia plaintext significa prática sentido` | 103 | 0.8637 | 60% (3/5) |
| T134 | `diga mandei parei gere quiser` | 136 | 0.8724 | 0% (0/5) |
| T135 | `criando echo diversas readme` | 189 | 0.8754 | 60% (3/5) |
| T136 | `verificando olhada` | 136 | 0.8737 | 40% (2/5) |
| T137 | `específicas` | 105 | 0.8749 | 0% (0/5) |
| T138 | `sendo humor amplo daylio mapa` | 193 | 0.8815 | 100% (5/5) |
| T139 | `focar` | 82 | 0.8470 | 0% (0/5) |
| T140 | `desse` | 86 | 0.9042 | 0% (0/5) |
| T141 | `outras padrão houver economizar euforia` | 149 | 0.8764 | 100% (5/5) |
| T142 | `projetos atlas automação testar projects` | 135 | 0.8946 | 100% (5/5) |
| T143 | `start serviço format out end` | 147 | 0.8730 | 60% (3/5) |
| T144 | `primeira função tarde cedo melhore` | 187 | 0.8728 | 40% (2/5) |
| T145 | `revisar` | 125 | 0.8661 | 40% (2/5) |
| T146 | `considerar` | 127 | 0.8696 | 20% (1/5) |
| T147 | `documentos obsidian` | 109 | 0.8896 | 100% (5/5) |
| T148 | `ris memória nomes revisão diagnóstico` | 91 | 0.8931 | 100% (5/5) |
| T149 | `did` | 11 | 0.8607 | 0% (0/5) |
| T150 | `ajustando formatação sairá` | 133 | 0.8786 | 40% (2/5) |
| T151 | `informação` | 92 | 0.8829 | 0% (0/5) |
| T152 | `100mg` | 15 | 0.8674 | 0% (0/5) |
| T153 | `tenha sido passado` | 130 | 0.8980 | 0% (0/5) |
| T154 | `problemas hiperfoco` | 128 | 0.8885 | 100% (5/5) |
| T155 | `caracteres partir painel imagens concluido` | 89 | 0.8922 | 100% (5/5) |
| T156 | `fiquei` | 33 | 0.8611 | 0% (0/5) |
| T157 | `gemini conta corpus registros a52s` | 125 | 0.8942 | 100% (5/5) |
| T158 | `line name seems citation since` | 87 | 0.8535 | 100% (5/5) |
| T159 | `sejam` | 93 | 0.8642 | 0% (0/5) |
| T160 | `falta tomar banho horas mda` | 198 | 0.8811 | 100% (5/5) |
| T161 | `máximo ideal geladeira exemplo transformar` | 110 | 0.8969 | 100% (5/5) |
| T162 | `ajustar hds` | 118 | 0.8608 | 20% (1/5) |
| T163 | `algumas aumenta estranho chat_message saiu` | 177 | 0.8881 | 60% (3/5) |
| T164 | `mantendo` | 93 | 0.8667 | 0% (0/5) |
| T165 | `manual teste macrodroid` | 105 | 0.8920 | 80% (4/5) |
| T166 | `nome campos crie imagem título` | 218 | 0.8619 | 100% (5/5) |
| T167 | `salvar lote all venv` | 138 | 0.8523 | 100% (5/5) |
| T168 | `áudio estiver modo notebook track` | 107 | 0.8971 | 100% (5/5) |
| T169 | `anterior completa nova operacional ação` | 230 | 0.8789 | 60% (3/5) |
| T170 | `rápido pressão faz teclas porta` | 181 | 0.8910 | 100% (5/5) |
| T171 | `valproato aumentar tpb estudo sintomas` | 66 | 0.9240 | 100% (5/5) |
| T172 | `possíveis categorias clínico critérios acha` | 139 | 0.8947 | 80% (4/5) |
| T173 | `copiar personalizadas macro -foregroundcolor pendrive` | 145 | 0.8859 | 40% (2/5) |
| T174 | `ferramentas manus` | 120 | 0.8834 | 100% (5/5) |
| T175 | `correto rodando reais montar correção` | 261 | 0.8763 | 60% (3/5) |
| T176 | `mostra letra aparece gib matar` | 172 | 0.8638 | 40% (2/5) |
| T177 | `referência` | 126 | 0.8850 | 20% (1/5) |
| T178 | `original cima textos hash cópia` | 186 | 0.8809 | 100% (5/5) |
| T179 | `validação sensível enviar keep índice` | 167 | 0.9014 | 100% (5/5) |
| T180 | `fez mandou` | 88 | 0.8640 | 0% (0/5) |
| T181 | `inspecionar` | 56 | 0.8708 | 0% (0/5) |
| T182 | `dessa` | 84 | 0.9029 | 0% (0/5) |
| T183 | `cadê assisti chave` | 6 | 0.8665 | 40% (2/5) |
| T184 | `português tutorial` | 117 | 0.8907 | 40% (2/5) |
| T185 | `deixar gain letras rig deixe` | 157 | 0.8792 | 60% (3/5) |
| T186 | `diretrizes clínica` | 71 | 0.8848 | 80% (4/5) |
| T187 | `seções` | 54 | 0.8769 | 0% (0/5) |
| T188 | `nesse fazendo magnésio mudança agudas` | 187 | 0.8945 | 40% (2/5) |
| T189 | `min inverno chuveiro estimativa aproximadamente` | 93 | 0.8937 | 100% (5/5) |
| T190 | `link compartilhar reverb` | 78 | 0.8536 | 40% (2/5) |
| T191 | `melhores funciona` | 53 | 0.8772 | 0% (0/5) |
| T192 | `meio fora leve muda cabo` | 79 | 0.8711 | 40% (2/5) |
| T193 | `vários juntos provável principalmente` | 108 | 0.8629 | 0% (0/5) |
| T194 | `disponível bash` | 129 | 0.8778 | 40% (2/5) |
| T195 | `consigo pessoas` | 84 | 0.8736 | 0% (0/5) |
| T196 | `abordagem` | 88 | 0.8670 | 0% (0/5) |
| T197 | `aumentei 150mg social` | 6 | 0.8836 | 40% (2/5) |
| T198 | `atuais` | 103 | 0.8722 | 20% (1/5) |
| T199 | `parque vegan` | 8 | 0.8527 | 40% (2/5) |
| T200 | `codeina` | 5 | 0.8519 | 60% (3/5) |
| T201 | `clara direta` | 100 | 0.8558 | 20% (1/5) |
| T202 | `ferramenta sex` | 105 | 0.8611 | 0% (0/5) |
| T203 | `captura screenshot` | 79 | 0.8675 | 100% (5/5) |
| T204 | `corrigir michael` | 120 | 0.8601 | 80% (4/5) |
| T205 | `cerca semana menor d-anfetamina usei` | 122 | 0.8822 | 20% (1/5) |
| T206 | `plano prompts perguntas limites fato` | 170 | 0.8847 | 80% (4/5) |
| T207 | `vim` | 9 | 0.8386 | 0% (0/5) |
| T208 | `explicando` | 107 | 0.9042 | 0% (0/5) |
| T209 | `dentista ajuda fumar redução extração` | 18 | 0.9147 | 100% (5/5) |
| T210 | `questão` | 68 | 0.8899 | 0% (0/5) |
| T211 | `ficamos` | 18 | 0.8635 | 0% (0/5) |
| T212 | `partes namorados` | 109 | 0.8754 | 40% (2/5) |
| T213 | `necessárias` | 56 | 0.8854 | 0% (0/5) |
| T214 | `sair deprimido senti morrer nathália` | 118 | 0.8694 | 80% (4/5) |
| T215 | `legal campo ruim` | 22 | 0.8564 | 20% (1/5) |
| T216 | `rota gpt novos code técnica` | 160 | 0.8892 | 80% (4/5) |
| T217 | `longo baseado manhã temperatura inicial` | 130 | 0.8729 | 80% (4/5) |
| T218 | `acredito` | 49 | 0.8738 | 0% (0/5) |
| T219 | `kratom` | 10 | 0.8587 | 100% (5/5) |
| T220 | `suficiente marcar voltou naltrexona` | 160 | 0.8861 | 80% (4/5) |
| T221 | `claro risperidona` | 148 | 0.8679 | 60% (3/5) |
| T222 | `segundo geral comum finalmente` | 100 | 0.8704 | 20% (1/5) |
| T223 | `list package false adb-zy22k49kjg-zegk7s count` | 148 | 0.9080 | 100% (5/5) |
| T224 | `porém impulsividade` | 83 | 0.8791 | 20% (1/5) |
| T225 | `precisão` | 100 | 0.8840 | 20% (1/5) |
| T226 | `diferença enorme sentiu semitons som` | 140 | 0.8923 | 100% (5/5) |
| T227 | `solução dashboard apps fio diy` | 164 | 0.8922 | 100% (5/5) |
| T228 | `conferir` | 65 | 0.8744 | 0% (0/5) |
| T229 | `específicos` | 80 | 0.8771 | 0% (0/5) |
| T230 | `janela escolha live partições insert` | 114 | 0.8800 | 100% (5/5) |
| T231 | `modelo modelos toda motor foto` | 138 | 0.8723 | 40% (2/5) |
| T232 | `posto` | 9 | 0.8653 | 0% (0/5) |
| T233 | `correta erros valor nunca ordem` | 250 | 0.8862 | 40% (2/5) |
| T234 | `also relevant evidence create ensure` | 79 | 0.8476 | 80% (4/5) |
| T235 | `exatas v6c` | 52 | 0.8618 | 80% (4/5) |
| T236 | `zero` | 96 | 0.8726 | 0% (0/5) |
| T237 | `bloco prints hora jsonl string` | 176 | 0.8737 | 100% (5/5) |
| T238 | `entrar regra aspirador quarto jogo` | 103 | 0.8673 | 100% (5/5) |
| T239 | `organizar` | 120 | 0.8642 | 60% (3/5) |
| T240 | `dailymed 70mg` | 37 | 0.8833 | 60% (3/5) |
| T241 | `normal mãos estranha eta 04_scripts` | 133 | 0.8917 | 20% (1/5) |
| T242 | `15mg` | 6 | 0.8813 | 60% (3/5) |
| T243 | `terminar coloquei chegar` | 105 | 0.8841 | 20% (1/5) |
| T244 | `apareceu rode triagem` | 97 | 0.8704 | 0% (0/5) |
| T245 | `itens trechos paddleocr validar google` | 118 | 0.8956 | 100% (5/5) |
| T246 | `número sites recursos` | 114 | 0.8780 | 40% (2/5) |
| T247 | `codeína morfina` | 10 | 0.8995 | 100% (5/5) |
| T248 | `estejam` | 48 | 0.8615 | 0% (0/5) |
| T249 | `várias última scaler últimos aluno` | 116 | 0.8730 | 100% (5/5) |
| T250 | `clicar linux pareamento punch pairing` | 103 | 0.8775 | 40% (2/5) |
| T251 | `único rodei wi-fi` | 129 | 0.8575 | 100% (5/5) |
| T252 | `corretas` | 51 | 0.8860 | 0% (0/5) |
| T253 | `interface latência` | 112 | 0.8788 | 100% (5/5) |
| T254 | `recuperação sector minitool setores volumes` | 107 | 0.8922 | 100% (5/5) |
| T255 | `adequado` | 81 | 0.8836 | 20% (1/5) |
| T256 | `passar` | 89 | 0.8685 | 0% (0/5) |
| T257 | `wav audio_transcription decoding_id end_timestamp interruptions` | 46 | 0.8966 | 100% (5/5) |
| T258 | `tanto odeio depende corpo tão` | 64 | 0.8694 | 40% (2/5) |
| T259 | `vazio tolerância achei splitting depuração` | 161 | 0.8747 | 20% (1/5) |
| T260 | `ambos aumento` | 52 | 0.8727 | 0% (0/5) |
| T261 | `perder frases costuma` | 111 | 0.8627 | 60% (3/5) |
| T262 | `acessar` | 60 | 0.8874 | 0% (0/5) |
| T263 | `original_audio_source pretokenized_vq start_timestamp word_transcription tool_audio_direction` | 39 | 0.9485 | 100% (5/5) |
| T264 | `comandos git` | 116 | 0.8851 | 80% (4/5) |
| T265 | `comparar trabalho comparação` | 58 | 0.8780 | 80% (4/5) |
| T266 | `transcription direction hospital audio_start_timestamp real_time_user_audio_video_asset_pointer` | 40 | 0.9163 | 100% (5/5) |
| T267 | `parar repetindo` | 114 | 0.8836 | 20% (1/5) |
| T268 | `muita bastante` | 91 | 0.8779 | 0% (0/5) |
| T269 | `exportar pedir export hipótese longitudinal` | 69 | 0.8835 | 60% (3/5) |
| T270 | `algum criou fazemos appdata` | 153 | 0.8777 | 40% (2/5) |
| T271 | `regras etapas bruto trabalhar ias` | 122 | 0.8836 | 100% (5/5) |
| T272 | `limite` | 136 | 0.8707 | 60% (3/5) |
| T273 | `rótulo ldx fda` | 48 | 0.8699 | 40% (2/5) |
| T274 | `nenhum -path path arquivo_longitudinal_caio_trabalho conteudo` | 150 | 0.9274 | 100% (5/5) |
| T275 | `realizar` | 41 | 0.8740 | 0% (0/5) |
| T276 | `atualização` | 59 | 0.8992 | 20% (1/5) |
| T277 | `aberto continua mão` | 112 | 0.8736 | 40% (2/5) |
| T278 | `próximos` | 119 | 0.8832 | 0% (0/5) |
| T279 | `diferentes clip` | 109 | 0.8706 | 60% (3/5) |
| T280 | `ler botões chatbot` | 121 | 0.8899 | 20% (1/5) |
| T281 | `shopping joguei` | 7 | 0.8290 | 20% (1/5) |
| T282 | `nível arquitetura whatsapp profissional personalidade` | 172 | 0.8796 | 80% (4/5) |
| T283 | `maneira` | 47 | 0.8700 | 0% (0/5) |
| T284 | `dosagem` | 40 | 0.8866 | 60% (3/5) |
| T285 | `vir` | 52 | 0.8531 | 0% (0/5) |
| T286 | `progresso` | 45 | 0.8658 | 40% (2/5) |
| T287 | `disponíveis` | 74 | 0.8781 | 0% (0/5) |
| T288 | `enviado` | 54 | 0.8772 | 0% (0/5) |
| T289 | `next avoid after uploaded first` | 65 | 0.8539 | 60% (3/5) |
| T290 | `recomendação pdfs máxima usa interessante` | 194 | 0.8872 | 80% (4/5) |
| T291 | `recentes` | 89 | 0.8798 | 0% (0/5) |
| T292 | `junto pânico ligado privação coração` | 109 | 0.8752 | 20% (1/5) |
| T293 | `estilo` | 92 | 0.8613 | 0% (0/5) |
| T294 | `exata` | 89 | 0.8482 | 0% (0/5) |
| T295 | `artigo` | 27 | 0.8831 | 20% (1/5) |
| T296 | `pedi` | 8 | 0.8528 | 0% (0/5) |
| T297 | `recente diários sensíveis sódio amostra` | 133 | 0.8829 | 100% (5/5) |
| T298 | `orientação mdma confusão combinação` | 83 | 0.8803 | 20% (1/5) |
| T299 | `adendo devem suba imprimir localmente` | 41 | 0.8796 | 100% (5/5) |
| T300 | `carregado` | 43 | 0.8900 | 40% (2/5) |
| T301 | `recomendações` | 49 | 0.9000 | 20% (1/5) |
| T302 | `vejo` | 48 | 0.8474 | 0% (0/5) |
| T303 | `certeza lógica inteiro peso agudo` | 90 | 0.8765 | 100% (5/5) |
| T304 | `volume size mande reconstruir músicas` | 122 | 0.8736 | 80% (4/5) |
| T305 | `system32 select-object get-childitem ---- length` | 39 | 0.8688 | 100% (5/5) |
| T306 | `conversamos` | 9 | 0.8877 | 0% (0/5) |
| T307 | `faço` | 24 | 0.8664 | 0% (0/5) |
| T308 | `horário perfil pico bula frequência` | 45 | 0.8706 | 100% (5/5) |
| T309 | `anteriores decisões analysis padrões planos` | 110 | 0.8886 | 100% (5/5) |
| T310 | `temos` | 81 | 0.8654 | 20% (1/5) |
| T311 | `protocolo v6d agregado candidato` | 101 | 0.9062 | 100% (5/5) |
| T312 | `gerado gerou criado sha256 utf-8` | 107 | 0.9000 | 100% (5/5) |
| T313 | `instalação instalar` | 54 | 0.8889 | 80% (4/5) |
| T314 | `realmente vendo visão jack` | 170 | 0.8623 | 20% (1/5) |
| T315 | `etc` | 149 | 0.8742 | 0% (0/5) |
| T316 | `volta museu her` | 81 | 0.8565 | 40% (2/5) |
| T317 | `continuidade contagem fase ideias próprio` | 111 | 0.8812 | 100% (5/5) |
| T318 | `avançar item join-path` | 81 | 0.8858 | 100% (5/5) |
| T319 | `auditoria colunas inventário decisão consultar` | 119 | 0.8779 | 60% (3/5) |
| T320 | `mesma fim` | 122 | 0.8882 | 0% (0/5) |
| T321 | `olha diz ambiente perto deixa` | 20 | 0.8764 | 80% (4/5) |
| T322 | `possivelmente` | 70 | 0.8816 | 0% (0/5) |
| T323 | `decidir` | 110 | 0.8560 | 0% (0/5) |
| T324 | `motivos` | 38 | 0.8794 | 0% (0/5) |
| T325 | `envolve sublingual` | 78 | 0.8973 | 60% (3/5) |
| T326 | `metadados contagens títulos raiz locais` | 117 | 0.8823 | 100% (5/5) |
| T327 | `novas processed existentes originais` | 96 | 0.8828 | 40% (2/5) |
| T328 | `check help inspect` | 53 | 0.8590 | 100% (5/5) |
| T329 | `esperado root cmax repetir` | 173 | 0.8759 | 20% (1/5) |
| T330 | `perguntou` | 53 | 0.8935 | 0% (0/5) |
| T331 | `voltar` | 96 | 0.8700 | 0% (0/5) |
| T332 | `more` | 51 | 0.8696 | 0% (0/5) |
| T333 | `extrair tee-object -append` | 97 | 0.8771 | 100% (5/5) |
| T334 | `qualidade` | 105 | 0.8840 | 0% (0/5) |
| T335 | `calcular tarifa` | 64 | 0.8682 | 100% (5/5) |
| T336 | `report pop about provide steps` | 69 | 0.8438 | 40% (2/5) |
| T337 | `xlsx planilhas` | 43 | 0.8960 | 80% (4/5) |
| T338 | `eficácia` | 41 | 0.8808 | 0% (0/5) |
| T339 | `lidar` | 42 | 0.8463 | 0% (0/5) |
| T340 | `cuidado psicose bons sentir` | 134 | 0.8696 | 20% (1/5) |
| T341 | `novamente` | 92 | 0.8796 | 0% (0/5) |
| T342 | `consulta custo` | 66 | 0.8745 | 60% (3/5) |
| T343 | `focando` | 36 | 0.8563 | 0% (0/5) |
| T344 | `fluxo configuração eficiente filtro` | 128 | 0.8683 | 100% (5/5) |
| T345 | `documents fullname utf8 -encoding` | 87 | 0.8676 | 0% (0/5) |
| T346 | `específico mecanismo` | 158 | 0.8585 | 0% (0/5) |
| T347 | `aba site navegador liberar` | 96 | 0.8754 | 60% (3/5) |
| T348 | `preços` | 28 | 0.8870 | 60% (3/5) |
| T349 | `fique` | 53 | 0.8754 | 0% (0/5) |
| T350 | `attached _adb-tls-connect _tcp` | 32 | 0.9208 | 100% (5/5) |
| T351 | `enter somente mostrar` | 47 | 0.8722 | 20% (1/5) |
| T352 | `fácil` | 70 | 0.8851 | 0% (0/5) |
| T353 | `interação exposição cyp2d6 causar dopamina` | 95 | 0.8992 | 100% (5/5) |
| T354 | `gerando` | 83 | 0.8638 | 0% (0/5) |
| T355 | `estimulantes monitoramento bpm sinal discutir` | 99 | 0.8909 | 80% (4/5) |
| T356 | `solicitação` | 47 | 0.8903 | 0% (0/5) |
| T357 | `focus only` | 60 | 0.8292 | 20% (1/5) |
| T358 | `confiável tornar` | 107 | 0.8656 | 20% (1/5) |
| T359 | `writing papa` | 73 | 0.8236 | 0% (0/5) |
| T360 | `citando` | 57 | 0.8713 | 0% (0/5) |
| T361 | `escrita buscou` | 106 | 0.8690 | 40% (2/5) |
| T362 | `acesso oferece` | 105 | 0.8647 | 0% (0/5) |
| T363 | `there which proceed` | 43 | 0.8490 | 20% (1/5) |
| T364 | `substituir` | 82 | 0.8836 | 20% (1/5) |
| T365 | `sumiu` | 16 | 0.8404 | 0% (0/5) |
| T366 | `mp4 format-table` | 26 | 0.8433 | 100% (5/5) |
| T367 | `acabo` | 9 | 0.8601 | 0% (0/5) |
| T368 | `ampla scispace` | 66 | 0.8387 | 40% (2/5) |
| T369 | `diferenças` | 29 | 0.9013 | 0% (0/5) |
| T370 | `carregados` | 37 | 0.8765 | 0% (0/5) |
| T371 | `três respostas` | 133 | 0.8866 | 0% (0/5) |
| T372 | `importantes depressão` | 144 | 0.8944 | 40% (2/5) |
| T373 | `densa` | 48 | 0.8491 | 20% (1/5) |
| T374 | `rápida rapidamente` | 112 | 0.8952 | 0% (0/5) |
| T375 | `motivado` | 10 | 0.8664 | 0% (0/5) |
| T376 | `detalhada` | 44 | 0.8888 | 0% (0/5) |
| T377 | `caractere` | 31 | 0.8619 | 0% (0/5) |
| T378 | `ajudará` | 19 | 0.8945 | 0% (0/5) |
| T379 | `pede` | 55 | 0.8585 | 0% (0/5) |
| T380 | `caminhos png info -filepath logs` | 140 | 0.8952 | 40% (2/5) |
| T381 | `inclui` | 105 | 0.8692 | 0% (0/5) |
| T382 | `them don numbers extract` | 46 | 0.8424 | 0% (0/5) |
| T383 | `termos` | 112 | 0.8747 | 40% (2/5) |
| T384 | `diretórios` | 34 | 0.8911 | 0% (0/5) |
| T385 | `entendi` | 55 | 0.8703 | 20% (1/5) |
| T386 | `deva` | 28 | 0.8431 | 0% (0/5) |
| T387 | `física funcional` | 92 | 0.8571 | 60% (3/5) |
| T388 | `completas` | 38 | 0.8718 | 0% (0/5) |
| T389 | `lines` | 30 | 0.8548 | 0% (0/5) |
| T390 | `pacotes` | 42 | 0.8719 | 60% (3/5) |
| T391 | `gravação gravar` | 53 | 0.8894 | 60% (3/5) |
| T392 | `fretboard plugin braço nota` | 27 | 0.9041 | 100% (5/5) |
| T393 | `blocos` | 81 | 0.8708 | 0% (0/5) |
| T394 | `específica` | 100 | 0.8745 | 0% (0/5) |
| T395 | `sugiro` | 45 | 0.8496 | 0% (0/5) |
| T396 | `suggest they` | 46 | 0.8625 | 0% (0/5) |
| T397 | `nessa` | 89 | 0.8741 | 20% (1/5) |
| T398 | `necessários` | 44 | 0.8981 | 0% (0/5) |
| T399 | `verificação` | 83 | 0.8814 | 40% (2/5) |
| T400 | `única` | 118 | 0.8728 | 0% (0/5) |
| T401 | `claras` | 39 | 0.8513 | 0% (0/5) |
| T402 | `medicação estimulante` | 52 | 0.9032 | 20% (1/5) |
| T403 | `finais` | 89 | 0.8712 | 40% (2/5) |
| T404 | `indica` | 69 | 0.8516 | 0% (0/5) |
| T405 | `toquei graves` | 9 | 0.8689 | 60% (3/5) |
| T406 | `dependendo` | 112 | 0.8585 | 0% (0/5) |
| T407 | `maybe` | 35 | 0.8603 | 0% (0/5) |
| T408 | `contém` | 114 | 0.8807 | 20% (1/5) |
| T409 | `valores` | 76 | 0.8713 | 0% (0/5) |
| T410 | `relacionados` | 48 | 0.8795 | 0% (0/5) |
| T411 | `seguida` | 41 | 0.8732 | 0% (0/5) |
| T412 | `aviso` | 51 | 0.8624 | 0% (0/5) |
| T413 | `sintaxe` | 40 | 0.8642 | 40% (2/5) |
| T414 | `normalmente` | 102 | 0.8798 | 0% (0/5) |
| T415 | `raw` | 51 | 0.8564 | 0% (0/5) |
| T416 | `exato` | 109 | 0.8497 | 20% (1/5) |
| T417 | `lembro` | 15 | 0.8475 | 0% (0/5) |
| T418 | `encontrei` | 55 | 0.8509 | 0% (0/5) |
| T419 | `farei` | 16 | 0.8292 | 0% (0/5) |
| T420 | `velocidade` | 63 | 0.9013 | 80% (4/5) |
| T421 | `área full` | 115 | 0.8617 | 20% (1/5) |
| T422 | `tarefa` | 92 | 0.8704 | 0% (0/5) |
| T423 | `destacar` | 33 | 0.8699 | 0% (0/5) |
| T424 | `exe` | 55 | 0.8584 | 60% (3/5) |
| T425 | `consolidado mestre` | 67 | 0.8699 | 100% (5/5) |
| T426 | `parâmetros` | 49 | 0.8762 | 0% (0/5) |
| T427 | `visíveis` | 34 | 0.8816 | 0% (0/5) |
| T428 | `cortar visual corte` | 36 | 0.8554 | 60% (3/5) |
| T429 | `funcionar` | 141 | 0.8755 | 0% (0/5) |
| T430 | `densas` | 21 | 0.8664 | 20% (1/5) |
| T431 | `everything` | 39 | 0.8692 | 0% (0/5) |
| T432 | `acessível` | 38 | 0.8975 | 0% (0/5) |
| T433 | `evitando` | 54 | 0.8602 | 0% (0/5) |
| T434 | `essencial` | 89 | 0.8875 | 20% (1/5) |
| T435 | `alterar` | 82 | 0.8668 | 0% (0/5) |
| T436 | `contrário` | 35 | 0.8847 | 0% (0/5) |
| T437 | `find` | 54 | 0.8655 | 0% (0/5) |
| T438 | `rótulos` | 33 | 0.8754 | 0% (0/5) |
| T439 | `mudar aglomerado` | 122 | 0.8659 | 20% (1/5) |
| T440 | `mencionou` | 43 | 0.8928 | 0% (0/5) |
| T441 | `ajuste` | 97 | 0.8741 | 40% (2/5) |
| T442 | `instrução` | 56 | 0.8884 | 0% (0/5) |
| T443 | `alternativa` | 86 | 0.8767 | 0% (0/5) |
| T444 | `execução` | 103 | 0.8959 | 0% (0/5) |
| T445 | `causado` | 31 | 0.8692 | 0% (0/5) |
| T446 | `orientações` | 41 | 0.8824 | 0% (0/5) |
| T447 | `assistindo` | 9 | 0.8793 | 0% (0/5) |
| T448 | `desses` | 52 | 0.8889 | 0% (0/5) |
| T449 | `faixas faixa` | 36 | 0.8703 | 20% (1/5) |
| T450 | `sesc` | 5 | 0.8593 | 80% (4/5) |
| T451 | `aplicar` | 67 | 0.8624 | 0% (0/5) |
| T452 | `explicação deixou` | 85 | 0.8771 | 0% (0/5) |
| T453 | `ficaram` | 33 | 0.8771 | 0% (0/5) |
| T454 | `direito superior inferior` | 94 | 0.8815 | 60% (3/5) |
| T455 | `necessária` | 50 | 0.8809 | 0% (0/5) |
| T456 | `automaticamente rag` | 142 | 0.8771 | 100% (5/5) |
| T457 | `assistimos` | 9 | 0.8603 | 0% (0/5) |
| T458 | `msearch` | 20 | 0.8539 | 100% (5/5) |
| T459 | `ajustes` | 66 | 0.8891 | 20% (1/5) |
| T460 | `sure make` | 30 | 0.8442 | 0% (0/5) |
| T461 | `css` | 20 | 0.9084 | 20% (1/5) |
| T462 | `listar` | 56 | 0.8655 | 0% (0/5) |
| T463 | `automatizar` | 27 | 0.8618 | 40% (2/5) |
| T464 | `nac ketamina` | 38 | 0.8746 | 100% (5/5) |
| T465 | `melhorar` | 83 | 0.9065 | 40% (2/5) |
| T466 | `consertar curto` | 13 | 0.8696 | 40% (2/5) |
| T467 | `usado serve` | 161 | 0.8614 | 20% (1/5) |
| T468 | `dado citrato` | 91 | 0.8624 | 100% (5/5) |
| T469 | `manifesto hashes encontrado` | 78 | 0.8660 | 100% (5/5) |
| T470 | `configurar` | 47 | 0.8631 | 0% (0/5) |
| T471 | `muitos` | 110 | 0.9007 | 0% (0/5) |
| T472 | `complementar` | 37 | 0.8705 | 40% (2/5) |
| T473 | `alterações` | 66 | 0.8850 | 20% (1/5) |
| T474 | `separados` | 37 | 0.8565 | 20% (1/5) |
| T475 | `conseguir` | 79 | 0.8673 | 0% (0/5) |
| T476 | `metformina` | 17 | 0.8757 | 100% (5/5) |
| T477 | `aparentemente` | 39 | 0.8633 | 0% (0/5) |
| T478 | `exportação` | 59 | 0.8810 | 20% (1/5) |
| T479 | `haja` | 29 | 0.8436 | 0% (0/5) |
| T480 | `semanas início` | 56 | 0.8893 | 0% (0/5) |
| T481 | `mft scan` | 41 | 0.8380 | 20% (1/5) |
| T482 | `concentrar` | 21 | 0.8562 | 40% (2/5) |
| T483 | `artefatos` | 49 | 0.8996 | 100% (5/5) |
| T484 | `houve teve` | 97 | 0.8842 | 0% (0/5) |
| T485 | `antigos` | 73 | 0.8779 | 20% (1/5) |
| T486 | `iremos` | 5 | 0.8523 | 0% (0/5) |
| T487 | `configurações` | 69 | 0.8829 | 20% (1/5) |
| T488 | `output` | 66 | 0.8554 | 0% (0/5) |
| T489 | `adequada` | 49 | 0.8830 | 20% (1/5) |
| T490 | `vale` | 93 | 0.8580 | 0% (0/5) |
| T491 | `esperar` | 61 | 0.8933 | 20% (1/5) |
| T492 | `sequência` | 95 | 0.8674 | 20% (1/5) |
| T493 | `definir` | 56 | 0.8629 | 0% (0/5) |
| T494 | `antigas` | 89 | 0.8765 | 0% (0/5) |
| T495 | `links` | 48 | 0.8699 | 20% (1/5) |
| T496 | `get import max` | 39 | 0.8504 | 0% (0/5) |
| T497 | `escolher` | 94 | 0.9019 | 0% (0/5) |
| T498 | `anexo` | 32 | 0.8681 | 40% (2/5) |
| T499 | `contendo` | 41 | 0.8716 | 0% (0/5) |
| T500 | `esclarecer` | 24 | 0.8905 | 0% (0/5) |
| T501 | `totalmente` | 73 | 0.8826 | 0% (0/5) |
| T502 | `evite` | 101 | 0.8553 | 0% (0/5) |
| T503 | `escrever` | 74 | 0.8837 | 20% (1/5) |
| T504 | `frames_asset_pointers video_container_asset_pointer` | 19 | 0.9221 | 100% (5/5) |
| T505 | `dispositivos` | 37 | 0.8807 | 0% (0/5) |
| T506 | `tentamos` | 10 | 0.8612 | 0% (0/5) |
| T507 | `externas` | 52 | 0.8845 | 0% (0/5) |
| T508 | `markers` | 33 | 0.8482 | 20% (1/5) |
| T509 | `necessary` | 31 | 0.8619 | 20% (1/5) |
| T510 | `pedido percebi` | 68 | 0.8735 | 0% (0/5) |
| T511 | `dúvida` | 53 | 0.8827 | 0% (0/5) |
| T512 | `limitações` | 79 | 0.8902 | 0% (0/5) |
| T513 | `seção` | 49 | 0.8764 | 20% (1/5) |
| T514 | `suporte` | 82 | 0.8703 | 0% (0/5) |
| T515 | `terminal` | 88 | 0.8603 | 20% (1/5) |
| T516 | `feita` | 64 | 0.8774 | 0% (0/5) |
| T517 | `grandes` | 97 | 0.8696 | 0% (0/5) |
| T518 | `enviou` | 33 | 0.8541 | 0% (0/5) |
| T519 | `antigo` | 116 | 0.8816 | 0% (0/5) |
| T520 | `anvisa` | 24 | 0.8708 | 80% (4/5) |
| T521 | `mencionando` | 25 | 0.8827 | 0% (0/5) |
| T522 | `respondendo` | 39 | 0.8797 | 0% (0/5) |
| T523 | `escala` | 90 | 0.8544 | 60% (3/5) |
| T524 | `visualizar` | 26 | 0.8666 | 0% (0/5) |
| T525 | `template` | 37 | 0.8634 | 0% (0/5) |
| T526 | `pesquisar` | 37 | 0.8898 | 0% (0/5) |
| T527 | `entregar` | 72 | 0.8715 | 0% (0/5) |
| T528 | `inteira` | 84 | 0.8667 | 0% (0/5) |
| T529 | `jeito` | 69 | 0.8602 | 0% (0/5) |
| T530 | `auc meia-vida concentração` | 30 | 0.8847 | 100% (5/5) |
| T531 | `diretório` | 34 | 0.9012 | 0% (0/5) |
| T532 | `recomendo` | 96 | 0.8774 | 0% (0/5) |
| T533 | `irá` | 13 | 0.8520 | 0% (0/5) |
| T534 | `exatos` | 36 | 0.8534 | 0% (0/5) |
| T535 | `corretos` | 27 | 0.8674 | 0% (0/5) |
| T536 | `estável` | 124 | 0.8751 | 0% (0/5) |
| T537 | `atualizada` | 45 | 0.9121 | 0% (0/5) |
| T538 | `facilitar` | 28 | 0.8698 | 0% (0/5) |
| T539 | `usada` | 85 | 0.8702 | 0% (0/5) |
| T540 | `método` | 112 | 0.8713 | 0% (0/5) |
| T541 | `explorar` | 27 | 0.8716 | 0% (0/5) |
| T542 | `details` | 32 | 0.8784 | 20% (1/5) |
| T543 | `visando` | 11 | 0.8540 | 0% (0/5) |
| T544 | `deseja` | 37 | 0.8969 | 0% (0/5) |
| T545 | `pesquisando` | 42 | 0.8889 | 0% (0/5) |
| T546 | `patterns` | 35 | 0.8640 | 40% (2/5) |
| T547 | `current` | 38 | 0.8508 | 0% (0/5) |
| T548 | `envie` | 79 | 0.8601 | 0% (0/5) |
| T549 | `especificamente` | 50 | 0.8891 | 0% (0/5) |
| T550 | `daqui` | 47 | 0.8456 | 0% (0/5) |
| T551 | `limpo` | 123 | 0.8539 | 40% (2/5) |
| T552 | `migração` | 26 | 0.8896 | 0% (0/5) |
| T553 | `menciona` | 36 | 0.8584 | 0% (0/5) |
| T554 | `contar` | 37 | 0.8586 | 0% (0/5) |
| T555 | `causa` | 102 | 0.8764 | 20% (1/5) |