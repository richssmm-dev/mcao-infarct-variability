# Protocolo de revisão sistemática e metanálise

**Variabilidade do volume de infarto em modelos de oclusão da artéria cerebral média em roedores: revisão sistemática e metanálise de grupos controle para subsidiar o cálculo de tamanho amostral**

*Versão 0.3, 2026-11-13: decisões de método aprovadas pelo PI após o piloto. Pendentes apenas dados administrativos (equipe, financiamento, conflitos de interesse, cronograma). Formato PRISMA-P 2015, adaptado a estudos em animais (SYRCLE). Destino do registro: OSF Registries, com tentativa paralela no PROSPERO (ver item 2).*

> Itens marcados **[DECISÃO]** dependem de informação do PI. O piloto (item 9.4) já foi feito, e as decisões que dependiam dele estão registradas no texto com data.

---

## 1. Identificação

| Campo | Conteúdo |
|---|---|
| Título | Infarct volume variability in rodent middle cerebral artery occlusion models: a systematic review and meta-analysis of control groups to inform sample size calculation |
| Tipo | Revisão sistemática com metanálise de grupos controle (meta-pesquisa) de estudos em animais |
| Atualização? | Não. Estudo novo, que amplia Ström et al. 2013, Ingberg et al. 2016 e Usui et al. 2021 (ver `reports/00_gap_analysis.md`) |
| Investigador responsável | Richard Simon Machado (UDESC, Departamento de Ciências Biológicas) |
| Demais autores e funções | **[DECISÃO]** listar revisores humanos, estatístico e conferente da extração |
| Financiamento | **[DECISÃO]** |
| Conflitos de interesse | **[DECISÃO]** |
| Uso de inteligência artificial | Triagem e extração assistidas por modelo de linguagem, com conferência humana em amostras aleatórias (itens 9 e 10). Será declarado no registro e no manuscrito |

## 2. Registro

- **Primário: OSF Registries**, modelo "Preclinical Systematic Review & Meta-analysis" ou "Generalized Systematic Review". O OSF aceita meta-pesquisa sem restrição.
- **PROSPERO:** aceita revisões de estudos em animais com desfecho de saúde. Não é certo que aceite uma revisão cujo objeto é a variabilidade em grupos controle, e não a eficácia de uma intervenção. Submeter também ao PROSPERO e, se for recusado, citar só o OSF (aprovado pelo PI em 2026-11-13).
- **Registro efetivado: PROSPERO CRD420261636036.** O registro foi iniciado antes do início da extração de dados (Fase 4), com o protocolo versão 0.3 (2026-11-13) já concluído, e os campos restantes do formulário foram preenchidos em 2026-12-23/24 com o plano tal como estava antes da extração. As emendas de dezembro de 2026 (item 16) são posteriores e entram como revisão do registro, na trilha de auditoria do PROSPERO, e são declaradas no manuscrito. O piloto (item 9.4) antecede o registro e é declarado como tal.

## 3. Introdução

### 3.1 Justificativa
Todo estudo experimental com MCAO precisa justificar o tamanho amostral (ARRIVE 2.0, item 2b). Na prática, os autores tiram a estimativa de variabilidade de um único estudo prévio ou do próprio laboratório. As três meta-pesquisas existentes sobre variabilidade em grupos controle (Ström 2013, ratos, dados até 2011; Ingberg 2016, camundongos, até 2012; Usui 2021, ratos, base CAMARADES) não fornecem intervalos de predição, tabelas de tamanho amostral nem ferramenta de uso direto. A mortalidade foi reportada em só 16% dos grupos controle de camundongos (Ingberg 2016).

### 3.2 Objetivos
1. Estimar, por estrato de modelo, o volume de infarto esperado e a sua variabilidade (SD e coeficiente de variação, CV) nos grupos controle isquêmicos de ratos e camundongos submetidos a MCAO, com intervalos de confiança e de predição de 95%.
2. Identificar características do modelo, dos animais e da quantificação associadas à variabilidade (meta-regressão do log CV).
3. Estimar a mortalidade e a taxa de exclusão nos grupos controle, por estrato.
4. Descrever a tendência temporal (2000–2025) da variabilidade e da qualidade de relato.
5. Avaliar se a falta de relato de mortalidade e exclusões se associa a menor variabilidade aparente (possível viés de atrito).
6. Traduzir as estimativas em tabelas de tamanho amostral e em uma calculadora online aberta.

## 4. Pergunta de pesquisa (adaptação de PICO para grupos controle)

| Elemento | Definição |
|---|---|
| População | Ratos e camundongos de qualquer linhagem, sexo e idade submetidos a isquemia cerebral focal por MCAO |
| "Exposição" de interesse | Ser grupo controle isquêmico: veículo, nenhum tratamento ou procedimento equivalente (sham do tratamento, não da isquemia) |
| Comparações | Entre estratos de características do modelo (espécie, linhagem, sexo, método e duração da oclusão, anestesia, monitoramento do FSC, método e momento da quantificação, entre outras) |
| Desfecho primário | Variabilidade do volume de infarto: SD e CV (= SD/média) |
| Desfechos secundários | Volume de infarto médio; mortalidade; taxa de exclusão e motivos; variabilidade de escores neurológicos; qualidade de relato e risco de viés ao longo do tempo |

## 5. Critérios de elegibilidade

### 5.1 Inclusão (todos obrigatórios)
1. Estudo original, in vivo, em ratos ou camundongos.
2. Isquemia focal por oclusão da artéria cerebral média: filamento intraluminal (transitória ou permanente), oclusão distal por eletrocoagulação, ligadura, clipe ou cloreto férrico (FeCl₃) (com ou sem oclusão das carótidas) ou modelo embólico (coágulo autólogo ou trombina in situ).
3. Pelo menos um grupo controle isquêmico que recebeu veículo, nenhum tratamento ou um procedimento equivalente sem princípio ativo.
4. Volume (ou tamanho) de infarto do grupo controle reportado com medida de tendência central, medida de dispersão e número de animais, ou dados que permitam derivá-los (incluindo gráficos digitalizáveis e dados individuais).
5. Artigo completo publicado em periódico revisado por pares. Preprints entram só em análise de sensibilidade (aprovado pelo PI em 2026-11-13).

### 5.2 Exclusão
1. Isquemia global, fototrombose, endotelina-1 e hipóxia-isquemia neonatal (Rice-Vannucci). Ficam fora desta revisão, sem conjunto exploratório (aprovado pelo PI em 2026-11-13).
2. Grupos controle com comorbidade induzida ou genética (hipertensão, diabetes, obesidade, envelhecimento como intervenção, knockout), exceto quando a comorbidade for a característica de interesse. Esses grupos entram como subgrupo (variável `comorbidity_model`), fora da análise principal de animais saudáveis. Linhagens espontaneamente hipertensas (SHR, SHRSP) entram como subgrupo de comorbidade.
3. Controle que recebeu qualquer intervenção ativa, inclusive pré-condicionamento, hipotermia ou anestesia diferente como parte do experimento.
4. Revisões, editoriais, cartas sem dados originais, resumos de congresso, estudos in vitro ou ex vivo, estudos em outras espécies.
5. Grupo sem n informado e sem possibilidade de derivá-lo.
6. Dados duplicados (o mesmo grupo publicado em mais de um artigo): mantém-se a publicação mais completa.

### 5.3 Sem restrição
Idioma (a tradução de artigos não ingleses será feita com ferramenta automática e registrada), país, linhagem, sexo, idade, desfecho temporal.

## 6. Fontes de informação

| Fonte | Acesso | Observação |
|---|---|---|
| PubMed/MEDLINE | API E-utilities | Fonte principal; universo de amostragem |
| Europe PMC | API REST | Captura registros fora do MEDLINE |
| Embase | Se houver acesso institucional do PI | Exportação RIS feita pelo PI |
| Web of Science Core Collection | Se houver acesso institucional do PI | Exportação RIS ou texto delimitado |
| Scopus | Se houver acesso institucional do PI | Exportação RIS ou CSV |

As bases sem acesso institucional ficam fora; nesse caso, a busca usa só PubMed e Europe PMC, e isso é declarado como limitação (aprovado pelo PI em 2026-11-13).

Data de corte da busca: 31/12/2025, com inclusão de anos completos 2000–2025 (aprovado pelo PI em 2026-11-13). A busca será repetida antes da análise se o intervalo for maior que 12 meses.

## 7. Estratégia de busca

Strings completas em `protocol/search_strategies.md`. A estratégia combina os blocos de modelo e espécie e exclui revisões, comentários e editoriais. **Não há bloco de desfecho** (decisão do PI em 2026-11-13). No piloto, esse bloco deixava de fora cerca de 45% dos estudos elegíveis, porque muitos estudos relatam o volume de infarto só no texto completo (`reports/01_pilot_fulltext_yield.md`). A sensibilidade da string será testada contra um conjunto de 20 estudos sabidamente elegíveis indicados pelo PI. A meta é recuperar ≥ 19/20 em PubMed.

## 8. Estratégia de amostragem

Desenho aprovado na Fase 0 e confirmado após o piloto (PI, 2026-11-13): **amostra aleatória estratificada por ano de publicação** (2000–2025). A alocação é proporcional: cerca de 12% dos registros de cada ano, com mínimo de 30 por ano. Cada registro é atribuído a um único ano, o da data de publicação principal. A semente fica registrada no script.

- Universo: registros deduplicados de todas as fontes (PubMed, Europe PMC, Embase, Scopus, Web of Science), com ano de publicação entre 2000 e 2025, excluindo preprints. **Regra harmonizada de título/resumo** (emenda aprovada pelo PI em 2026-11-20): registros encontrados só no Embase, no Scopus ou no WoS entram no universo apenas se o título ou o resumo contiver um termo do bloco de modelo (#1), exigência que as estratégias do PubMed e do Europe PMC já cumprem. Os registros recuperados só pela indexação dessas bases (Emtree, KeyWords Plus, termos indexados do Scopus) são contados no PRISMA 2020 como "registros removidos por critério automático de título/resumo". Motivo: na deduplicação provisória, apenas 1% dos registros exclusivos do Embase e 8% dos do WoS citavam o modelo no título ou no resumo.
- Tamanho: **N = 2.000 registros** (aprovado pelo PI em 2026-11-13). Rendimento esperado, segundo o piloto: cerca de 72% de elegibilidade × 1,44 grupo por estudo ≈ 2.000 grupos controle. A meta é de 800 a 2.000 grupos. Se a elegibilidade observada nas primeiras 500 triagens de texto completo ficar abaixo de 50%, o PI decide se amplia a amostra. A ampliação será um sorteio adicional com a mesma estratificação, registrado como emenda.
- Registros que entram na amostra são triados integralmente. Os demais não são triados. Os números entram no fluxograma PRISMA 2020 como "registros não selecionados para triagem (amostragem aleatória)".
- Ponderação: como a alocação é proporcional, a amostra é autoponderada. Não há pesos amostrais na análise.

- **Amostragem em duas fases dos textos completos** (emenda aprovada pelo PI em 2026-11-26; `analysis/21_two_phase_fulltext_sample.py`). Entre os 1.400 textos que só podiam ser obtidos pelo PI, os registros foram divididos em dois estratos:
  - estrato A (título/resumo cita volume ou tamanho de infarto/lesão, TTC ou trifeniltetrazólio; 714 registros): todos são obtidos;
  - estrato B (sem essa menção; 686 registros): amostra aleatória simples de 150 (semente 20261126), com peso amostral de 686/150 = 4,57.
  Os textos já disponíveis por acesso aberto ou pelo Zotero não foram subamostrados (peso 1). Motivo: no teste de extração, a maior parte das exclusões no texto completo foi por ausência de volume de infarto (E5), informação que o resumo costuma antecipar. O estrato B não é excluído, porque estudos que não citam o infarto no resumo podem ter variabilidade diferente. Análise de sensibilidade: estimativas com e sem os pesos amostrais, e comparação do CV entre os estratos.

## 9. Seleção dos estudos

### 9.1 Gerenciamento
Deduplicação por DOI, PMID e título normalizado (minúsculas, sem pontuação), com revisão manual dos pares suspeitos. Software: scripts em R versionados.

### 9.2 Triagem por título e resumo
Dois revisores independentes (duas passagens de modelo de linguagem com prompts diferentes e cegas entre si), com regras de elegibilidade codificadas e códigos de exclusão ordenados. Conflitos vão para um terceiro revisor adjudicador. Em caso de dúvida, o registro segue para o texto completo.

Controle de qualidade: amostra aleatória de 10% revisada pelo PI. Cálculo de kappa de Cohen e PABAK entre a decisão final automática e a do PI. Critério de aceitação: kappa ≥ 0,70 e nenhum falso negativo sem explicação. Se o critério falhar, as regras serão refinadas e a triagem repetida.

### 9.3 Triagem por texto completo
Mesmo esquema de dois revisores e adjudicador. O motivo de exclusão é registrado em um único código, na primeira razão aplicável desta ordem: (1) não é estudo original in vivo; (2) espécie; (3) modelo de isquemia; (4) sem grupo controle elegível; (5) sem volume de infarto; (6) sem dispersão ou n; (7) duplicata.

Textos completos: acesso aberto via Europe PMC e Unpaywall. Os demais são obtidos pelo PI e colocados em `data/raw/pdfs/` (fora do controle de versão).

### 9.4 Piloto
Antes do registro, 150 registros aleatórios do universo PubMed serão triados até o texto completo para estimar: (i) a fração elegível; (ii) os grupos controle por estudo; (iii) a proporção com dispersão ambígua (SD ou SEM); (iv) a proporção com valores só em figura; (v) a frequência de relato de mortalidade. Adicionalmente, 100 registros que só aparecem na busca sem o bloco de desfecho serão triados para estimar a perda de sensibilidade desse bloco. Os resultados definem N (item 8) e o universo (com ou sem bloco de desfecho).

**Resultados do piloto (2026-11-12/13; `reports/01_pilot_TA_screening.md` e `reports/01_pilot_fulltext_yield.md`):**
- Triagem por título e resumo: 245 de 250 registros avançaram.
- Texto completo: obtido para 60 registros, todos de acesso aberto.
- Elegibilidade:
  - 91% com o bloco de desfecho (29/32);
  - 57% entre os registros que só aparecem sem o bloco (16/28).
- 1,44 grupo controle por estudo.
- Valor do controle só em figura: 72% dos grupos.
- Tipo de dispersão: SEM 45%, SD 42%, sem rótulo 3%.
- Mortalidade relatada em 22% dos estudos.
- Unidade "%" sem denominador especificado: 35% dos grupos.

Decisões do PI tomadas com base no piloto:
- universo sem bloco de desfecho e N = 2.000 (aprovados);
- unidade "%" sem denominador: categoria própria, analisada à parte (aprovado em 2026-11-13; item 12.1);
- regras adicionais de contagem de grupos no item 10.1 (aprovadas em 2026-11-13).

## 10. Extração de dados

### 10.1 Unidade de análise e hierarquia
Uma linha por grupo controle, com identificadores aninhados `study_id > experiment_id > group_id`. Um estudo pode ter vários grupos controle (por exemplo, momentos de avaliação ou durações de oclusão diferentes). Quando o mesmo grupo controle serve a vários grupos tratados, ele é extraído **uma vez só**.

Regras definidas a partir do piloto (aprovadas pelo PI em 2026-11-13):
- (a) Medidas repetidas nos mesmos animais (por exemplo, RM nos dias 2, 4 e 16) formam um único grupo. A análise principal usa o momento mais próximo de 24 h; os outros momentos são registrados como dado secundário.
- (b) Controles "vetor vazio", "shRNA não alvo", "IgG controle" e equivalentes são controles elegíveis. O tipo fica registrado em `control_type`.
- (c) Oclusão distal por FeCl₃ entra como oclusão distal da ACM.

Quando o mesmo grupo de animais é medido em mais de um momento ou por mais de um método (por exemplo, RM a 24 h e TTC a 72 h), cada medida é registrada. A análise principal usa uma medida por grupo, conforme esta regra de prioridade: o momento mais próximo de 24 h, depois TTC, depois a unidade mais frequente.

### 10.2 Campos
Dicionário completo em `data/data_dictionary.csv` (Fase 4). Os grupos de campos são:

- **Estudo:** doi, pmid, primeiro autor, ano, país (do autor correspondente), periódico, fonte de financiamento, declaração de conflito de interesse.
- **Animais:** espécie, linhagem, sexo, idade (semanas), peso (g), fornecedor, modelo de comorbidade.
- **Modelo:** tipo de controle (`control_type`: veículo, sem tratamento, vetor vazio/shRNA não alvo, IgG controle, selvagem sem tratamento, outro), método de oclusão, tipo e revestimento do filamento, diâmetro do filamento, duração da oclusão (min), permanente ou transitória, reperfusão confirmada, monitoramento do FSC por laser Doppler, limiar de redução do FSC, agente anestésico, duração da anestesia, controle de temperatura, experiência do cirurgião reportada.
- **Medida do desfecho:** método (TTC, RM, histologia), momento da avaliação (h), espessura da fatia (mm), correção de edema, unidade reportada, categoria de unidade.
- **Resultados:** n alocado, n analisado, média, valor de dispersão, tipo de dispersão (SD, SEM, IC, IIQ), mediana, IIQ, amplitude, origem do valor (texto, tabela, figura), sinalizador de digitalização, sinalizador de ambiguidade e nota.
- **Secundários:** mortalidade (n), excluídos (n), motivos de exclusão, escala de escore neurológico, média e dispersão do escore.
- **Rigor:** randomização, ocultação da alocação, cirurgia cega, avaliação cega do desfecho, cálculo amostral reportado, critérios de exclusão pré-especificados, declaração de conformidade com ARRIVE, aprovação ética.
- **Proveniência:** página, tabela ou figura de origem, confiança do extrator (0–1).

### 10.3 Regras de extração
1. **Nada é inferido em silêncio.** Se a barra de erro não for identificada como SD ou SEM, `dispersion_type = "unclear"`, `ambiguity_flag = 1` e o motivo vai para a nota. Grupos ambíguos ficam de fora da análise principal e entram na de sensibilidade (item 12.6), assumindo SEM (cenário conservador, que dá CV maior).
2. "Se não foi descrito, não foi feito" vale só para os itens de rigor (codificados como "não reportado", nunca como "não").
3. Se o n for dado como faixa ("n = 8–10"), usa-se o menor valor e o grupo é sinalizado.
4. **Valores digitalizados** (WebPlotDigitizer ou equivalente) recebem `digitized_flag = 1` e ficam em colunas separadas dos valores de texto e tabela. Cada digitalização registra a figura, o painel e a calibração dos eixos.
5. Dados individuais (gráficos de pontos) são digitalizados ponto a ponto quando possível, e a média e o SD são calculados a partir deles.

### 10.4 Controle de qualidade da extração
Dupla extração independente (duas passagens) com conciliação. Amostra aleatória de 20% dos grupos conferida pelo PI contra o PDF. Concordância reportada por campo: kappa para campos categóricos; coeficiente de correlação intraclasse e erro relativo absoluto mediano para campos numéricos. Campo com concordância < 0,80 é reextraído integralmente.

## 11. Avaliação de risco de viés e qualidade de relato

- **SYRCLE** (Hooijmans et al. 2014): 10 domínios, julgados como baixo, alto ou incerto risco, por estudo.
- **Checklist CAMARADES** (10 itens; Macleod et al. 2004): escore de 0 a 10, usado como moderador contínuo.
- Os dois instrumentos são aplicados no nível do estudo. Por se tratar de grupos controle, os domínios de desempenho e de detecção relacionados à intervenção são interpretados como risco de viés **na estimativa do grupo controle** (por exemplo, exclusões pós-randomização não reportadas).
- Ano a ano: proporção de estudos que reportam randomização, cegamento da indução e da avaliação, cálculo amostral e critérios de exclusão.

## 12. Síntese dos dados

### 12.1 Padronização
- **SEM → SD:** SD = SEM × √n, com o n analisado.
- **IC95% → SD:** SD = √n × (limite superior − limite inferior) / (2 × t₀,₉₇₅;n−1). Usa-se a distribuição t porque os grupos são pequenos.
- **Mediana e IIQ (ou amplitude) → média e SD:** média por Luo et al. 2018 e SD por Wan et al. 2014 (pacote `estmeansd` ou fórmulas fechadas). Todas as conversões recebem `converted_flag = 1`.
- **Unidades:** a análise é feita separadamente em cada categoria. São elas: (a) mm³; (b) % do hemisfério ipsilateral; (c) % do hemisfério contralateral (edema corrigido); (d) % do cérebro inteiro; (e) outras (por exemplo, área em mm² de fatia única), estas só descritas; (f) **"% sem denominador especificado"**: o artigo dá o infarto em percentagem sem dizer se é do hemisfério ou do cérebro. A categoria (f) é analisada à parte, como as demais (decisão do PI em 2026-11-13). No piloto, ela correspondeu a 35% dos grupos. **As unidades não são misturadas na análise principal.** O CV, por ser adimensional, permite uma análise secundária conjunta de todas as unidades, com a categoria de unidade como moderador.

### 12.2 Regras de plausibilidade (sinalização para revisão do PI; nada é excluído automaticamente)
- Média > 100% do hemisfério ou do cérebro.
- CV < 10%, sugerindo SEM rotulado como SD. Esse limiar é pré-especificado com base no CV típico de 23–30% das meta-pesquisas anteriores, o que corresponde a um CV aparente de ~8–10% quando um SEM com n ≈ 9 é lido como SD.
- CV > 100%.
- Volume em mm³ fora de faixas plausíveis por espécie (rato > 600 mm³; camundongo > 150 mm³) (aprovado pelo PI em 2026-11-13).
- n analisado > n alocado; mortalidade > n alocado.

### 12.3 Medidas de efeito
Para cada grupo controle *i* (no metafor, `escalc`):
- **MN:** média bruta, por categoria de unidade.
- **SDLN:** ln(SD) com correção de viés, yᵢ = ln(SDᵢ) + 1/[2(nᵢ − 1)], vᵢ = 1/[2(nᵢ − 1)].
- **CVLN:** ln(CV) com correção de viés e variância amostral de Nakagawa et al. 2015.

### 12.4 Modelo
Metanálise multinível de efeitos aleatórios (`metafor::rma.mv`, REML) com efeitos aleatórios de estudo e de grupo dentro do estudo (`random = ~ 1 | study_id / group_id`). Se houver experimentos com múltiplos grupos no mesmo estudo, acrescenta-se o nível de experimento quando ele melhorar o ajuste (AICc). Testes e IC com ajuste de Knapp-Hartung (`test = "t"`).

Para cada estrato, são reportados: estimativa agrupada com IC95%, **intervalo de predição de 95%** (estimativa principal para planejar um novo estudo), σ² por nível e I² multinível. As estimativas em escala log são retransformadas para SD e CV.

**Estratos primários** (combinação mínima reportada): espécie × categoria de unidade × tipo de oclusão (transitória ou permanente) × método (filamento, distal, embólico). Estratos secundários incluem linhagem, sexo e faixa de duração da oclusão (≤ 45, 60, 90, ≥ 120 min). Um estrato só é reportado com **≥ 10 grupos de ≥ 5 estudos**. Abaixo disso, ele é descrito sem estimativa agrupada.

### 12.5 Meta-regressão
lnCV ~ espécie, linhagem, sexo, duração da oclusão, método de oclusão, anestésico, laser Doppler (sim, não ou não reportado), método de quantificação, momento da avaliação, correção de edema, ano de publicação (centrado) e escore CAMARADES. Modelos univariados e um modelo multivariado pré-especificado com espécie, método, duração, laser Doppler, quantificação e ano. Categorias com menos de 5 grupos são agrupadas em "outras". Os dados faltantes ficam como categoria "não reportado", sem imputação na análise principal. A imputação múltipla entra como sensibilidade. Colinearidade avaliada pelo GVIF.

Como a variabilidade escala com a média (lei de Taylor), o lnCV já ajusta para a média. Uma análise complementar usa lnSD com ln(média) como covariável.

### 12.6 Análises de sensibilidade (pré-especificadas)
1. Excluindo valores digitalizados.
2. Excluindo dispersões convertidas (SEM, IC, IIQ).
3. Incluindo os grupos com ambiguidade SD/SEM, nos dois cenários (todos SD; todos SEM).
4. Restringindo a estudos com laser Doppler.
5. Excluindo grupos com sinais de plausibilidade não resolvidos.
6. Restringindo a estudos com baixo risco de viés em ≥ 5 domínios SYRCLE.
7. Um grupo controle por estudo (o maior n).
8. Incluindo preprints.

### 12.7 Desfechos secundários
- **Mortalidade e exclusão:** proporções agrupadas por estrato. Modelo principal: GLMM binomial com efeitos aleatórios de estudo (`rma.glmm`, measure "PLO"), que lida bem com proporções 0%. Sensibilidade: transformação de Freeman-Tukey com retrotransformação pela média harmônica.
- **Escores neurológicos:** CV por escala, só para escalas com dados suficientes (≥ 10 grupos).
- **Volume médio:** MN por estrato e unidade, com intervalo de predição.

### 12.8 Análise temporal
Meta-regressão de lnCV no ano (linear e spline cúbico restrito com 3 nós). Regressão logística do relato de cada item de rigor no ano.

### 12.9 Viés de atrito
Comparação de lnCV entre grupos de estudos que (a) reportam mortalidade e exclusões, (b) reportam só uma das duas e (c) não reportam nenhuma. A hipótese é que (c) mostra menor variabilidade aparente. Feita por meta-regressão multinível, com ajuste para espécie, método e unidade.

### 12.10 Viés de publicação e de pequenos estudos
O viés de publicação clássico (seleção por significância) não se aplica diretamente a grupos controle. Mesmo assim, será examinada a relação entre lnCV e n (gráfico de funil de lnCV contra 1/√(n−1); regressão de Egger multinível) como indicador de efeitos de pequenos estudos.

## 13. Tabelas de tamanho amostral

Para cada estrato com estimativa agrupada: n por grupo necessário para detectar reduções relativas de 20%, 30%, 40% e 50% do volume de infarto, com poder de 80% e 90%, α bilateral de 0,05, teste t de duas amostras com variâncias iguais (cálculo exato pela t não central).

- **Tamanho de efeito:** d = r / CV, em que r é a redução relativa. Isso assume que o SD do grupo tratado é igual ao do controle. Uma análise complementar assume CV constante, ou seja, SD proporcional à média.
- **Três cenários de variabilidade:** (1) CV agrupado; (2) limite superior do intervalo de predição de 95% do CV; (3) percentil 75 dos CVs observados no estrato.
- **Ajuste para perdas:** n a alocar = ⌈n a analisar / (1 − p)⌉, em que p é a soma da mortalidade e da exclusão agrupadas do estrato. Quando o estrato não tiver dados de perdas, usa-se o valor global da espécie, sinalizado.

## 14. Confiança na evidência
Não se aplica GRADE (não há efeito de intervenção). A confiança é descrita por estrato com base em: número de grupos e estudos, largura do intervalo de predição, proporção de valores digitalizados ou convertidos e risco de viés.

## 15. Disponibilidade de dados e código
Todos os dados extraídos, o dicionário de dados, os scripts (R, renv.lock) e a calculadora serão depositados no GitHub e arquivados no Zenodo com DOI. PDFs não são redistribuídos.

## 16. Emendas
Qualquer desvio deste protocolo será datado, justificado e registrado no OSF e na seção de métodos do manuscrito.

**Emenda 2026-12-02 (decisão do PI): restrição de periódico na recuperação de textos completos.** Entre os registros que avançaram da triagem por título/resumo e cujo texto completo ainda não tinha sido obtido, não são buscados os artigos publicados em periódico com fator de impacto < 1,0 **e** não indexado em nenhuma das bases pesquisadas (PubMed/MEDLINE, Embase, Scopus, Web of Science). Operacionalização: "não indexado" = registro recuperado apenas via Europe PMC; fator de impacto = Journal Impact Factor quando disponível, ou, como proxy aberto, a citação média de 2 anos do OpenAlex (periódico sem métrica conta como < 1,0); teses contam como sem fator de impacto. Em 2026-12-02 a regra atingiu 12 registros (8 periódicos regionais chineses e 4 teses), listados em `data/processed/journal_filter_excluded.csv`. Esses registros entram no fluxograma PRISMA como "texto completo não buscado (restrição de periódico)". Limitação: a regra pode excluir estudos de periódicos regionais; será discutida, e a proporção excluída será reportada.

**Emenda 2026-12-02 (decisão do PI): ativação da amostragem em duas fases e regra de esforço razoável.**
1. *Amostragem em duas fases* (desenho aprovado em 2026-11-26): para os registros cujo texto completo dependia de busca pelo PI, o estrato A (resumo cita volume/tamanho de infarto, TTC) é buscado integralmente; do estrato B (686 registros) só se buscam os 150 sorteados (semente 20261126), com peso amostral 4,5733 na análise. Os 536 do estrato B fora do sorteio não são buscados e entram no PRISMA como "texto completo não buscado (subamostragem em duas fases)".
2. *Textos do estrato B obtidos fora do sorteio* (273 em 2026-12-02, obtidos antes da ativação): não entram na análise principal, porque não são amostra aleatória (são os mais fáceis de obter). Serão usados apenas em análise de sensibilidade, sem peso, para verificar se a estimativa muda.
3. *Regra de esforço razoável*: cada registro a buscar recebe as tentativas: (a) acesso pela editora/CAPES; (b) busca pelo título (Google Scholar, site da revista, Wanfang/CNKI/BVS); (c) comutação bibliográfica (COMUT), se disponível. Não haverá contato com os autores. O que não for obtido após essas tentativas é registrado como "texto completo não recuperado" (PRISMA 2020). A proporção não recuperada por estrato e por idioma será reportada como limitação.

**Emenda 2026-12-06 (decisão do PI): segunda extração em amostra aleatória de 30% (altera o item 10.4).** A extração E1 continua sendo feita em todos os artigos com texto completo. A segunda extração independente (E2) passa a ser feita em uma amostra aleatória de 30% dos artigos, sorteada separadamente no conjunto da análise principal e no da análise de sensibilidade (semente 20261206; artigos que entrarem depois do sorteio são sorteados um a um com probabilidade 0,30; script `analysis/31_e2_sample.py`, lista em `data/processed/extraction/e2_sample.csv`). Motivo: custo e tempo de processamento; no momento da decisão, 217 artigos com E1 e E2 mostravam concordância de 98% na decisão de elegibilidade e de 95% a 100% nos campos numéricos principais. As E2 já feitas fora da amostra (193 artigos) são mantidas e conciliadas, mas a concordância é reportada na amostra aleatória. Divergências entre E1 e E2 são conciliadas por um terceiro passo contra o texto. A conferência pelo PI de 20% dos grupos contra o PDF (item 10.4) é mantida. Se a concordância na amostra ficar abaixo de 0,80 em algum campo, esse campo é reextraído em todos os artigos.

**Emenda 2026-12-11 (decisão do PI): digitalização assistida das figuras (altera o item 10.3, regra 4).** Os valores do grupo controle que só aparecem em figura (1.104 grupos em 596 artigos da análise principal; 143 em 78 da de sensibilidade) são digitalizados por modelo de linguagem com visão, em vez de manualmente no WebPlotDigitizer. Procedimento: (1) a página é renderizada em alta resolução e a figura é recortada com uma grade de coordenadas em pixels sobreposta (`analysis/34_figure_tool.py`); (2) o digitalizador registra a calibração do eixo (dois rótulos de escala e a posição em pixels de cada um), a posição em pixels do topo da barra/ponto e do extremo da barra de erro, e o valor é calculado por interpolação linear pelo script, não estimado de cabeça; (3) duas digitalizações independentes (D1, D2); diferença relativa > 5% na média ou > 10% na dispersão vai para uma terceira passagem contra a imagem; (4) o PI confere uma amostra aleatória de 10% dos grupos digitalizados no WebPlotDigitizer, e o erro relativo absoluto mediano é reportado; se passar de 5%, a digitalização é refeita manualmente. Os valores digitalizados recebem `digitized_flag = 1`, ficam em colunas separadas e entram em análise de sensibilidade que os exclui. Gráficos de pontos individuais são digitalizados ponto a ponto quando os pontos são distinguíveis.


**Emenda 2026-12-16 (decisão do PI): validação da digitalização por gabarito publicado, em lugar da conferência manual do PI.** A conferência de 10% dos grupos pelo PI no WebPlotDigitizer (emenda de 2026-12-11, item 4) é substituída por validação cega contra gabarito: grupos controle cujo valor foi publicado em número no texto ou na tabela **e** também aparece em figura funcionam como padrão-ouro (391 grupos elegíveis). Uma amostra aleatória de 100 grupos (semente 20261216, `analysis/40_build_validation_set.py`) foi digitalizada por um leitor que não recebeu o valor publicado, e as leituras foram comparadas com ele (`analysis/41_validation_accuracy.py`). Justificativa: o gabarito é o número verdadeiro do artigo, e não uma segunda medição manual, que também carrega erro; e a amostra pode ser maior sem custo de tempo humano. Resultado: erro relativo absoluto mediano de **0,4%** (IC 95% 0,3–0,6; p90 3,1%; 89% dentro de 5%) para a **média** do infarto, com erro mediano com sinal de −0,0%, isto é, sem viés sistemático; e de **5,1%** (IC 95% 1,7–18,5; p90 69%) para a **dispersão**. Limitação registrada: em 41 dos 100 grupos o leitor viu o valor impresso ao localizar a figura; as estimativas com e sem esses grupos são praticamente idênticas (0,4% em ambas para a média), e a estimativa principal exclui os grupos com cegamento quebrado.

**Emenda 2026-12-17 (decisão do PI): correções decorrentes da validação.** A validação mostrou que o erro da dispersão digitalizada depende do comprimento da barra de erro: 10,7% quando a dispersão é menor que 8% da média, contra 2,7% (8–15%) e 1,4% (> 15%). O erro absoluto é pequeno (mediana de 0,27 unidades sobre dispersão mediana de 6,0); o que cresce é o erro **relativo**, porque uma barra curta ocupa poucos pixels. Como o desfecho primário é o CV (SD/média), erro aleatório na SD não desloca a estimativa central mas **infla a heterogeneidade** entre estudos, que é justamente o objeto do estudo, e atinge mais os grupos de CV baixo. Três correções:
1. *Releitura em alta resolução*: os 359 grupos com dispersão < 8% da média são relidos a 600 dpi, com recorte apertado em torno do painel, registrando o número de pixels em que a barra de erro se apoia (`analysis/43_build_hires_batches.py`, `protocol/extraction/hires_instructions.md`). O valor relido substitui o anterior. A validação por gabarito é repetida depois, restrita a grupos de barra curta, para documentar o ganho.
2. *Hierarquia da análise invertida*: a análise principal passa a usar apenas os grupos com média e dispersão publicadas em número (texto ou tabela); os grupos com valor obtido por digitalização entram como **análise de sensibilidade**, e não o contrário. Motivo: evitar que o erro de medida da digitalização contamine a estimativa primária de heterogeneidade. A comparação entre as duas análises é reportada, assim como a proporção de grupos digitalizados por estrato, já que excluí-los pode introduzir viés de seleção (estudos que só mostram figura podem diferir dos que publicam números).
3. *Correção na modelagem*: na análise de sensibilidade que inclui os grupos digitalizados, a variância do erro de digitalização, estimada na validação por faixa de comprimento de barra, é descontada da heterogeneidade observada (correção para erro de medida), e o resultado é reportado com e sem a correção.

**Emenda 2026-12-24 (decisão do PI): harmonização dos moderadores de texto livre e interpretação da regra de concordância de 0,80.**

*Motivo.* A concordância formal entre as duas extrações, calculada na amostra aleatória de 30% (`analysis/63_extraction_agreement.R`, resultados em `data/processed/analysis/extraction_agreement.csv`, relatório em `reports/05_extraction_agreement.md`), mostrou que os campos do desfecho primário são sólidos — média do infarto CCI 1,000, dispersão 0,990, n analisado 0,981, tipo de dispersão kappa 0,936, elegibilidade kappa 0,944 — mas que seis campos preenchidos como texto livre divergem de verdade. O controle de qualidade (`analysis/60_qc_phase5.R`, item 6b) mostrou a consequência: a meta-regressão ajustava 22 níveis de anestésico, 12 de linhagem e cinco de correção de edema, comparando grafias em vez de condições. "Isoflurano", "isoflurano 2%" e "isoflurano 5% indução, 1,5% manutenção" entravam como categorias distintas.

*Decisão 1 — harmonização, sem reextração.* Os valores de `anesthetic_agent`, `strain`, `edema_correction`, `filament_type_coating`, `neuro_score_scale` e `cbf_monitoring_laser_doppler` são mapeados para categorias fechadas por expressões regulares ordenadas (`analysis/64_harmonise_moderators.R`). Nenhum valor extraído é alterado: o original permanece na sua coluna, o valor harmonizado vai para uma coluna nova com sufixo `_h`, e **todo** valor original distinto é escrito em `data/processed/analysis/moderator_harmonisation_audit.csv` com a categoria que recebeu e o número de grupos que cobre, para conferência e rastreabilidade. Redução: anestésico de 448 para 16 categorias, filamento de 668 para 8, linhagem de 186 para 19, escala neurológica de 354 para 12, correção de edema de 37 para 3, doppler de 6 para 3. Restam 43 valores distintos (53 grupos, 2,8%) em "other", listados na auditoria. Criou-se também `anaesthetic_class` (volátil, injetável, outro, não reportado), porque o contraste mecanicamente relevante para a variabilidade do infarto é a classe, já que anestésicos voláteis são eles próprios neuroprotetores.

*Decisão 2 — `n_reported_how` não é harmonizado.* Seus cinco valores já são fechados; a concordância baixa (kappa 0,62, bruta 0,75) é divergência real de julgamento entre extratores e um dicionário não a corrige. Fica reportada como limitação.

*Decisão 3 — interpretação da regra de 0,80 (item 10.4).* A regra foi escrita sem prever o paradoxo do kappa: quando quase tudo cai numa categoria, o kappa desaba mesmo com concordância alta (`allocation_concealment` tem 88% de concordância e kappa 0,215, porque 99% dos estudos não descrevem o item, e reextrair não mudaria nada). A regra passa a ser aplicada como **concordância bruta abaixo de 0,80 em campo que entra em análise**, excluídos os campos de texto livre de procedência e anotação (`ambiguity_note`, `page_or_section`, `experiment_label`, `figure_id`, `table_or_figure_id`, `funding_source`, `exclusion_reasons`, `supplier`), que não são variáveis. Sob essa leitura, nenhum campo exige reextração integral.

*Decisão 4 — categoria de referência.* As referências dos moderadores categóricos passam a ser a categoria mais frequente de cada um (filamento, TTC, mm³, rato, isoflurano, com correção de edema), em vez da primeira em ordem alfabética, que havia deixado os contrastes de anestésico medidos contra alfa-cloralose (7 grupos). Isso não altera nenhum teste omnibus, apenas torna cada razão legível contra a prática corrente da área.

*Consequências.* A estimativa agrupada do CV não muda, porque a harmonização não toca em média, dispersão nem n. A meta-regressão muda: a classe do anestésico passa a ser o moderador categórico mais forte (QM p = 5,4 × 10⁻⁶; anestesia injetável com razão de CV 0,686, IC 95% 0,59–0,80, contra volátil), achado que estava invisível antes porque diluído em 22 níveis de grafia. Correção de edema (QM p = 0,58) e revestimento do filamento (QM p = 0,10) tornam-se nulos de forma interpretável. Corrigiu-se ainda a análise de sensibilidade S4: o filtro de monitoramento por Doppler usava `%in% c("yes","y","sim")` e perdia sete grupos registrados como "yes (preliminary/intermittent)" e "laser speckle contrast imaging"; agora usa a coluna harmonizada (250 grupos, 137 estudos).

*Erro registrado.* A primeira versão da verificação 6 de `60_qc_phase5.R` identificava a categoria de referência como a mais rara da variável bruta. Está errado: a referência de um fator em R é a primeira em ordem alfabética, e a meta-regressão ajusta variáveis já agrupadas, que fundem em "other" tudo abaixo de cinco grupos. Isso produziu dois alarmes falsos (referências supostamente de 1 e 3 grupos em método de oclusão e de infarto). A verificação passou a ler a referência de volta dos termos ajustados.

*Adendo 2026-12-24 (decisão do PI, após conferência da auditoria de mapeamento).* O PI conferiu `moderator_harmonisation_audit.csv` e decidiu que **o nome do fabricante Doccol é evidência do revestimento**, porque o filamento Doccol é revestido de silicone por construção. Os 66 grupos antes em "revestimento comercial não especificado" cujo texto cita Doccol passam para "silicone", que vai de 609 para 675 grupos. A regra é aplicada **depois** das regras de revestimento explícito, de modo que um artigo que nomeia outro revestimento mantém o que reporta: um registro diz "Teflon-coated 6-0 black monofilament (Doccol)" e permanece como teflon. Três registros que escrevem "silica gel" também passam a silicone, por ser a mesma substância sob outro nome. Os fornecedores chineses (Cinontech, Sunbio, Jialing, Xinong, Shadong, 66 grupos) **continuam** como não especificados: a decisão nomeou Doccol, e dois desses registros dizem explicitamente "coating not stated".

A mesma conferência corrigiu quatro erros de mapeamento, todos de um a três grupos: "propofol (10 mg/kg/h) after brief ethyl ether" estava como volátil e passa a propofol; "not reported (mice anesthetized)" estava em "other" e passa a não reportado; "pentobarbital then alpha-chloralose" estava como alfa-cloralose e passa a pentobarbital, que foi o agente de indução; e três registros de linhagem que nomeiam duas linhagens sem dizer qual experimento usou qual ("Sprague-Dawley ... or Fisher 344 ...; not specified per experiment", "C57BL/6 or BALB/c (not specified per experiment)", "Kunming or C57BL/6 (not assigned to experiment)", 8 grupos) saem das categorias de linhagem e passam para `ambiguous_two_strains`, porque um registro assim não é evidência para nenhuma das duas.

*Efeito da reclassificação.* O revestimento do filamento passa de QM p = 0,10 para QM p = 0,049. A leitura honesta é cautelosa: o único contraste significativo é o dos estudos que **não descrevem** o revestimento, com razão de CV 1,211 (IC 95% 1,01–1,44, p = 0,034) contra os de silicone, enquanto as comparações entre revestimentos de fato não mostram nada (poli-L-lisina 1,213, p = 0,23; cera 0,937, p = 0,83). Ou seja, o moderador cruza o limiar por causa da categoria "não descrito", que é um sinal de qualidade de relato, e não por um efeito do revestimento. Registre-se que o sentido aqui é oposto ao do viés de atrito: quem não descreve o revestimento aparece **mais** variável, enquanto quem não relata mortalidade e exclusões aparece **menos** variável. São mecanismos diferentes e ambos devem ser discutidos. A linhagem passa de QM p = 0,087 para 0,052.

*Escalas neurológicas sem nome.* Permanece a escolha conservadora: 355 grupos reportam apenas uma faixa ("0-4", "0-5") sem nomear a escala, e ficam separados dos 236 grupos de Longa, embora uma escala 0-4 em MCAO seja quase certamente a de Zea-Longa. A análise de escores da fase 6 será rodada com e sem a suposição de que "0-4" é Longa, e as duas versões reportadas.

**Emenda 2026-12-24 (decisão do PI): remoção de publicação duplicada.** O controle de qualidade sinalizou "45 chaves de autor-ano-grupos compartilhadas por mais de um estudo" e remetia a um arquivo que nunca era escrito. O arquivo foi gerado (`analysis/74_duplicate_review.py`, saída em `data/processed/analysis/possible_duplicates_for_review.csv`, versão legível em `reports/06_duplicates_for_review.md`), com evidência mais forte que a chave bibliográfica: dois registros que trazem grupos controle com a mesma média, a mesma dispersão e o mesmo n estão relatando os mesmos animais.

As 45 chaves expandem para 188 pares, dos quais 183 se apoiam apenas no sobrenome do primeiro autor e no ano — e 145 desses estão sob Li (49 pares), Zhang (41), Wang (29) e Liu (26). Sobrenome, ano e número de grupos não identificam um estudo nesta literatura. Outros quatro pares compartilham autor, ano e revista, mas com sobreposição de título entre 0,0 e 0,1.

**Um par foi julgado duplicado: R00106 e R00149** (Ding 2003, *Neurological Research*, e Ding 2004, *Neuroscience*). Compartilham um grupo controle de média 45, dispersão 3, n 6, ambos com MCAO transitória de 120 min medida por histologia de Nissl como percentual do hemisfério contralateral; sobreposição de título de 0,35 e a mesma pergunta de pesquisa (treino de habilidade motora e de equilíbrio após MCAO transitória). A interpretação é um coorte controle relatado em dois artigos do mesmo laboratório, prática comum que exige contar o grupo uma única vez.

**Mantido R00149**, por três razões: tem DOI (R00106 não tem), está mais completamente extraído (46 de 56 campos de grupo contra 41, e 19 de 26 campos de estudo contra 17) e **declara a dispersão como SEM onde R00106 a deixa como "unclear"**. Esta última razão é a que pesa: a rotulagem ambígua de SD e SEM é a maior fonte de incerteza desta revisão, e o par fornece de passagem uma evidência direta de que dispersões "unclear" são predominantemente SEM — os mesmos valores (45 ± 3, n = 6) aparecem classificados das duas formas nos dois artigos.

A decisão fica registrada em `data/processed/extraction/duplicate_decisions.csv`, com data, evidência e justificativa, e é lida por `analysis/50_build_analysis_dataset.R` em vez de aplicada à mão, para que a contagem chegue ao fluxograma PRISMA e o motivo viaje junto com o dado. Os 187 pares restantes ficam registrados como verificados e descartados, porque o fluxograma precisa declarar quantos duplicados foram removidos.

**Efeito nas estimativas: nenhum.** O grupo de R00106 tinha `dispersion_type = "unclear"` e, pela regra 1 do item 10.3, grupos ambíguos ficam fora da análise principal. A estimativa primária permanece em 611 grupos de 375 estudos, com CV de 0,2172 e intervalo de predição de 0,056 a 0,839, idêntica à anterior. O total de grupos cai de 1.895 para 1.894 e os estudos incluídos de 1.059 para 1.058. Registre-se que eu havia estimado ao PI que dois grupos da análise primária virariam um, o que estava errado: o grupo removido nunca esteve nela.

**Emenda 2026-12-24 (decisão do PI): destino dos 31 registros com elegibilidade "unclear", e correção do fluxograma PRISMA.** Ao montar a Figura 1 descobriu-se que o fluxograma não fechava: 1.482 avaliados em texto completo menos 392 excluídos dá 1.090, contra 1.058 incluídos. A diferença são 31 registros com `ft_decision = "unclear"`, cada um com motivo registrado. Eles foram repartidos (`analysis/75_unclear_disposition.py`, decisões em `data/processed/extraction/unclear_disposition.csv`, detalhamento em `reports/07_unclear_fulltext_disposition.md`):

1. **Cinco são texto completo não recuperado**, não questão de elegibilidade: o arquivo que temos é outro artigo ou parte dele (capa seguida de um trabalho de glioma sem relação, só o resumo, só as páginas 1 e 2, uma revisão em russo no lugar do estudo esperado). Nunca houve o que julgar.
2. **Vinte e seis são elegíveis com dado inutilizável**: estudos de MCAO em roedor com grupo controle dentro dos critérios, sendo 14 cujo valor só existe em figura ou suplemento nunca fornecido, 8 em que o n do grupo controle nunca é declarado e 4 cuja única medida não é volume de infarto comparável. Pelo PRISMA 2020 entram como **incluídos na revisão e fora da síntese**, e não como exclusões: chamá-los de excluídos subestimaria quanto da literatura é elegível e inaproveitável, proporção que é por si um resultado a reportar.

O fluxograma passa a ter: 90.420 identificados, 65.380 duplicados removidos, 25.040 únicos, 5.857 fora do universo de amostragem, 2.000 triados por título e resumo, 131 excluídos, 1.869 avançando, 536 não sorteados pela subamostragem em duas fases, 6 por restrição de periódico, 1.327 buscados, 116 não recuperados, 2 sem desfecho registrado, 273 textos do estrato B obtidos fora do sorteio, 1.477 avaliados, 392 excluídos, 1 duplicado, **1.084 incluídos na revisão**, 26 sem dado utilizável, **1.058 incluídos na síntese**, 2.038 grupos controle e 611 na análise primária. Nenhuma estimativa muda.

*Erros corrigidos no caminho.* A versão anterior do fluxograma tinha três defeitos: a contagem de não recuperados lia um caminho inexistente e gravava `NA`; a caixa "textos completos buscados" contava apenas uma das quatro rotas de obtenção (680) e ficava menor que a caixa abaixo dela; e os 1.869 registros que **passaram** na triagem estavam rotulados como os registros triados. O script agora deriva cada caixa das tabelas de origem e **recusa-se a gravar** se alguma junção não fechar. Dois registros buscados não têm desfecho de recuperação registrado e aparecem como tal, em vez de serem absorvidos em outra caixa.

**Emenda 2026-12-24 (decisão do PI): peso amostral do estrato B.** Ao preparar o manuscrito verificou-se que os pesos da amostragem em duas fases estavam gravados no conjunto de análise (coluna `weight`) e **nunca eram usados**: todos os modelos eram ajustados sem ponderação, de modo que o desenho descrito nos métodos não participava de nenhuma estimativa.

*Composição real dos pesos.* Dos 1.869 registros que avançaram para recuperação de texto completo, 951 são do estrato A (peso 1). O estrato B tem 918: 232 cujo texto já estava em mãos por rota automática e que portanto não foram subamostrados (peso 1); 150 sorteados entre os 686 que dependiam de busca manual (peso 4,5733, dos quais 110 obtidos); e 536 não sorteados (peso 0), dos quais 273 foram obtidos antes da ativação do desenho e entram apenas em sensibilidade, conforme a emenda de 2026-12-02.

*Tentativa descartada, e o diagnóstico que a descartou.* A implementação natural seria passar `W = peso / vi` ao `rma.mv`. Ela está errada neste modelo, e a verificação que mostra isso merece registro: `W = 1/(vi + tau²)` deveria reproduzir exatamente o ajuste não ponderado, e em vez disso move o CV agrupado de 0,2172 para 0,2240. A razão é que o metafor pondera pela inversa da matriz de variância-covariância marginal **completa**, que carrega a correlação entre grupos do mesmo estudo; qualquer `W` diagonal substitui isso por uma aproximação de erros independentes. Esse artefato (+0,0068) é **maior que o efeito do próprio peso amostral** (+0,0050), de modo que os dois não podem ser separados e o resultado seria ininterpretável. Registra-se que a primeira versão desta análise usou `W = peso / vi` e produziu um CV de 0,2252, número que **não deve ser citado**: ele mistura o peso amostral com a troca do esquema de ponderação.

*Decisão.* A análise principal permanece **não ponderada**, com a ponderação correta do metafor intacta. O peso amostral é reportado como **análise de sensibilidade S9**, implementado por escalonamento da variância de amostragem (`vi / peso`), que preserva a estrutura multinível de erros: um grupo sorteado com probabilidade 1/4,5733 contribui como se trouxesse essa informação a mais. É uma aproximação, e por isso é sensibilidade e não resultado primário.

*Efeito medido.* O CV agrupado vai de **0,2172 (IC 0,202–0,234) para 0,2175 (IC 0,202–0,234)**. O peso amostral do estrato B não move a estimativa, e esse é o achado a reportar: apenas 15 dos 611 grupos da análise primária carregam o peso da subamostra, e a conclusão não depende de como o estrato B é tratado.

*Alternativa também rejeitada.* Inflar o peso para 686/110 = 6,24, já que só 110 dos 150 sorteados foram obtidos, supõe que a não recuperação dentro do estrato B é aleatória — duvidoso quando os registros que resistem à recuperação pendem para periódicos regionais e não anglófonos. Acrescenta suposição não testável sem ganho mensurável.

**Emenda 2026-12-25: execução da análise de sensibilidade 8 (preprints), com dois desvios declarados.** A auditoria pré-manuscrito encontrou que a oitava análise de sensibilidade pré-especificada, "incluindo preprints", nunca tinha sido executada: o número S8 no código estava ocupado por outra análise. Os 251 preprints separados na triagem não tinham sequer a lista preservada; ela foi reconstruída a partir de `is_preprint == TRUE` em `records_deduplicated.csv` e fixada em `data/processed/preprints_set_aside.csv` (P00001-P00251). A análise passa a ser executada como pré-especificada, pelos motivos seguintes.

*Por que estes registros podem ser buscados integralmente.* A amostragem em duas fases existe porque a recuperação de texto completo era cara. Preprints são abertos por definição, de modo que a justificativa de custo do desenho em duas fases não se aplica a este estrato. Ele é buscado integralmente, sem sorteio e sem peso.

*Desvio 1 - revisor único na triagem.* Os 251 registros foram triados por um único revisor, contra o mesmo protocolo e os mesmos códigos de exclusão da amostra principal, em seis lotes (decisões em `data/processed/sr_preprints/decisions/`, consolidado em `screening_decisions.csv`). A amostra principal usou dois revisores independentes, com concordância de 99,2%, kappa de 0,935 e 16 conflitos em 2.000 registros, o que prevê cerca de 2 conflitos em 251. Essa concordância medida e a natureza auxiliar da análise de sensibilidade são a justificativa; não se alega equivalência entre um e dois revisores. Resultado: 226 incluídos, 16 incertos, 9 excluídos; 242 avançam.

*Desvio 2 - recuperação incompleta por recusa dos servidores.* O Europe PMC indexa estes preprints mas não hospeda o texto completo de 240 dos 242. A recuperação foi feita nos próprios servidores, com a rota resolvida por API aberta (Crossref, `api.biorxiv.org`, Europe PMC): Research Square (186) e bioRxiv (27) respondem; Authorea (19), Preprints.org (7) e PeerJ Preprints (1) devolvem 403 ou página intermediária a um cliente honesto, e não foram contornados. Esses 27 entram no fluxograma deste estrato como "texto completo não recuperado". Cada arquivo obtido é registrado em `fulltext_manifest.csv` com URL, status HTTP, tamanho e sha256.

*Análise.* S8 é a síntese principal acrescida dos grupos controle extraídos deste estrato, sem peso amostral, com o mesmo modelo (`rma.mv`, REML, `~1 | study_id/group_id`, Knapp-Hartung) e os mesmos dois cenários DP/EPM. A predição a testar é direcional: se a seletividade editorial explica os cinco sinais de que estudos mais rigorosos relatam mais variabilidade, os preprints devem mostrar CV maior, nao menor.

**Emenda 2026-12-25 (decisão do PI): segunda digitização em amostra aleatória de 30% no estrato dos preprints.** A emenda de 2026-12-11 pede duas passagens independentes de digitização assistida (D1 e D2) mais adjudicação (D3) em toda figura. Neste estrato a segunda passagem passa a ser feita em uma amostra aleatória de 30% dos grupos com valor somente em figura. O motivo é o custo: 148 grupos exigiriam cerca de 300 leituras de imagem. O precedente é a emenda de 2026-12-06, que reduziu a segunda extração (E2) a 30% pelo mesmo tipo de razão.

*A justificativa precisa ser conquistada, não presumida.* Na E2 a redução foi justificada por concordância já medida. Aqui ela ainda não existe, então a regra é a mesma que o protocolo aplicou à E2: a concordância D1/D2 é reportada na amostra sorteada e, se qualquer campo ficar abaixo de 0,80, todo o estrato é redigitizado em duas passagens. Enquanto a concordância não estiver medida, nenhuma afirmação sobre a qualidade da digitização deste estrato é feita.

*Sorteio.* Semente 20261225, taxa 0,30, por grupo e não por estudo (`analysis/86_d2_sample.py`, lista em `data/processed/sr_preprints/d2_sample.csv`). O sorteio é feito por hash do par semente-grupo, de modo que grupos acrescentados depois recebem a sua decisão sem alterar as já tomadas. Em 2026-12-25 a fila tinha 148 grupos e 50 foram sorteados (33,8%, variação aleatória em torno de 0,30), cobrindo 48 estudos.

*Leitura.* Como na amostra principal, a leitura registra apenas pixels — dois pontos de calibração do eixo, o pixel da média e o comprimento da barra de erro, ou, quando os animais estão plotados individualmente e a barra de erro está encoberta, os pixels dos pontos. A conversão para unidades é aritmética e feita por script (`analysis/85_convert_preprint_digitizations.py`), nunca a olho.

**Emenda 2026-12-29: correções encontradas na auditoria pré-manuscrito do pipeline.** A auditoria achou dois problemas e ambos foram corrigidos com decisão do PI (`reports/12_auditoria_pipeline.md`, medição em `analysis/99_pipeline_audit.R`).

*Primeiro, a conversão de dispersão em SD exigia igualdade exata do rótulo.* A função `to_sd` comparava `disp_type` com as palavras "sd", "sem" e "ci", de modo que um grupo rotulado "sd (calculated)" ou "SEM, n=6" não recebia SD nenhum. Eram 263 linhas com média, dispersão e n mas sem SD, 227 delas na metade digitalizada. `50_build_analysis_dataset.R` passa a ter uma coluna `disp_type_std`, que lê o prefixo do rótulo; `disp_type` continua guardando a redação original do extrator ou do digitalizador. Um rótulo que não comece por sd, sem, se, ci, iqr ou range continua sem SD, de propósito. A correção recuperou 103 linhas, nenhuma delas com SD alterado: todas passaram de vazio para um número. A metade digitalizada vai de 760 para 859 grupos e o CV agrupado dela de 0,1953 para 0,1831. Os 611 grupos do conjunto principal são exatamente os mesmos antes e depois, por `group_id`, e as 40 linhas do conjunto principal em `meta_cv_results.csv` saíram idênticas em todas as colunas.

*Segundo, a terceira análise de sensibilidade nunca tinha sido executada.* O protocolo pede, na S3, tratar como SEM as dispersões de rótulo ambíguo; o código reajustava o conjunto principal sem acrescentar grupo nenhum. São 145 linhas rotuladas `unclear`, nenhuma com SD, das quais 36 estão no conjunto principal com média, dispersão e n. A S3 passa a ser executada como descrita: 0,2144 (0,1995–0,2304) lendo-as como SD e 0,2557 (0,2412–0,2710) lendo-as como SEM, cada uma dentro de 0,01 da referência do seu cenário.

*Renumeração.* A linha rotulada "S8" em `59_sensitivity.R` nunca foi a S8 do protocolo, que é a dos preprints (emenda de 2026-12-25). Ela testava a inclusão conjunta dos grupos digitalizados e do conjunto de sensibilidade, e passa a chamar-se **S10**. A S9 e a S10 são post hoc e o protocolo as registra como tal.

*Verificado em 2026-12-29:* o interruptor de cenário `sem_assumed` seleciona os mesmos 74 grupos do conjunto principal lendo `disp_type` ou `disp_type_std`, de modo que os scripts que ainda fazem a comparação exata (`51`, `52`, `53`, `65`, `68`, `69`) não são afetados pela correção.

**Emenda 2026-12-29 (decisão do PI): ajuste pelo ano de publicação nos sinais de risco de viés, análise post hoc.** Cinco análises mostram que estudos mais bem conduzidos relatam mais variabilidade (item 12.5 e `reports/08_achados_para_o_manuscrito.md`). A objeção imediata é confundimento por época, já que a qualidade do relato melhora ao longo do período e o CV relatado cai. Os três sinais baseados em risco de viés passam a ser reajustados com o ano centrado como covariável (`analysis/100_rob_year_adjusted.R`, saída em `data/processed/analysis/metareg_rob_year.csv`).

*Esta análise é post hoc e foi decidida depois de ver os dados.* Ela não estava pré-especificada. Entra no manuscrito porque responde à primeira objeção previsível de um revisor, e o fato de sustentar os sinais em vez de derrubá-los não altera o seu estatuto. Os modelos sem ajuste são reajustados no mesmo subconjunto dos ajustados, os 523 grupos cujo estudo tem ano registrado, para que as duas linhas difiram pela covariável e por nada mais; a categoria de referência continua sendo "unclear", como em `65_metareg_rob.R`.

*Resultado.* No cenário `as_reported`, por domínio em baixo risco 1,103 (1,032–1,178) sem ajuste e 1,084 (1,015–1,157) com o ano; dados de desfecho completos 1,397 (1,103–1,769) e 1,374 (1,090–1,734); avaliação cega do desfecho 1,341 (1,117–1,611) e 1,304 (1,088–1,562). O ano sozinho dá 0,979 por ano. No cenário `sem_assumed` os três sinais também se mantêm, com atenuação menor. Nenhum perde significância. As duas tendências correm em sentidos opostos, porque estudos mais recentes relatam melhor e relatam menos variabilidade, de modo que a época trabalha contra os sinais em vez de produzi-los.

*Limitação registrada.* Os três sinais continuam univariados, cada um ajustado apenas pelos efeitos aleatórios e agora pelo ano. O modelo multivariável do item 12.4 não inclui termos de risco de viés, e ajustar um sinal pelos outros não foi tentado: eles se correlacionam e 375 estudos provavelmente não separam os seus efeitos.

**Emenda 2026-12-29 (decisão do PI): a classe de anestésico entra no modelo multivariável.** O item 12.4 pré-especifica um modelo com espécie, tipo de oclusão, faixa de duração, Doppler, método de medida, unidade e ano centrado. A classe de anestésico ficou de fora e `53_metaregression.R` registrava na linha 94 que acrescentá-la seria desvio de protocolo e dependia de decisão. Ela passa a integrar o modelo.

*Testado antes de decidir.* O injetável contra o volátil fica em 0,748 (0,631–0,888; p = 0,00094) com todos os moderadores pré-especificados dentro, atenuado dos 0,676 (0,582–0,785) univariados, de modo que cerca de um terço do efeito univariado era partilhado com os outros moderadores e dois terços não. O teste de Wald sobre os três termos do anestésico dá QM = 5,483 e p = 0,0010. O omnibus do modelo vai de 1,5 × 10⁻⁵ para 2,1 × 10⁻⁷ e o tau² total cai 4,4%, de 0,4288 para 0,4100. No cenário `sem_assumed` o injetável fica em 0,842 (0,735–0,964; p = 0,013).

*Colinearidade.* O GVIF mais alto continua sendo 2,54, da duração não relatada, contra 2,55 antes do acréscimo. Os três termos do anestésico entram com GVIF de 1,31, 1,22 e 1,11. O acréscimo não cria colinearidade.

*Razão da decisão.* Deixar de fora o moderador mais forte do conjunto, no único modelo multivariável do artigo, é mais difícil de defender perante um revisor do que um desvio declarado. Os modelos univariados não foram tocados: `metareg_univariate.csv` saiu idêntico byte a byte depois da mudança.

*Consequências registradas.* A ressonância perde significância no modelo, de 1,437 (p = 0,020) para 1,342 (p = 0,059), porque parte do efeito dela é partilhada com o anestésico. O ano passa de 0,979 (p = 0,00098) para 0,981 (p = 0,0033). A eletrocoagulação distal e a duração de até 45 minutos se mantêm. E a categoria "não relatado" do anestésico continua em 0,680, indistinguível do injetável mesmo no modelo completo, o que o manuscrito registra como não explicado.

**Correção 2026-12-29: o rótulo da faixa superior de duração.** A faixa que reúne as oclusões mais longas se chamava ">=120" no código e recebe, pela construção, tudo acima de 90 minutos. Dois grupos de 100 minutos caíam nela (R01157_g01 e R01596_g01), de modo que o nome descrevia mal o conteúdo. O rótulo passa a ser ">90" em `53_metaregression.R`, `61_figure_data.R`, `62_figures.R`, `67_secondary_by_stratum.R`, `69_moderators_adjusted.R` e `70_imputation.R`, que o usavam todos, incluindo como rótulo de eixo em figura. A pertinência à faixa não muda em nenhum dos seis, então nenhum resultado se altera; apenas o nome. Registrado também que essa faixa de referência reúne oclusões de 120 minutos com as de 720 e 1.440 minutos, que na prática são permanentes, o que é desenho pré-especificado e não erro.

**Correção 2026-12-29: dois números da emenda de validação não reproduzem.** Ao conferir as figuras antes da submissão, dois valores da emenda de 2026-12-16 foram recalculados a partir de `data/processed/extraction/validation_accuracy.csv` e não batem.

*O p90 da média.* A emenda diz "p90 3,1%". O p90 do erro relativo absoluto da média é de **7,3%** no subconjunto de cegamento intacto, que é a estimativa principal da própria emenda, e de **49,8%** em todos os 96 pares. O número 3,1% não reproduz em nenhum subconjunto e a sua origem não foi localizada. O manuscrito não o usa.

*A forma da distribuição.* A emenda reporta mediana e p90 como se o erro fosse unimodal. Ele é quase bimodal: 89% dos pares de cegamento intacto ficam dentro de 5% e 9% erram por mais de 20%, com pouca coisa entre os dois. Dizer só a mediana de 0,4% descreve mal o procedimento, e o manuscrito passa a relatar as duas pontas.

*Origem do "0,43%".* O valor aparecia escrito à mão no subtítulo da figura S01, em `62_figures.R`, e de lá foi copiado para o relatório 08. O arquivo que a figura lê, `pipeline_validation.csv`, dá **0,42%**. O subtítulo passa a ser calculado a partir dos dados, de modo que figura e arquivo não possam divergir de novo.

## 17. Cronograma (estimativa)
| Fase | Atividade |
|---|---|
| 1 | Protocolo, piloto, registro |
| 2 | Busca e deduplicação |
| 3 | Triagem |
| 4 | Extração |
| 5 | Padronização, controle de qualidade, risco de viés |
| 6 | Análise |
| 7 | Calculadora |
| 8 | Manuscrito |

**[DECISÃO]** datas.

## Referências do protocolo
(Conferidas no PubMed na Fase 0, exceto as marcadas com *, a conferir antes do registro.)
- Ström JO et al. BMC Neurosci 2013;14:41. doi:10.1186/1471-2202-14-41
- Ingberg E et al. Sci Rep 2016;6:21086. doi:10.1038/srep21086
- Usui T et al. PLoS Biol 2021;19:e3001009. doi:10.1371/journal.pbio.3001009
- Holman C et al. PLoS Biol 2016;14:e1002331. doi:10.1371/journal.pbio.1002331
- Hooijmans CR et al. SYRCLE's risk of bias tool for animal studies. BMC Med Res Methodol 2014;14:43 *
- Macleod MR et al. Pooling of animal experimental data reveals influence of study design and publication bias. Stroke 2004;35:1203–8 *
- Nakagawa S et al. Meta-analysis of variation: ecological and evolutionary applications and beyond. Methods Ecol Evol 2015;6:143–52 *
- Wan X et al. BMC Med Res Methodol 2014;14:135 *
- Luo D et al. Stat Methods Med Res 2018;27:1785–805 *
- Page MJ et al. PRISMA 2020. BMJ 2021;372:n71 *
- Shamseer L et al. PRISMA-P 2015. BMJ 2015;349:g7647 *
- Percie du Sert N et al. ARRIVE 2.0. PLoS Biol 2020;18:e3000410 *
