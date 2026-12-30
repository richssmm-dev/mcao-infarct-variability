# Adjudicação D3 — as 39 decisões, para revisão

Trinta e nove grupos do estrato de preprints chegaram à adjudicação. Vinte e
sete tiveram o valor alterado, seis foram confirmados sem mudança e seis saíram
da síntese. O registro em `data/processed/sr_preprints/adjudication.csv` tem o
texto integral de cada decisão; aqui está o resumo para você conferir.

Cada decisão virou uma quarta passada, D3, que `analysis/95_final_values.py`
prefere a todas as outras. As leituras anteriores continuam no disco. Reverter
qualquer uma destas decisões é apagar um registro D3, não refazer leitura.

---

## Sete que pedem o seu olho

Estas são as que envolvem julgamento, não medida. As outras 32 seguem de uma
regra do protocolo ou de um número que o artigo declara.

**1. P00202 — desviei da regra dos 24 h, declaradamente.**
O painel repete os quatro braços em cinco momentos: BASAL, 3, 7, 14 e 28 dias.
A regra do momento mais próximo de 24 h escolhe BASAL. Mas os métodos dizem que
a imagem de difusão foi adquirida *once the artery occlusion was successfully
achieved* — é verificação de modelo, e lesão de difusão aguda não é infarto.
Peguei o T2 de três dias. **Efeito: 264 ± 11 (CV 0,041) vira 248 ± 32 (CV
0,129).** Se você preferir a letra da regra, o grupo volta a BASAL e puxa a
mediana do estrato para baixo.

**2. P00197 — reverti uma escolha que selecionava pelo desfecho.**
A primeira leitura trocou o dia 1 pelo dia 3 *porque o bigode do dia 1 é quase
invisível*. Isso é escolher momento pelo tamanho da dispersão, que é o nosso
próprio desfecho. Voltei ao dia 1. **Efeito: CV 0,065 vira 0,025**, e o grupo
passa a ser um dos mais extremos do estrato. A medida é frágil (o bigode é mais
curto que o marcador é largo, confiança 0,4), mas a alternativa enviesa.

**3. P00124 — troquei o painel e a fonte do valor.**
A fila sorteou o grupo com rótulo *MCAO/R + DMSO*; a leitura tinha pegado a
Figura 3c, onde nenhum braço é solvente. O DMSO é o veículo de outro
experimento (H89), com seu próprio controle isquêmico na Figura 5c. Passei a
usar o texto do artigo: **25,17 ± 3,51 com n = 6**. E tratei o 3,51 como DP, não
como o EPM que o artigo declara, porque nas duas figuras o bigode desenhado mede
o valor do texto dividido por raiz de seis. Se você discordar, o grupo volta à
Figura 3c com 0,259 ± 0,026.

**4. P00092 — escolhi o n menor sem evidência direta.**
A legenda diz "n=5 or 3" e não diz qual painel é qual. Peguei 3, o que dá menos
peso ao grupo. É uma convenção que inventei aqui; se você preferir 5, ou
preferir deixar o grupo fora enquanto não se resolve, é uma linha de código.
A mesma convenção vale para o P00025, onde "N=12-14" virou 12.

**5. P00199 — um CV de 0,93 vindo de um animal.**
Box plot com n = 3 em que o quartil inferior e o bigode inferior estão os dois
em zero: pelo menos um de três animais não teve infarto nenhum, contra um máximo
de 60%. Converti por Wan com mínimo/mediana/máximo e saiu 37,44 ± 34,67. Com o
resumo de cinco números sairia CV 1,55, que o estimador não sustenta nesse n.
É o maior CV do estrato e vai dominar qualquer leave-one-out.

**6. P00079 — "median ± range" tratado como DP.**
A legenda diz mediana ± amplitude, que não é um par que converte. Li o 13,64
como DP porque: amplitude não vem com mais ou menos; o artigo testou com t de
Student, que compara médias; e como EPM daria DP 43 sobre média 36,66, CV 1,2,
impossível para uma quantidade positiva limitada. Como DP dá CV 0,37, e a
medida companheira na mesma frase dá 0,40 pela mesma leitura.

**7. As seis exclusões.**
P00067 mede volume hemisférico preservado em escala invertida (atrofia, não
infarto). P00078 (dois grupos) não tem dispersão nem n e mistura tratados com
não tratados. P00245 (dois grupos) analisou uma secção por grupo, em pixels
quadrados de fotografia. P00148 tem o bigode ilegível. Nenhuma delas me parece
discutível, mas são seis grupos a menos e mexem no peso do estrato B.

---

## As outras 32

### Discordância entre duas leituras por perfil (1)

| grupo | o que estava em jogo | decisão |
|---|---|---|
| P00129 | D1 lia 8,5 px de bigode, D2 lia 7,5 — 12,5% num bigode de oito pixels | Remedido pelo meio de cada transição de anti-aliasing: 8,5 px. As duas passadas punham a tampa no mesmo lugar; divergiam só no topo da barra. CV 0,034 |

### Conflito de n entre legenda e texto (11)

| grupo | conflito | decisão |
|---|---|---|
| P00025_g01 | "N=12-14 por grupo" | **12**, o extremo menor. Os dois momentos são animais diferentes — TTC é terminal, um rato morto às 6 h não é corado de novo às 72 — então os dois grupos ficam |
| P00025_g02 | idem, 72 h | **12**, mesma razão |
| P00088 | n = 7 inferido de 14 divididos em dois subgrupos | **7**. O protocolo só exclui quando o número não pode ser derivado, e aqui pode |
| P00092 | "n=5 or 3" sem dizer qual painel | **3** ⚑ (ver acima) |
| P00111 | nenhum n registrado | **6**. Os métodos dizem que os ratos (n=6) foram decapitados às 24 h para a medida de infarto |
| P00169 | 15 na alocação, 45 usados e 35 bem-sucedidos nos resultados | **15**, o menor, e confiança 0,6 pela contradição. O valor 18,36 ± 4,93 é do braço Zea Longa — a frase completa dá os dois braços |
| P00192 | nenhum n registrado | **6**, que a legenda da figura dá |
| P00209 | 12 alocados, 8 na legenda, 6 no TTC | **6**. Os métodos dizem que seis por grupo foram sorteados e sacrificados para o TTC; a legenda cobre painéis comportamentais também |
| P00222 | 15 alocados, 3 na análise | **3**. Cada grupo de 15 foi dividido em cinco subgrupos de três, um por análise |
| P00238 | 3 na extração, 5 na legenda do painel | **5**, que é o que a legenda prende ao painel lido |
| P00249 | 3 na legenda, 15 no eixo | **15**. Contei os marcadores com a linha de média mascarada: dezesseis blocos a 107 px. Também mudei o tipo para DP (ver abaixo) |

### Tipo de dispersão (4)

| grupo | o que estava em jogo | decisão |
|---|---|---|
| P00055 | não declarado | **unclear**, e os dois cenários carregam. Também resolvi a unidade |
| P00064 | o resumo chama 31,3% de mediana, os resultados dão 31,3 ± 4,9 | **média com EPM**. A legenda diz que as barras de erro são o erro padrão da média, e mediana não vem com mais ou menos. O Mann-Whitney explica a palavra no resumo |
| P00079 | "median ± range" | **DP** ⚑ (ver acima) |
| P00234 | não declarado em lugar nenhum | **continua unclear**. Não há nada no artigo que resolva; é o registro honesto |

E o **P00249**, que virou DP: os pontos contados têm DP perto de 6,4 e EPM 1,6,
contra um bigode desenhado de 8,2. A legenda do artigo diz EPM com n = 3, que é
copiado das figuras de imunofluorescência.

### Unidade (2)

| grupo | o que estava em jogo | decisão |
|---|---|---|
| P00050_g01 | 26,9 ± 4,0 sem unidade | **mm³**. Renderizei a Figura 1B do PDF a 300 dpi: o eixo diz *Infarct Volume (mm3)*, e os dez pontos cinza espalham entre 11 e 53 em torno de uma barra em 27 |
| P00050_g02 | idem, fêmeas | **mm³**, mesma figura, mesma medida |

E o **P00055**, onde o eixo da Figura 2C diz *Brain infarction Volume(%)* sem
dizer de quê — vai para a categoria própria do protocolo, por cento sem
denominador. 23,3 mm³ seria pequeno demais para um rato.

### Conversão de box plot (4)

Todas com o estimador de Wan (2014).

| grupo | resumo de cinco números | decisão |
|---|---|---|
| P00071 | 2,92 / 3,33 / 3,66 / 4,10 / 4,27, n=8 | 3,670 ± 0,577, CV 0,157. O painel desenha uma cruz para a média e ela cai ao lado da resposta do estimador |
| P00089_g01 | 23,56 / 24,79 / 27,16 / 29,86 / 30,76, n=5 | 27,24 ± 4,08, CV 0,150 |
| P00089_g02 | 23,65 / 24,09 / 27,03 / 28,92 / 31,18, n=5 | 26,86 ± 4,03, CV 0,150 — os dois braços saem iguais até a terceira casa, que é o teste da conversão |
| P00199 | 0 / 0 / 44,74 / 47,39 / 60,28, n=3 | 37,44 ± 34,67 ⚑ (ver acima) |

### Conversão de intervalo de confiança (1)

**P00232**: média 56,69 mm³ com IC 95% de 34,78 a 78,61, n = 6. O multiplicador
t é 2,571, o erro padrão sai 8,524 e o DP 20,88. A conta volta exatamente ao
intervalo publicado. O 17 da alocação não é o que foi corado.

### Confirmações sem mudança (7)

| grupo | o que estava em jogo | por que fica como está |
|---|---|---|
| P00022 | SD num lugar, EPM noutro; um marcador largo que podiam ser dois | A aritmética do painel resolve: quatro pontos dão média 16,63 contra linha em 16,57 e EPM 2,40 contra tampas em 2,42. Cinco pontos não fecham com nada |
| P00082 | tampa e topo de barra a quatro pixels | Confiança subiu de 0,45 para 0,7: o texto dá o braço irmão MCAO-KO como 44,20 ± 1,028% (CV 0,023), então as barras de erro desta figura são mesmo assim |
| P00118 | fila chamava o grupo de "controle DMSO" | O DMSO existe só no trabalho com células. Não há braço de solvente in vivo; a barra MCAO pura fica |
| P00133 | 5,2% de diferença na média entre as duas leituras | A calibração da D2 é a certa — a página tem uma linha de 391 pixels em 1626-1629 e nada em 1640 — e o valor já vinha dela |
| P00143 | três marcadores dão média 45,0, a barra está em 41,3 | Ficam os marcadores. A legenda diz n = 3 e há exatamente três marcadores: eles são os animais. Barra que não decorre dos pontos é erro do artigo |
| P00156 | o eixo não segue a fórmula do próprio artigo, por um fator de dez | Fica para a análise de CV, que é escala-livre. Sai da análise em escala absoluta e da estratificação por unidade |
| P00203 | raster de 831 px, tampas discordam em 1,5 px (~20% da dispersão) | A releitura programática já passou por aqui e concorda em quais corridas são as tampas. É caso de leave-one-out, não de descarte |

### Exclusões (6)

| grupo | motivo |
|---|---|
| P00067 | volume hemisférico preservado em duas semanas: atrofia em escala invertida, não volume de infarto |
| P00078_g01 | sem dispersão, sem n, e mistura tratados com não tratados num só número |
| P00078_g02 | idem, braço de oclusão transitória |
| P00148 | bigode ilegível na resolução em que o preprint foi postado |
| P00245_g01 | uma secção representativa por grupo: sem dispersão, sem n acima de um, em pixels quadrados |
| P00245_g02 | idem, braço de estimulação sham |

---

## Onde isso deixa o estrato

Dos 138 grupos digitalizados, 135 carregam dispersão e 3 saíram. Somando os de
valor textual, a adjudicação tirou seis grupos no total.

| | n | P10 | P25 | mediana | P75 | P90 | mín | máx |
|---|---|---|---|---|---|---|---|---|
| CV, grupos digitalizados | 135 | 0,039 | 0,065 | **0,110** | 0,167 | 0,235 | 0,018 | 0,926 |

Contra CV mediano 0,217 da amostra principal.

As três decisões que mais mexem na mediana são, nesta ordem: o P00202 (que a
empurra para cima), o P00197 (para baixo) e o P00199 (que não mexe na mediana
mas domina a cauda). Se você quiser, dá para rodar a S8 com e sem cada uma
delas e ver o tamanho do efeito antes de fechar.
