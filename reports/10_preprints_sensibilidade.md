# Análise de sensibilidade 8 — inclusão de preprints

Estado: triagem concluída, recuperação em andamento, extração não iniciada.
Última atualização: 2026-12-25.

## Por que esta análise existe

O protocolo pré-especificou oito análises de sensibilidade. A oitava era
"incluindo preprints". A auditoria pré-manuscrito (reports/09) encontrou que ela
nunca foi feita: o código tinha uma S8, mas era outra análise ocupando o número.
Os 251 preprints haviam sido separados na triagem e a lista nem sequer tinha
sido preservada — um buraco de reprodutibilidade que já foi fechado
(`data/processed/preprints_set_aside.csv`, IDs P00001–P00251).

Vale lembrar o argumento científico, que é mais forte do que o de robustez. A
revisão encontrou cinco sinais independentes de que estudos mais rigorosos
relatam **mais** variabilidade, não menos: 1,116 por domínio SYRCLE de baixo
risco (p = 0,0005), 1,400 para dados de desfecho completos, 1,319 para avaliação
cega do desfecho, 0,784 para quem não relata perdas, e uma inclinação de Egger de
−1,547 (p = 3,3 × 10⁻⁷). Se isso descreve o mecanismo correto — seleção na
publicação contra grupos controle dispersos —, preprints, que passam por menos
filtro editorial, deveriam mostrar CV **maior**, não menor. É um teste
falsificável, não apenas uma checagem de robustez.

## Por que os preprints puderam ser buscados integralmente

O desenho em duas fases existe porque a recuperação de texto completo era cara:
dos 1.869 registros que passaram a triagem, 686 exigiam busca manual e apenas
150 foram sorteados (peso 4,5733). Esse custo não se aplica aqui. Preprints são
100% abertos por definição. Recomendei o contrário duas vezes nesta sessão,
apoiado numa suposição de custo que eu não tinha verificado.

## Triagem

Os 251 preprints foram triados contra o mesmo protocolo da amostra principal,
com os mesmos códigos de exclusão, em seis lotes de até 42 registros
(`data/processed/sr_preprints/batches/`, decisões em
`decisions/p00N.json`, consolidado em `screening_decisions.csv`).

| Lote | n | Incluir | Incerto | Excluir |
|---|---|---|---|---|
| p001 | 42 | 35 | 6 | 1 |
| p002 | 42 | 37 | 3 | 2 |
| p003 | 42 | 38 | 2 | 2 |
| p004 | 42 | 39 | 2 | 1 |
| p005 | 42 | 39 | 2 | 1 |
| p006 | 41 | 38 | 1 | 2 |
| **Total** | **251** | **226** | **16** | **9** |

242 registros avançam (incluídos mais incertos); 9 foram excluídos: quatro por
tipo de publicação (uma revisão sistemática, um preprint retirado pelos autores,
dois outros), três por modelo fora do escopo (fototrombose, impacto cortical
controlado, transplante de microbiota sem cirurgia de MCAO), um por espécie
(macaco *Macaca mulatta*) e um por desfecho.

A taxa de avanço de 96,4% está muito acima da amostra principal e era esperada:
a busca que produziu estes registros já filtrava por MCAO.

### Um desvio que precisa ser declarado

**A triagem destes 251 registros foi feita por um único revisor.** A amostra
principal usou dois revisores independentes, com 99,2% de concordância, kappa de
0,935 e 16 conflitos em 2.000 registros — o que prevê cerca de 2 conflitos em
251. Essa concordância medida é a justificativa, e não uma alegação de
equivalência. O desvio entra na seção 16 do protocolo e precisa aparecer no
manuscrito.

## Recuperação do texto completo

O Europe PMC indexa estes preprints, mas **não hospeda o texto completo de
quase nenhum**: dos 242, apenas 2 têm `inEPMC = Y`
(`data/processed/sr_preprints/retrieval_probe.csv`). A recuperação teve de ir aos
servidores que publicaram cada preprint, com a rota resolvida por API aberta:

| Servidor | n | Rota | Funciona |
|---|---|---|---|
| Research Square | 186 | Link de text-mining do Crossref → `/article/<id>/v<n>.pdf` | sim |
| bioRxiv | 27 | `api.biorxiv.org` para a versão → `.full.pdf` | sim |
| Authorea | 19 | Link direto do Crossref | não — 403 |
| Preprints.org | 7 | `/manuscript/<id>/v<n>/download` | não — página intermediária |
| F1000Research | 2 | Europe PMC `fullTextXML` | sim |
| PeerJ Preprints | 1 | Link do Crossref | não — 403 |

Authorea, Preprints.org e PeerJ devolvem 403 ou uma página intermediária a um
cliente honesto. Dá para contornar trocando o User-Agent por um de navegador;
não fiz isso, e não vou fazer. São 27 registros que entram no fluxograma deste
estrato como **não recuperados**, exatamente como os 116 não recuperados da
amostra principal. Se você quiser esses 27, o caminho é você mesmo baixá-los no
seu navegador e colocá-los em `data/raw/pdfs/`.

Restam 215 textos completos recuperáveis automaticamente, 88,8% dos 242. Cada
arquivo é registrado em `fulltext_manifest.csv` com URL, status HTTP, tamanho e
sha256, de modo que qualquer número extraído depois rastreia até o documento
exato de onde veio.

## Extração

Ler 215 manuscritos inteiros não é prático, e não foi assim que a amostra
principal foi tratada. `analysis/82_preprint_extraction_packets.py` reduz cada
texto aos trechos que carregam os campos do dicionário — espécie, método e
duração da oclusão, anestésico, rótulos de grupo, n por grupo, os valores de
infarto e sua unidade, e se a barra de erro é DP ou EPM — e, o que importa mais,
descobre **qual figura guarda o valor de infarto**, juntando as referências de
figura citadas na mesma frase que uma afirmação sobre volume de infarto. Cada
citação guarda o deslocamento em caracteres, de modo que todo valor extraído
pode ser conferido contra o texto de onde saiu. O pacote mediano tem 1.211
caracteres.

Os campos extraídos são os essenciais da variabilidade: n analisado, média,
dispersão, tipo de dispersão, unidade, origem do valor e figura. Os moderadores
do dicionário principal (diâmetro do filamento, limiar de queda de FSC,
espessura do corte e o resto) **não** são extraídos neste estrato, porque S8 é
uma análise da estimativa agrupada e não de moderadores. Ficam NA, e isso está
declarado.

**Extração concluída nos 215 recuperados.** 163 elegíveis, 52 não elegíveis,
**172 grupos controle** (`preprint_groups.csv`). Rendimento final: 0,80 grupo
controle por preprint recuperado.

Os 52 não elegíveis são, na maioria, estudos de ômica, microbiota ou
comportamento que rodam MCAO e **não medem volume de infarto em grupo nenhum** —
alguns dizem isso de forma explícita, como o P00023 ("infarct volume measurement
was not relevant for evaluation of neflamapimod"). Cinco eram modelo ou espécie
fora do escopo e deveriam ter saído na triagem: infarto do miocárdio (P00021),
demência vascular (P00030), fototrombose (P00174, que estava como incerto),
trombose venosa cerebral com MCAO só como comparador de transcriptoma (P00186,
idem), e o P00017, que relata volume de infarto apenas nos 186 pacientes
humanos, não no braço animal.

**Três duplicações dentro do estrato**, todas por dupla postagem no Research
Square, resolvidas mantendo o DOI mais antigo, como na amostra principal
(R00106/R00149):

| Mantido | Removido | Evidência |
|---|---|---|
| P00102 | P00107 | Zhang Q, PSD-93-CX3CL1, mesmo ano, títulos quase idênticos |
| P00115 | P00077 | Dong T, l-borneolum e Dll4/Notch1, mesmo modelo e mesma fórmula |
| P00203 | P00210 | Cao G, DOIs consecutivos, sequências de primers e frase de resultado idênticas |

Composição dos 172 grupos: 108 de rato e 64 de camundongo; 157 transitórios e 13
permanentes; 123 MCAO sem tratamento e 49 veículo; anos de 2016 a 2025, com pico
em 2021. A dispersão declarada é DP em 85, EPM em 49, não declarada em 32, mais
um caso de mediana com amplitude (P00079) e um de IC 95% (P00232), que exigem
conversão. **16 grupos carregam flag de ambiguidade** e precisam de conferência
antes de entrar na síntese — entre eles o P00192, cujo desvio de 0,77 sobre uma
média de 37,21 é apertado demais para um grupo controle, e o P00064, cujo resumo
chama de mediana o que os resultados reportam como média com EPM.

**141 dos 172 grupos (82%) têm o valor só na figura** e estão em
`digitize_queue.csv`. Apenas 26 grupos chegam com média e dispersão completas do
texto. A proporção é ainda mais desfavorável que os 62% da amostra principal, o
que reforça a conclusão: sem digitização não há S8.

## Digitização

O pipeline está montado e validado de ponta a ponta.
`analysis/84_render_preprint_figures.py` localiza a página que contém cada
figura — pela legenda, pelo número da figura e pela presença de imagem, com a
capa do Research Square descartada — e renderiza a 300 dpi: **274 páginas de 137
estudos**. A leitura registra só pixels (dois pontos de calibração do eixo, o
pixel da média, o comprimento da barra de erro) e
`analysis/85_convert_preprint_digitizations.py` faz a conversão por aritmética,
nunca a olho — a mesma regra da amostra principal.

Duas leituras feitas como validação:

- **P00029**, figura 2B: grupo Model em **16,4%** com EPM de **1,2%**, n = 6. A
  legenda declara média ± EPM e n = 6.
- **P00009**, figura 1D: oito cepas fundadoras após pMCAO, sem braço de
  tratamento, de **2,67 mm³** (CAST/EiJ) a **33,6 mm³** (A/J). O texto do artigo
  diz que o infarto de WSB/EiJ é 8,7 vezes o de CAST/EiJ; as barras lidas dão
  **8,5**. É uma conferência independente da calibração, e ela passa.

Esse estudo também obrigou a corrigir a extração: ele tinha sido registrado como
um grupo e são oito, já que cada cepa é um grupo MCAO sem tratamento. Com a
correção o estrato tem **179 grupos controle**, dos quais **148 esperavam
digitização**.

### A primeira leitura está fechada

**138 grupos de 127 estudos foram lidos.** Outros **10 estudos não têm valor
aproveitável** e estão registrados um a um em `digitize_unreadable.csv`, com o
motivo por extenso. Os motivos se separam em quatro tipos, e vale distingui-los
porque só um deles é falha de quem leu:

- **Sem painel utilizável no PDF** — P00020, P00134, P00138 e P00135. Neste
  último os métodos e os resultados descrevem TTC em cinco tempos, mas nenhuma
  das oito figuras postadas traz placa de TTC ou eixo de infarto, e quatro delas
  vêm com a linha *Legend not included with this version*.
- **Medido e nunca relatado** — P00213 (só fotos de TTC), P00084 (método ImageJ
  completo, afirmação de significância, nenhum número em oito legendas
  conferidas), P00108 (TTC só para validar o modelo) e P00244, que quantifica a
  *recuperação* da lesão entre o dia 1 e o dia 7 e nunca o infarto.
- **Em suplemento não postado** — P00183 e P00223. Os dois apontam para figuras
  suplementares que a postagem não carrega. São recuperáveis se você baixar os
  arquivos suplementares no servidor.
- **Ilegível na resolução postada** — P00148, onde marcadores e bigode se
  fundem num borrão de cerca de três pontos percentuais mesmo a 20×.

A leitura foi feita em duas modalidades. Onde a figura plota os animais um a
um, a média e o DP saem dos pontos, não do bigode — é leitura direta e vence
uma barra de erro escondida atrás dos marcadores. Para separar marcadores
sobrepostos passei a limiarizar a coluna e a dividir os aglomerados pela área de
um marcador isolado, em vez de contar a olho: no P00001 isso devolveu
exatamente os 27 pontos que o artigo declara, com média 53,25 contra a linha
desenhada em 53,01; no P00194 os cinco marcadores dão 42,17 contra o topo da
barra em 41,97; no P00235 os oito dão 37,37 contra 37,36. Essa concordância
entre o que os pontos dizem e o que a barra desenha é a conferência que cada
leitura desse tipo carrega.

Nove leituras puderam ser conferidas contra o próprio texto do artigo: P00009
(razão 8,5 lida contra 8,7 declarada), P00080 (43,9 contra 44,23), P00082 (~44
contra 44,20), P00089 (mediana 27,16 contra 27,2), P00128 (33,3 contra 33,24),
P00178 (35,8 contra "approximately 35%"), P00179 (10,5 contra 10,56) e P00068
(45,51 contra 45,6).

### O que a leitura encontrou nas figuras

- **Eixo rotulado "%" mas escalado como fração, oito vezes** — P00102, P00109,
  P00139, P00177, P00204, P00238, P00242 e P00057. No P00057 a própria fórmula
  dos métodos multiplica por 100, de modo que o eixo e a fórmula se contradizem.
  O P00156 é o caso inverso: eixo "Infarct Volume/%" com escala de 0 a 4,0,
  cerca de um décimo do que a fórmula do artigo produziria.
- **Painel que não fecha consigo mesmo** — P00143. Seus três marcadores dão
  média 45,0, a barra está desenhada em 41,3 e o bigode não decorre de nenhum
  dos dois. Ficou marcado para adjudicação.
- **Legenda que contradiz o eixo** — P00249 declara média ± EPM com n = 3,
  enquanto o eixo do painel lê n=15 e n=12 e traz esse número de pontos.
- **Tipo de dispersão não declarado** — 17 leituras. Em alguns casos a
  aritmética do painel resolve: no P00022 quatro marcadores dão média 16,63
  contra linha em 16,57 e EPM 2,40 contra extremos em 2,42, enquanto cinco
  pontos ou barras de DP não fecham com nada.
- **Sem n em lugar nenhum** — 23 leituras. O P00129 é o extremo: todas as
  figuras trazem *Legend not included with this version*.
- **O localizador de páginas erra** — em P00053, P00070 e P00144 a página com o
  painel de infarto não estava indexada e foi renderizada à mão; em P00071,
  P00129, P00215 e P00223 ele rankeou outra figura à frente. O índice de páginas
  foi corrigido nos quatro primeiros casos.
- **O script de pendências rastreava estudos, não grupos**, e por isso escondeu
  três segundos grupos controle — o braço veículo do P00115, o braço vlPOA do
  P00235 e o braço sham-estimulado do P00245 — atrás de um primeiro grupo já
  lido, reportando zero. Corrigido em `analysis/88_next_to_digitise.py`.

A distribuição que sai daí: **CV mediano 0,114**, P10 0,048, P90 0,235, mínimo
0,025 (P00188) e máximo 0,740 (P00139). Para comparação, a amostra principal deu
CV 0,217. A leitura dos preprints, portanto, não aponta na direção predita — mas
isso é uma impressão de leitura bruta, não o resultado de S8: a síntese tem de
rodar com o mesmo modelo e os mesmos dois cenários antes de qualquer afirmação.

### A segunda leitura (D2) está fechada

Os 50 grupos sorteados com a semente 20261225 foram relidos. Onze deles tiveram
a primeira leitura feita nesta mesma sessão, então não são cegos de verdade e
estão marcados como tal nos arquivos; a tabela abaixo separa os dois conjuntos.
A comparação sai de `analysis/92_compare_d1_d2.py`, com as mesmas tolerâncias do
estrato principal: 5% na média, 10% na dispersão.

| campo | todos (50) | só os cegos (39) |
|---|---|---|
| média | 47/49 = 0,959 (mediana 0,5%, pior 6,3%) | 36/38 = 0,947 (mediana 0,7%) |
| dispersão | 30/47 = 0,638 (mediana 6,1%, pior 108%) | 22/38 = 0,579 (mediana 8,5%) |
| tipo de dispersão | 43/50 = 0,860 | 34/39 = 0,872 |
| n | 37/50 = 0,740 | 26/39 = 0,667 |

A média passa com folga. A dispersão e o n não passam, e a emenda de 2026-12-25
diz que basta um campo abaixo de 0,80 para o estrato voltar inteiro à prancheta.

O que a comparação mostra, porém, é mais específico do que isso. Dos 47 pares
comparáveis, 17 ficam fora da tolerância, e em 11 deles a D2 leu um bigode
**mais curto** que a D1 — o mesmo sentido em quase todos: a D1 juntou o contorno
superior da barra ao bigode e leu os dois como um só. Os casos extremos são o
P00009_g08 (0,96 contra 0,29), o P00036 (1,45 contra 0,48) e o P00163 (0,42
contra 0,17).

Isso tem uma explicação que não é aleatória. No meio da D1 o método mudou: as
leituras iniciais foram feitas a olho sobre recortes ampliados, e as finais —
mais todas as da D2 — por limiarização e perfil de linha, que separa a tampa do
bigode do contorno da barra e dos asteriscos. Separando os 50 grupos por esse
critério:

| primeira leitura | n | concordância da dispersão | diferença mediana |
|---|---|---|---|
| com perfil de linha documentado | 6 | 5/6 = 0,833 | 0,0% |
| a olho | 41 | 25/41 = 0,610 | 7,0% |

Ou seja, o problema não é do estrato: é das leituras feitas a olho. Das 138
leituras da D1, 19 documentam perfil de linha e 119 não; dessas 119, 43 já têm
uma D2 programática, o que deixa **76 grupos** para reler.

O n é um caso à parte e mais simples. Quase todos os 13 desacordos vêm de a D1
ter usado o n da planilha de extração e a D2 o n que a própria legenda declara,
e em vários estudos os dois números divergem: o P00209 diz oito ratos por grupo
na legenda contra doze na extração, o P00238 diz cinco contra três, o P00222
quinze contra três. Não é erro de leitura de figura; é conflito entre a legenda
e o corpo do texto, e cada caso precisa de decisão na adjudicação.

Duas médias ficaram fora da tolerância, e as duas por escolha de painel, não por
medida. No P00202 o painel repete os quatro braços em cinco momentos e a regra
do momento mais próximo de 24 h escolhe o bloco BASAL, com 264 ± 11; se a
adjudicação preferir o T2 de três dias, o valor é 248 ± 32 — dispersão três
vezes maior. No P00133 a diferença de 5,2% também é de leitura de painel. Os
dois entram na D3.

### A releitura programática da dispersão

Os 76 grupos marcados para releitura são, na verdade, 65: os outros onze foram
lidos como pontos individuais ou como box plot, e aí nenhum bigode foi medido
contra o topo de uma barra, que é onde o problema está.

A releitura tem duas partes. `analysis/93_reread_dispersion.py` pega o painel,
o grupo controle e a calibração da primeira leitura — nada disso é decidido de
novo — e mede só o bigode: acha a barra descendo cada candidato até a linha de
base, e lê a tampa como o topo da haste contínua que chega à barra. Antes de
usá-lo, ele foi testado contra os 43 grupos que já tinham uma segunda leitura
programática feita à mão: **onde ele propõe, acerta em 17 de 18**, e o único
caso em que não acerta discorda de onde as duas passadas põem a borda da barra
dentro de um contorno de seis pixels, não de onde está a tampa. Essa validação
é o que autoriza aceitar suas propostas nos grupos que ninguém releu.

Ele recusa 30 dos 65, e recusa bem: painéis com barras de cores diferentes lado
a lado, fotografias de TTC que ele confunde com barras, gráficos de dispersão
com linha de média em vez de barra, barras brancas com contorno, barras com
trama xadrez, um gráfico de barras horizontais. Esses 30 foram lidos à mão com
`analysis/94_write_reread.py`, sempre por perfil de linha, nunca a olho.

Três coisas apareceram no caminho e nenhuma delas é de medida:

- **A página do P00009 foi re-renderizada depois da primeira leitura.** As
  coordenadas que ela gravou não caem mais sobre nada: a linha de base de 1891
  virou 1948,5. O mapa linear entre as duas renderizações leva as oito médias
  de cepa exatamente sobre os oito topos de barra do arquivo atual, o que é a
  prova de que é a mesma figura, e foi assim que as barras foram identificadas.
- **Duas calibrações estavam erradas.** No P00086 a primeira leitura pôs a
  linha de base em 2262, onde essa página não tem eixo nenhum. No P00152 pôs em
  2526 quando o eixo do painel está em 2487 — e aí o erro de escala cancelou o
  de posição, então o valor saiu certo e as coordenadas, não.
- **O P00142 estava errado na D2, não na D1.** A segunda leitura pôs a tampa em
  613,5, que cai no vão branco entre o asterisco e a tampa real; os pixels não
  têm nada entre as linhas 603 e 618. Corrigido.

A escolha de um valor por grupo sai de `analysis/95_final_values.py`, com uma
regra só: o valor vem de uma leitura feita por perfil, nunca de uma feita a
olho. Dos 138 grupos, 65 vêm da releitura R1, 43 da D2 e 30 da D1 — dos quais
19 já tinham nascido programáticas e 11 são os de pontos e box plot.

O efeito sobre a dispersão:

| | n | mediana | P10 | P90 | mín | máx |
|---|---|---|---|---|---|---|
| CV só com a D1 | 131 | 0,114 | 0,048 | 0,235 | 0,025 | 0,740 |
| CV depois da releitura | 131 | **0,107** | 0,041 | 0,235 | 0,018 | 0,726 |

A mudança mediana por grupo é de −2,0%: 77 bigodes encurtaram, 26 alongaram e
28 ficaram iguais. As maiores quedas são P00009_g08 (−70%), P00036 (−67%) e
P00163 (−60%), todas do mesmo tipo — contorno da barra lido como parte do
bigode. A maior alta é o P00237, +297%, e é correção genuína na direção
contrária: um recorte a 10x mostra uma haste longa com tampa em 344 e topo de
barra em 405, 61 pixels, contra os 15 da primeira leitura.

Depois de tudo isso **sobra um único grupo com duas leituras programáticas em
desacordo**, o P00129, contra os 28 que a comparação D1/D2 tinha listado. Os
outros 27 não eram desacordo entre métodos: eram a leitura a olho contra a
programática, e a programática substituiu a outra.

### Adjudicação D3

Trinta e nove grupos passaram pela adjudicação: 27 tiveram o valor alterado, 6
foram confirmados sem mudança e 6 foram excluídos da síntese. O registro de
cada decisão, com o motivo, está em
`data/processed/sr_preprints/adjudication.csv`, e os valores alterados viram
uma quarta passada, D3, que `analysis/95_final_values.py` prefere a todas as
outras. As leituras anteriores ficam no disco; nada foi sobrescrito.

**A única discordância de medida** era o P00129, e ela se desfez na régua: as
duas passadas põem a tampa no mesmo lugar e o topo da barra a um pixel de
distância, num bigode de oito pixels. Remedido com o meio de cada transição de
anti-aliasing, dá 8,5 pixels — o número da D1 sobre o topo de barra da D2.

**Duas escolhas de painel**, e as duas foram revertidas:

- No **P00202** a regra do momento mais próximo de 24 h escolhia o bloco BASAL.
  Mas BASAL não é uma medida do desfecho desta revisão: os métodos do próprio
  artigo dizem que a imagem de difusão foi adquirida *once the artery occlusion
  was successfully achieved*, o que é verificação do modelo, e uma lesão de
  difusão aguda não é um infarto. Sua dispersão apertada descreve o quanto a
  oclusão foi reprodutível, não o quanto a lesão varia. Fica o T2 de três dias,
  248 ± 32, e o desvio da regra está declarado.
- No **P00197** a primeira leitura tinha trocado o dia 1 pelo dia 3 **porque o
  bigode do dia 1 é quase invisível**. Isso é seleção pelo próprio desfecho da
  revisão: descartar um momento porque sua dispersão parece pequena enfraquece
  a estimativa agrupada para cima. Revertido para o dia 1, com CV de 0,025 e
  confiança 0,4. Um valor extremo medido não é motivo para procurar outro.

**O P00124 mudou de painel e de fonte.** A fila sorteou o grupo com o rótulo
*MCAO/R + DMSO* e a leitura tinha pegado a Figura 3c, o braço MCAO/R puro do
experimento do stargazin, onde nenhum braço é solvente. O DMSO é o veículo do
experimento do H89, que é outro, e tem seu próprio controle isquêmico na Figura
5c. O valor passa a vir do texto do artigo: 25,17 ± 3,51 com n = 6. E o 3,51 é
DP, não o EPM que o artigo declara — isso se confirma duas vezes, porque tanto
na Figura 3c quanto na 5c o bigode desenhado mede o valor do texto dividido por
raiz de seis. **As figuras deste artigo desenham o erro padrão e o texto
reporta o desvio padrão**, diga o que disser a seção de estatística.

**Quatro conflitos de n**, todos entre a legenda e o corpo do texto:

| estudo | conflito | decisão |
|---|---|---|
| P00209 | 12 alocados, 8 na legenda, 6 no TTC | **6** — os métodos dizem que seis ratos por grupo foram sorteados e sacrificados para o TTC |
| P00222 | 15 na alocação, 3 na análise | **3** — cada grupo de 15 foi dividido em cinco subgrupos de três, um por análise |
| P00238 | 3 na extração, 5 na legenda do painel | **5** — é o que a legenda prende ao painel lido |
| P00249 | 3 na legenda, 15 no eixo | **15, e DP** — contados os marcadores com a linha de média mascarada saem dezesseis blocos a 107 pixels cada, e esses pontos têm DP perto de 6,4 contra um bigode desenhado de 8,2; o EPM deles seria 1,6 |

**Os dois rótulos "DMSO"** eram ambos erro de extração. No P00118 o DMSO existe
só no trabalho com células, como veículo contra o qual o succinato dissódico
foi testado; não há braço de solvente in vivo e a barra MCAO pura fica.

**Os 16 grupos com flag de ambiguidade**, todos de valor vindo do texto, foram
resolvidos um a um. Duas unidades saíram de renderizar a figura do PDF: o
P00050 é mm³ (o eixo da Figura 1B diz *Infarct Volume (mm3)*) e o P00055 é por
cento sem denominador declarado (*Brain infarction Volume(%)*), que é a
categoria própria do protocolo. O P00232 virou DP por conversão do IC 95%: com
n = 6 o multiplicador t é 2,571, o erro padrão sai 8,524 e o DP 20,88, e a
conta volta exatamente ao intervalo publicado. O P00064 é média com EPM, não
mediana — a legenda diz que as barras de erro são o erro padrão da média, e
mediana não vem com mais ou menos.

**Três conversões de box plot** com o estimador de Wan (2014). Os dois braços
do P00089 saem com CV 0,150 cada, iguais até a terceira casa, o que é o teste
de que a conversão está se comportando. O P00071 dá 3,670 ± 0,577. O P00199
usa mínimo, mediana e máximo em vez do resumo de cinco números: com n = 3 o
primeiro quartil é o mínimo de novo, e alimentá-lo ao estimador dá CV 1,55.
Pela forma reduzida sai 37,44 ± 34,67, CV 0,93 — próximo dos 35,0 ± 31,3 que
as três estatísticas desenhadas dão se forem lidas como as três observações.

**Seis exclusões**, todas por não atenderem a um critério de elegibilidade:

- **P00067** mede volume hemisférico preservado duas semanas depois, que é
  atrofia numa escala invertida, não volume de infarto.
- **P00078** (dois grupos) não reporta dispersão nem n, e junta tratados com
  não tratados num só número.
- **P00245** (dois grupos) analisou uma secção representativa por grupo: sem
  dispersão, sem n acima de um, e em pixels quadrados de uma fotografia.
- **P00148** tem o bigode ilegível na resolução em que o preprint foi postado.

Dos 138 grupos digitalizados, **135 carregam dispersão** e 3 saíram. A
distribuição final:

| | n | P10 | P25 | mediana | P75 | P90 | mín | máx |
|---|---|---|---|---|---|---|---|---|
| CV | 135 | 0,039 | 0,065 | **0,110** | 0,167 | 0,235 | 0,018 | 0,926 |

Os CV mais altos são P00199 (0,93, um animal de três sem infarto nenhum),
P00139 (0,73), P00044 (0,60) e P00243 (0,43).

### S8 — a síntese principal acrescida dos preprints

A entrada sai de `analysis/97_build_s8_input.py`: **135 dos 179 grupos** do
estrato entram. Saem 6 por exclusão na adjudicação e 38 por não terem média,
dispersão ou n — desses, 10 são os estudos sem painel aproveitável e **25
reportam infarto com dispersão mas sem tamanho de grupo**, o que o protocolo
exclui no item 5.2.5. Perder um quinto das leituras boas por falta de n é, por
si só, um achado sobre qualidade de relato neste estrato.

A síntese é `analysis/98_s8_preprints.R`, com o modelo do protocolo
(`rma.mv`, REML, `~1 | study_id/group_id`, Knapp-Hartung) e os dois cenários.
A conversão de dispersão para DP não foi reescrita: é a função do dataset
principal, copiada, e o script confere linha a linha que ela reproduz a coluna
`sd` do dataset antes de ajustar qualquer coisa — se divergir, para. Dos 135,
**126 sobrevivem à conversão**; os 9 que caem têm tipo não resolvido, que é o
mesmo tratamento que o pipeline principal dá a eles.

| cenário | análise | grupos | estudos | CV | IC95% | IP95% | I² |
|---|---|---|---|---|---|---|---|
| as_reported | conjunto primário (referência) | 611 | 375 | **0,2172** | 0,2018–0,2338 | 0,056–0,839 | 86 |
| as_reported | só preprints | 126 | 119 | **0,1518** | 0,1332–0,1729 | 0,043–0,534 | 81 |
| as_reported | **S8** primário + preprints | 737 | 494 | **0,2005** | 0,1878–0,2140 | 0,052–0,780 | 85 |
| sem_assumed | conjunto primário | 611 | 375 | 0,2467 | 0,2329–0,2613 | 0,089–0,682 | 77 |
| sem_assumed | só preprints | 126 | 119 | 0,1925 | 0,1745–0,2123 | 0,083–0,448 | 66 |
| sem_assumed | **S8** | 737 | 494 | 0,2340 | 0,2224–0,2461 | 0,086–0,636 | 76 |

O conjunto primário reproduz 0,2172, o mesmo valor da análise principal, que é
a confirmação de que o modelo é o mesmo.

#### A predição direcional

O protocolo pergunta: se a seletividade editorial explica os cinco sinais de
que estudos mais rigorosos relatam mais variabilidade, os preprints devem
mostrar **CV maior, não menor**.

Ao pé da letra, **a predição é contrariada**. Os preprints dão CV 0,152 contra
0,217 do conjunto primário, com intervalos que não se tocam, e o mesmo nos dois
cenários. Acrescentá-los move a estimativa agrupada de 0,2172 para 0,2005.

Mas a comparação, do jeito que está posta, confunde duas coisas, e as duas são
verificáveis.

**Primeira: a rota do número.** O conjunto primário é só valor de texto — a
emenda de 2026-12-17 moveu todo grupo digitalizado do estrato publicado para o
conjunto de sensibilidade. Os preprints são quatro quintos digitalizados.
Dentro da própria amostra publicada, que tem as duas rotas:

| | grupos | estudos | CV | IC95% |
|---|---|---|---|---|
| publicados, valor de texto | 611 | 375 | 0,2172 | 0,2018–0,2338 |
| publicados, valor digitalizado | 859 | 519 | 0,1831 | 0,1731–0,1937 |
| preprints (4/5 digitalizados) | 126 | 119 | 0,1518 | 0,1332–0,1729 |

Digitalizar, por si, baixa o CV medido em **0,034**. Isso é metade dos 0,065
que separam os preprints do conjunto primário.

(A referência digitalizada aqui já incorpora a correção de rótulos descrita em
`12_auditoria_pipeline.md`, aplicada em 2026-12-29. Antes dela o pipeline
descartava 103 grupos digitalizados por formato de rótulo e a referência saía
0,1953 sobre 760 grupos, o que fazia a rota parecer responder por um terço da
distância em vez de metade.)

**Segunda, e esta é a maior: o que cada estrato reporta.** Três quartos dos
grupos de preprint trazem uma porcentagem (56% sem denominador declarado, 16%
do cérebro inteiro) contra um quarto em mm³ nos publicados digitalizados. E
unidade de porcentagem dá CV mais baixo que mm³ nos dois estratos. Comparando
dentro de cada categoria:

| unidade | preprints | publicados digitalizados |
|---|---|---|
| mm³ | **0,290** (0,214–0,395; 19 gr) | 0,223 (0,199–0,249; 217 gr) |
| % do cérebro | 0,132 (0,090–0,194; 20 gr) | 0,143 (0,125–0,164; 75 gr) |
| % sem denominador | 0,127 (0,108–0,148; 69 gr) | 0,154 (0,136–0,174; 175 gr) |

Dentro de unidade a diferença some ou inverte. Em mm³ os preprints são **mais**
variáveis, que é a direção predita, com intervalos que se sobrepõem. Em
porcentagem do cérebro são iguais. Só em porcentagem sem denominador ficam
modestamente abaixo.

#### O que se pode afirmar

A leitura honesta é que **S8 não sustenta a predição nem o seu contrário**. Os
preprints não mostram a variabilidade maior que a hipótese da seletividade
editorial previa, e a variabilidade menor que aparece no agregado é em boa
parte composição: um estrato que reporta sobretudo porcentagens comparado com
um que reporta sobretudo volumes, e porcentagens variam menos nos dois.

O que S8 mostra com clareza é outra coisa, e ela vale para a revisão inteira:
**a rota pela qual o número chega — texto ou figura — move o CV medido em
cerca de um décimo**, e isso é uma propriedade do método de extração, não dos
animais.

## O que falta

1. **Decidir sobre os dois problemas do pipeline principal**, medidos em
   `reports/12_auditoria_pipeline.md` e não corrigidos: `to_sd` descarta 99
   grupos digitalizados por formato de rótulo, e a S3 implementada não é a que
   o protocolo descreve — os 36 grupos ambíguos do conjunto primário nunca
   entram em análise nenhuma. Nenhum dos dois move a estimativa principal.
2. Escrever S8 no manuscrito junto da predição e do que a estratificação por
   unidade mostra.
3. Os 27 preprints de Authorea, Preprints.org e PeerJ continuam não recuperados.
   Se você quiser esses, o caminho é baixá-los no seu navegador e colocá-los em
   `data/raw/pdfs/`.
