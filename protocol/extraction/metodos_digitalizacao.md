# Métodos: digitalização das figuras (texto para o manuscrito)

Rascunho em português para a seção de métodos. Os números marcados com `{…}` são preenchidos por
`analysis/39_digitize_stats.py` a partir dos arquivos de resultado; não editar à mão.

---

## Extração de valores apresentados apenas em figuras

Em parte dos estudos o volume de infarto do grupo controle foi apresentado somente em gráfico, sem valor numérico
no texto ou em tabela ({n_groups} grupos de {n_articles} artigos). Esses valores foram obtidos por **digitalização
dupla com adjudicação da discordância**, conduzida por um modelo de linguagem com visão ({model_name}), com o
procedimento descrito a seguir.

A página do artigo (ou a imagem da figura, quando o texto completo veio do Europe PMC/PMC) foi renderizada em alta
resolução e recortada em torno do painel de interesse, com uma grade de coordenadas em pixels sobreposta. O
digitalizador registrou: (a) a calibração do eixo de valores, isto é, dois rótulos de escala e a posição em pixels de
cada um; (b) a posição em pixels do topo da barra (ou do centro do ponto) do grupo controle; e (c) a posição em
pixels do extremo da barra de erro. A conversão de pixels para a unidade do eixo foi feita por interpolação linear
(ou logarítmica, quando o eixo era logarítmico) por script, e não estimada pelo modelo; a calibração de cada leitura
ficou registrada junto do valor, permitindo auditoria. Quando os pontos individuais eram distinguíveis, cada ponto foi
digitalizado separadamente. Valores de figuras sem rótulos de eixo legíveis, com barras sobrepostas ou com imagem de
resolução insuficiente foram registrados como não legíveis e excluídos da análise principal.

Cada grupo foi digitalizado **duas vezes, de forma independente** (D1 e D2), sem que uma leitura tivesse acesso à
outra. As duas leituras foram consideradas concordantes quando a diferença relativa foi ≤ 5% na média e ≤ 10% na
medida de dispersão. Os grupos fora desses limites ({n_disputed} grupos, {pct_disputed}) passaram por uma **terceira
leitura decisória** (D3), feita contra a imagem em resolução maior, com acesso às duas leituras anteriores e registro
do motivo da divergência; o valor final desses grupos é o da terceira leitura. Nos demais grupos, o valor final é a
média das duas leituras concordantes.

A concordância entre D1 e D2 foi de {pct_agree} dos grupos dentro dos limites, com diferença relativa mediana de
{med_mean} na média e {med_disp} na dispersão. Entre os grupos adjudicados, a terceira leitura ficou mais próxima de
D1 em {closer_d1} casos, de D2 em {closer_d2} e de nenhuma das duas em {closer_neither}, o que não indica viés
sistemático de nenhuma das leituras.

### Validação da exatidão

A exatidão do procedimento foi estimada contra um padrão-ouro publicado. Em parte dos estudos o valor do grupo
controle aparece tanto em número (texto ou tabela) quanto em figura; nesses casos o número publicado é a verdade
conhecida e a figura pode ser digitalizada de forma independente. Uma amostra aleatória de {n_val} grupos elegíveis
(semente 20261216) foi digitalizada por um leitor que não recebeu o valor publicado, e as leituras foram comparadas
com ele.

O erro relativo absoluto mediano foi de **{val_mean_err}** para a média do infarto ({val_mean_ci}; percentil 90
{val_mean_p90}; {val_mean_w5} das leituras dentro de 5%), com erro mediano com sinal de {val_mean_signed}, isto é,
sem tendência a superestimar ou subestimar. Para a medida de dispersão o erro relativo mediano foi de
**{val_disp_err}** ({val_disp_ci}; percentil 90 {val_disp_p90}).

A análise do erro da dispersão mostrou que ele depende do comprimento da barra de erro na figura: {err_small} quando
a dispersão é menor que 8% da média, contra {err_mid} (8–15%) e {err_big} (acima de 15%). Em unidades da escala o
erro é pequeno ({abs_err} sobre dispersão mediana de {med_disp_true}); o que cresce é o erro relativo, porque uma
barra curta ocupa poucos pixels. Como o desfecho primário é o coeficiente de variação, erro aleatório na dispersão
não desloca a estimativa central mas infla a heterogeneidade entre estudos. Por isso os grupos com barra curta
({n_small} grupos) foram relidos a 600 dpi, com recorte restrito ao painel, registrando-se o número de pixels em que
cada medida se apoia; o valor relido substituiu o anterior.

Como consequência dessa validação, a análise principal foi restrita aos grupos com média e dispersão publicadas em
número, e os grupos com valor obtido por digitalização passaram a compor análise de sensibilidade. Reporta-se a
proporção de grupos digitalizados por estrato e a comparação entre as duas análises, uma vez que estudos que
apresentam resultados apenas em figura podem diferir sistematicamente dos que publicam valores numéricos. Na análise
que inclui os grupos digitalizados, a variância do erro de digitalização estimada na validação, por faixa de
comprimento de barra, foi descontada da heterogeneidade observada, e o resultado é apresentado com e sem essa
correção.

### Representatividade da amostra de validação

A validação só pode usar grupos cujo valor foi publicado em número, e é possível que esses estudos desenhem figuras
mais legíveis que os estudos que apresentam resultados apenas graficamente; nesse caso a exatidão medida seria
otimista. Isso foi verificado diretamente, comparando os dois conjuntos na característica que determina o erro de
leitura, o comprimento relativo da barra de erro. A distribuição é praticamente a mesma: mediana de {val_cv_med} nos
grupos de validação e {rev_cv_med} nos grupos da revisão, com {val_cv_short} e {rev_cv_short} de barras curtas
(dispersão < 8% da média), respectivamente. A amostra de validação é, se algo, ligeiramente mais difícil que o
conjunto que entra na revisão, de modo que a exatidão relatada não é otimista. Na passagem de alta resolução, cada
medida de dispersão passou a se apoiar em uma mediana de {px_median} pixels.

### Cegamento

O cegamento é imposto pela ferramenta e não apenas pela instrução ao leitor: antes da renderização, todo bloco de
texto fora do recorte e todo bloco com mais de 40 caracteres em qualquer posição são preenchidos de branco no próprio
PDF, de modo que legendas e texto de resultados não chegam ao leitor, enquanto rótulos de eixo e nomes de grupo, que
são curtos, permanecem legíveis. A localização do painel na página é feita sobre uma renderização com todo o texto
suprimido. Registre-se que na primeira rodada de validação o procedimento dependia apenas da instrução e o valor
impresso foi visto em {n_unblinded} de {n_val} grupos, relatados pelos próprios leitores; esses grupos foram relidos
sob o procedimento descrito acima, e a estimativa apresentada usa as releituras.

### Registro dos valores

Todos os valores obtidos por esse procedimento receberam `digitized_flag = 1` e foram mantidos em colunas separadas
dos valores extraídos de texto e tabela. Está prevista análise de sensibilidade restrita aos
grupos com valores numéricos publicados, isto é, excluindo os valores digitalizados.

---

**Nota sobre a terminologia:** o desenho é de dupla digitalização com adjudicação da discordância, e não de
triplicata: a terceira leitura foi aplicada apenas aos grupos discordantes, não a todos.
