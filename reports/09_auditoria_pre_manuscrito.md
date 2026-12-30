# Auditoria dos resultados, figuras e tabelas antes de redigir

2026-12-25. Cinco frentes: reprodutibilidade, consistência entre arquivos, recálculo independente das
estatísticas, figuras contra os dados, e conformidade com o protocolo.

---

## O que passou

**Fórmulas de efeito.** `escalc(measure="CVLN")` e `escalc("SDLN")` reproduzem exatamente as fórmulas
publicadas de Nakagawa et al. 2015 que o protocolo cita, incluindo a correção de viés — diferença máxima
0,00e+00 em quatro casos de teste. Tudo no trabalho se apoia nisso.

**Tamanho amostral.** As 29 células de `sample_size_tables.csv` foram reconferidas por **simulação de Monte
Carlo** com 120 mil réplicas cada, implementada em Python sem compartilhar nada com o R além da definição de
poder. Em todas, o poder em n atinge o alvo e em n−1 não. Zero divergências.

**Intervalo de predição.** Usar o `ddf` do modelo (610) ou o k−2 de Higgins (609) dá resultados idênticos até
a quarta casa: 0,0562 a 0,8389.

**I².** A fórmula usada (aproximação por (k−p)/Σ(1/vi)) e a fórmula correta da variância típica de Higgins e
Thompson dão ambas **85,6%**.

**Consistência entre arquivos.** Contagens de grupos e estudos batem entre `meta_cv_results`,
`sensitivity_results`, `metareg_univariate` e `metareg_rob` (611/375). Os estratos de unidade somam o total.
O PRISMA fecha em todas as junções e bate com o conjunto de análise. Toda estimativa está dentro do próprio
IC, e todo IC dentro do IP.

---

## O que estava errado, e foi corrigido

### 1. A tabela de confiança cobria 8 dos 20 estratos

`71_confidence.R` reconhecia os estratos nomeados `unit=<x>` e pulava em silêncio os doze nomeados
`<espécie> | <unidade> | <permanência> | <oclusão>` — justamente os que o pesquisador consulta na
calculadora. O item 14 do protocolo pede confiança **por estrato**. Corrigido, e o script agora **falha** se
algum estrato ficar de fora, em vez de gravar a tabela incompleta.

### 2. O documento de achados citava números de uma rodada anterior

`reports/08` dizia razão de CV **0,686 (0,59–0,80)** para anestésico injetável. O valor atual é **0,676
(0,58–0,78)**. Os números vinham de antes das correções de ontem (reclassificação Doccol e harmonização dos
itens de rigor). Corrigido.

A verificação foi feita por script, comparando cada número afirmado no texto contra o CSV de origem: 15
afirmações conferidas, uma divergente.

---

## O que falta, e é desvio do protocolo

### 3. GVIF nunca foi calculado — corrigido

O item 12.5 pré-especifica "colinearidade avaliada pelo GVIF". O cabeçalho de `53_metaregression.R` dizia
"Collinearity by GVIF", **nenhum código o calculava e não existia arquivo de saída** — afirmação de método
sem a análise por trás.

Implementado. **VIF máximo 2,55** (`duration_band = não reportado`), seguido de 2,20 para oclusão por
eletrocoagulação distal. Tudo bem abaixo do limiar convencional de 5, nos dois cenários. Saída em
`metareg_collinearity.csv`, 40 termos. Não há problema de colinearidade no modelo multivariado, e agora isso
pode ser afirmado no manuscrito com a análise atrás.

### 4. A análise de sensibilidade 8 não é a que o protocolo pede

O item 12.6 lista como sensibilidade 8 "**incluindo preprints**". O código tem como S8 "incluindo
digitalizados e o conjunto de sensibilidade", que é outra coisa — útil, mas não a pré-especificada. Os 251
preprints foram postos de lado na definição do universo de amostragem e **nunca foram triados**, de modo que
incluí-los agora exigiria triagem nova.

Isto é um desvio e precisa ser declarado como tal no manuscrito, não substituído em silêncio. Duas saídas
possíveis, e a escolha é do PI: declarar a sensibilidade 8 como não realizada e justificar, ou triar os 251
preprints. A primeira é honesta e barata; a segunda é cara e provavelmente mudaria pouco, já que preprints
são minoria e o desenho já mostra robustez a tudo o mais.

---

## Figuras contra os dados

Treze verificações automáticas, espelhando exatamente os filtros de `62_figures.R`: contagem de grupos e
estudos que cada figura usa contra o `meta_cv_results`; número de barras da F02 e se todo IP contém o seu IC;
se cada linha do risco de viés soma 100%; se o denominador da F08 é 1.058; se a F09 cobre os mesmos grupos da
análise primária e o poder cai em [0,1]; se os componentes de variância da F11 somam 100%; se a F10 usa todos
os pontos; se nenhuma célula da F13 tem menos de 5 grupos; e se a S01 e a S02 lêem o número certo de linhas.

**Zero problemas.**

## Reprodutibilidade

A cadeia inteira foi rerodada do zero na ordem de dependência (50 → 64 → 73 → 57 → análises → 61 → 62 →
76 → 77), 22 scripts, todos sem falha.

**Todas as saídas reproduzem byte a byte**, com duas exceções esperadas: `confidence_by_stratum.csv`, que
mudou por causa da correção do item 1 acima, e `calculator/estimates.js`, cuja única diferença é o carimbo de
data de geração (2026-12-24 → 2026-12-25). Nenhum número mudou em nenhum arquivo de resultado.

Este é o teste mais forte da auditoria: não há estado escondido, ordem acidental nem resultado que dependa de
ter sido produzido numa sessão específica.
