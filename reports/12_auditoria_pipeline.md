# Dois problemas no pipeline principal — encontrados, medidos e corrigidos

Apareceram ao montar a S8 dos preprints. Foram medidos primeiro, com o
pipeline intacto (`analysis/99_pipeline_audit.R`, saída em
`data/processed/analysis/pipeline_audit.csv`), e corrigidos depois, com
aprovação do PI em 2026-12-29.

**A estimativa principal não mudou**: 0,2172 (IC 0,2018–0,2338) no cenário
`as_reported` e 0,2467 no `sem_assumed`, os mesmos de antes, sobre os mesmos
611 grupos — conferido grupo a grupo, não só na contagem.

---

## Problema 1 — rótulos de dispersão em texto livre

### O que era

`to_sd`, em `analysis/50_build_analysis_dataset.R`, casava `disp_type`
exatamente com `"sd"`, `"sem"` ou `"ci"`. A digitização escreveu o tipo
qualificado:

> `sem (assumed from legend)` · `sd (per caption)` · `sem (not stated)` ·
> `sem (cap centre minus bar top)` · `sd (per legend, mean +/- s)`

Nada disso casava, então a linha ficava sem DP e saía da análise mesmo tendo
média, dispersão e n. Eram 263 linhas nessa situação; 227 na metade
digitalizada e 36 no conjunto primário — e essas 36 eram literalmente
`unclear`, ou seja, o problema 2.

### A correção

O dataset passa a ter duas colunas em vez de uma. `disp_type` continua
guardando o que o extrator ou o digitizador escreveu, que é a procedência;
`disp_type_std` guarda a palavra sobre a qual a conversão pode agir, lida do
prefixo do rótulo. São coisas diferentes e agora estão separadas.

Um rótulo que não abre com `sd`, `sem`, `se` ou `ci` **continua ficando NA de
propósito**. *error bar (upper cap)* e *not stated (sd/sem unknown)* não dizem
qual é dos dois, e chutar seria exatamente a inferência silenciosa que o item
10.3.1 do protocolo proíbe. Esses grupos pertencem ao conjunto ambíguo, não a
uma conversão.

### O que mudou

| | antes | depois |
|---|---|---|
| linhas que resolvem para sd, sem ou ci | 1522 | **1635** |
| linhas usáveis (média, DP, n) | 1371 | **1470** |
| conjunto primário | 611 | **611**, os mesmos grupos |
| metade digitalizada | 760 | **859** |

**103 linhas ganharam DP e nenhuma teve o DP alterado** — conferi uma a uma:
todas passaram de vazio para um número, nenhuma de um número para outro. As
outras 160 continuam sem DP e devem continuar: 47 são `unclear`, 39 são IIQ ou
amplitude (que precisam das colunas de quartis, não do rótulo), 11 são pontos
individuais e o resto é texto que de fato não diz o tipo.

Na tabela de sensibilidade, a única linha que se move é a do dataset inteiro:

| | grupos antes | depois | CV antes | CV depois |
|---|---|---|---|---|
| S8 incluindo digitalizados (as_reported) | 1371 | 1470 | 0,2042 | **0,1963** |
| S8 incluindo digitalizados (sem_assumed) | 1371 | 1470 | 0,2324 | **0,2260** |

---

## Problema 2 — a S3 não era a S3

### O que era

O protocolo diz duas coisas sobre grupos de dispersão ambígua.

Item **10.3.1**: se a barra de erro não for identificada como SD ou SEM,
`dispersion_type = "unclear"`, `ambiguity_flag = 1`, e *"grupos ambíguos ficam
de fora da análise principal e entram na de sensibilidade (item 12.6),
assumindo SEM"*.

Item **12.6.3**: a sensibilidade 3 é *"incluindo os grupos com ambiguidade
SD/SEM, nos dois cenários (todos SD; todos SEM)"*.

A primeira metade estava implementada. A segunda não: a S3 em
`59_sensitivity.R` era

```r
fit(p, "S3 SD/SEM scenario", scen)
```

o conjunto primário refeito sob o interruptor de cenário — e esse interruptor
só toca grupos **já rotulados DP** com CV abaixo de 0,10. Um grupo `unclear`
não tem DP, logo não está em `p`. **Os 36 grupos ambíguos do conjunto primário
não entravam em análise nenhuma**: nem na principal, o que é correto, nem na
S3, que existe para eles. Nenhum dos dois scripts mencionava `unclear` em
comentário, e o git não registrava a escolha.

### A correção

A S3 passa a somar os 36 grupos ao conjunto primário, lidos como DP no cenário
`as_reported` e como EPM no `sem_assumed`. As duas leituras do protocolo
encaixam nos dois cenários que o script já roda, e o EPM é o que o item 10.3.1
chama de conservador.

Conferi os 36 um a um antes: todos têm `ambiguity_flag = 1` e notas que
descrevem exatamente a situação do item 10.3.1 (*"Dispersion type not stated
anywhere (no statistics section)"*, *"Mean +/- value printed without label"*).

### O que a S3 dá

| cenário | grupos | estudos | CV | IC95% |
|---|---|---|---|---|
| principal, as_reported (referência) | 611 | 375 | 0,2172 | 0,2018–0,2338 |
| **S3 + ambíguos como DP** | 647 | 395 | **0,2144** | 0,1995–0,2304 |
| principal, sem_assumed (referência) | 611 | 375 | 0,2467 | 0,2329–0,2613 |
| **S3 + ambíguos como EPM** | 647 | 395 | **0,2557** | 0,2412–0,2710 |

**A S3 confirma a estimativa principal.** Em cada cenário ela fica a menos de
0,01 da referência: −0,003 lendo os ambíguos como DP, +0,009 lendo como EPM.

Uma nota sobre o número do `sem_assumed`. A auditoria pré-correção previa
0,2268, não 0,2557, porque somava os ambíguos ao conjunto primário **não
relido**. O script aplica o cenário por inteiro: no `sem_assumed` o próprio
conjunto primário já é relido (grupos rotulados DP com CV abaixo de 0,10
viram EPM), e aí a referência é 0,2467. As duas leituras são defensáveis; a do
script é a consistente, porque um cenário que vale para metade dos grupos não
é um cenário.

Para referência, os 36 grupos sozinhos: 0,1675 (IC 0,1260–0,2225) lidos como
DP e 0,4875 (IC 0,3656–0,6502) como EPM. A distância entre as duas leituras é
o que torna o grupo ambíguo, e é por isso que o item 10.3.1 chama o EPM de
conservador. São poucos demais para mover o agregado mais que ±0,01.

---

## O que não se moveu

| análise | as_reported | sem_assumed |
|---|---|---|
| principal (conjunto primário) | 0,2172 = 0,2172 | 0,2467 = 0,2467 |
| S1 excluindo digitalizados | 0,2172 = 0,2172 | 0,2467 = 0,2467 |
| S2 excluindo dispersões convertidas | 0,1793 = 0,1793 | 0,2331 = 0,2331 |
| S4 laser Doppler | 0,2394 = 0,2394 | 0,2583 = 0,2583 |
| S5 excluindo sinais de plausibilidade | 0,2750 = 0,2750 | 0,2750 = 0,2750 |
| S6 baixo risco de viés | 0,2854 = 0,2854 | 0,2854 = 0,2854 |
| S7 um grupo por estudo | 0,2172 = 0,2172 | 0,2468 = 0,2468 |
| S9 com peso amostral | 0,2175 = 0,2175 | 0,2470 = 0,2470 |

Toda a análise a jusante — meta-regressão, desfechos secundários, figuras,
calculadora — filtra pelo conjunto primário, que é idêntico grupo a grupo, de
modo que nenhuma delas muda.


---

## Verificação

Depois das duas correções, `50_build_analysis_dataset.R`,
`64_harmonise_moderators.R`, `52_meta_cv.R`, `59_sensitivity.R` e
`98_s8_preprints.R` foram rodados de novo e conferidos contra uma cópia dos
resultados anteriores.

- **Dataset.** 1894 linhas antes e depois. 103 linhas ganharam DP; **nenhuma
  teve o DP alterado** de um número para outro. Os 611 grupos do conjunto
  primário usável são exatamente os mesmos, comparados por `group_id`.
- **Tabelas de estrato (`meta_cv_results.csv`).** As 40 linhas do conjunto
  primário saíram **idênticas em todas as colunas**. As do conjunto de
  sensibilidade mudaram, que é o esperado: a de todas as unidades vai de
  0,2042 sobre 1371 grupos para 0,1963 sobre 1470.
- **Tabela de sensibilidade.** Só a S3, que é nova, e a linha do dataset
  inteiro se movem. As outras oito estão na tabela acima.
- **O guarda da S8 disparou**, que é para o que ele existe. O script
  `98_s8_preprints.R` carrega uma cópia de `to_sd` e para se ela deixar de
  reproduzir o dataset principal; na primeira rodada depois da mudança ele
  parou com *"the copy has drifted"*, porque estava alimentando a função com
  `disp_type` em vez de `disp_type_std`. Corrigido e rodado de novo.

A S8 dos preprints foi refeita com a referência digitalizada corrigida. A
conclusão não muda e fica um pouco mais firme: a rota do número responde agora
por metade da distância entre os preprints e o conjunto primário, e em mm³ os
preprints continuam sendo os mais variáveis dos dois. Os números estão em
`10_preprints_sensibilidade.md`.
