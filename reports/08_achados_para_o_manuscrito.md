# O que o manuscrito vai sustentar

Síntese dos achados finais, 2026-12-25, antes de redigir. Todo número aqui sai dos arquivos de resultado
em `data/processed/analysis/`; nenhum foi digitado de memória.

**Revisão de 2026-12-29.** Reconferi cada número deste relatório contra os arquivos de resultado, um a um.
Todos reproduzem, com uma exceção: a validação da digitalização no item 9, que dizia 0,43% sem dizer que
esse número é o da média. Corrigida abaixo. As seções 8 e 9 também incorporam as correções de pipeline
descritas em `12_auditoria_pipeline.md` e a análise S8 dos preprints, que não existia em 25 de dezembro.

---

## 1. O achado central

**O CV do grupo controle é 0,217 (IC 95% 0,202–0,234), e o intervalo de predição de 95% vai de 0,06 a 0,84.**
611 grupos controle, 375 estudos, I² 86%.

O intervalo de predição é o resultado, não o IC. Ele diz que um laboratório novo pode encontrar uma
variabilidade catorze vezes maior que outro, e é por isso que saber o CV médio não resolve o problema de
quem vai planejar um experimento. A estimativa pontual tem precisão boa; a quantidade que importa, não.

No cenário em que dispersões ambíguas são lidas como SEM, o CV sobe para 0,247 (IC 0,233–0,261).

---

## 2. Cinco sinais independentes de que a literatura **subestima** a variabilidade

Este é o argumento mais forte do trabalho, e ele não depende de nenhum modelo isolado.

| Sinal | Resultado | Leitura |
|---|---|---|
| Domínios de baixo risco de viés | **1,116 por domínio** (1,05–1,19), p = 0,0005 | cada domínio bem conduzido associa-se a 12% mais variabilidade relatada |
| Dados de desfecho completos | **1,400** (1,14–1,72), p = 0,002 | quem não perde animais sem explicar relata 40% mais |
| Avaliação cega do desfecho | **1,319** (1,12–1,56), p = 0,001 | quem cega relata 32% mais |
| Não relatar atrito | **0,784** (0,64–0,96), p = 0,018 | quem omite mortes e exclusões aparenta 22% menos |
| Assimetria de Egger | inclinação **−1,547** (−2,14 a −0,96), p = 3,3 × 10⁻⁷ | grupos menores relatam variabilidade menor |

E duas análises de sensibilidade apontam igual: retirar as sinalizações de implausibilidade (S5) **sobe** o CV
para 0,275, e restringir aos estudos de baixo risco em ≥5 domínios (S6) dá 0,285 — ainda que com apenas 17
grupos e IC largo (0,210–0,387).

**Conclusão a defender:** 0,217 é um piso. O valor realista para planejamento está mais perto de 0,30. Isto
precisa estar no resumo, não enterrado na discussão.

---

## 3. O que explica a variabilidade

Ordenado pelo teste omnibus (univariado, cenário `as_reported`):

| Moderador | QM p | O que diz |
|---|---|---|
| **Classe do anestésico** | 2,1 × 10⁻⁶ | injetável tem razão de CV **0,676** (0,58–0,78) contra volátil |
| Agente anestésico nomeado | 1,3 × 10⁻⁴ | contra isoflurano: hidrato de cloral 0,690, cetamina 0,651, pentobarbital 0,582; halotano 1,019 |
| Método de medida | 1,7 × 10⁻⁴ | |
| Ano de publicação | 2,3 × 10⁻⁴ | queda de **2,1% ao ano** (0,979; 0,968–0,990) |
| Duração da oclusão | 9,2 × 10⁻⁴ | **≤45 min = 1,554** (1,24–1,95) contra 60 min |
| Sexo | 0,004 | |
| Espécie | 0,017 | |

O achado do anestésico só apareceu depois da harmonização: antes, 22 níveis de grafia o diluíam em ruído.
**Ele sobrevive ao ajuste por tamanho do infarto** (0,676 → 0,690, p continua 7 × 10⁻⁷), então é
reprodutibilidade e não tamanho de lesão. A duração atenua 15% com o mesmo ajuste (1,554 → 1,314, p = 0,018),
mas resiste.

**Não explicam nada:** correção de edema (p = 0,58), momento da avaliação (p = 0,71), método de oclusão
(p = 0,11), monitoramento por Doppler (p = 0,086). Revestimento do filamento cruza o limiar (p = 0,049) mas
apenas pela categoria "não descrito", o que é sinal de relato e não de efeito.

---

## 4. Onde a variabilidade mora

**68% da heterogeneidade está entre estudos, 18% entre grupos do mesmo estudo, 14% é erro amostral.**

Isto desloca a recomendação prática. Copiar um protocolo publicado não compra a reprodutibilidade daquele
laboratório, porque a maior parte da diferença não está no protocolo.

---

## 5. A ressalva metodológica que precisa estar na discussão

**A lei de Taylor: inclinação de ln(SD) sobre ln(média) = 0,867 (0,81–0,92), p contra 1 = 2,6 × 10⁻⁶.**
Por unidade: mm³ 0,771; % do hemisfério contralateral **0,548**.

O CV **não é adimensional** nesta literatura. Infartos maiores carregam CV sistematicamente menor, e parte de
qualquer diferença de CV entre estratos é diferença de tamanho médio de lesão. É uma ressalva sobre a medida
central do próprio trabalho, e omiti-la seria desonesto.

---

## 6. A consequência prática

**O n mediano do grupo controle é 7 animais.** Aplicando o CV agrupado a cada grupo publicado:

- poder mediano para detectar redução de 30%: **66%**
- **21% dos grupos abaixo de 50% de poder**
- **73% abaixo de 80%**

Tabela de tamanho amostral (poder 80%, alfa 0,05 bilateral):

| Redução a detectar | No CV agrupado | No limite superior do intervalo de predição |
|---|---|---|
| 20% | 20 | 278 |
| 30% | **10** | **124** |
| 40% | 6 | 71 |
| 50% | 5 | 46 |

E, pela distribuição lognormal implícita no intervalo de predição, **28 por grupo bastam em cerca de 4 de
cada 5 laboratórios** para a redução de 30%.

---

## 7. Qualidade do relato

| Item | Relatado | Tendência por ano |
|---|---|---|
| Randomização | 59,4% | OR 1,102, p = 2 × 10⁻²⁰ |
| Posição sobre conflito de interesse | 55,8% | OR 1,226, p = 3 × 10⁻⁴⁷ |
| Avaliação cega do infarto | 35,2% | OR 1,001, **p = 0,93** |
| Declaração ARRIVE | 12,0% | OR 1,161, p = 7 × 10⁻¹² |
| Cirurgia cega | 7,4% | OR 1,020, p = 0,30 |
| Cálculo amostral | 4,6% | OR 1,111, p = 4 × 10⁻⁴ |
| Ocultação da alocação | 1,5% | OR 1,134, p = 0,025 |

**A área aprendeu a randomizar e a declarar conflitos, e não aprendeu a cegar.** O cegamento do desfecho não
melhora nada em 25 anos, e é justamente o item que mais se associa a variabilidade relatada maior.

Risco de viés (SYRCLE, 1.058 estudos): ocultação da alocação incerta em **99,3%**, alojamento aleatório em
99,7%, geração de sequência em 95,0%. Apenas 2% dos estudos têm baixo risco em cinco ou mais domínios.

Mortalidade **22,2%** (18,5–26,3) e exclusões **19,8%** (15,7–24,7) entre os que relatam — mas só 20% relatam
mortalidade e 8% relatam exclusões.

---

## 8. Robustez

Nenhuma análise de sensibilidade derruba a conclusão, e a direção das que se movem é informativa:

| Análise | CV |
|---|---|
| Principal | 0,217 |
| S2 sem dispersões convertidas | 0,179 |
| S3 com os grupos de dispersão ambígua, lidos como DP | 0,214 |
| S4 com Doppler monitorado | 0,239 |
| S5 sem sinalizações de implausibilidade | **0,275** |
| S6 baixo risco de viés (≥5 domínios) | **0,285** |
| S7 um grupo por estudo | 0,217 |
| S8 incluindo preprints | 0,200 |
| S9 com o peso amostral do estrato B | 0,218 |
| S10 incluindo o conjunto digitalizado | 0,196 |

Duas mudanças desde 25 de dezembro. A S3 não rodava: a implementação refazia o conjunto primário sob o
interruptor de cenário, o que não inclui grupo ambíguo nenhum. E a linha que a tabela chamava de S8,
"incluindo digitalizados", não é a S8 do protocolo, que é a dos preprints; virou S10 e a S8 verdadeira
entrou. Nenhuma das duas move a estimativa principal. Ver `12_auditoria_pipeline.md`.

A análise de influência deixando um estudo de fora por vez (375 reajustes) move o CV entre 0,216 e 0,219 —
**deslocamento máximo de 0,7%**.

Entre as fontes de incerteza, a ambiguidade SD/SEM pesa mais que a amostragem ou a digitalização: a
estimativa principal vai de 0,217 a 0,247 só com a troca de cenário. A faixa honesta é 0,18 a 0,28.

Uma observação sobre a tabela: S5 e S6 dão o mesmo valor nos dois cenários. Não é coincidência. Uma das
sinalizações de plausibilidade é um CV abaixo de 0,10 num grupo rotulado DP, que é exatamente a condição
em que o cenário `sem_assumed` relê a dispersão como EPM; dos 74 grupos que o cenário tocaria, os 74
carregam alguma sinalização. Nos 17 grupos de S6, nenhum satisfaz a condição. Um revisor vai reparar.

---

## 9. O que um revisor vai atacar, e o que respondemos

**"Vocês triaram só 2.000 de 19.183 registros."** Amostra aleatória, com desenho em duas fases
pré-especificado e peso documentado; S9 mostra que o peso não move a estimativa (0,217 → 0,218).

**"CV não é medida apropriada."** Concordamos em parte, e mostramos: a lei de Taylor dá 0,867 e nós reportamos
isso em vez de esconder. Reportamos também SD e média agrupadas por estrato.

**"Metade dos valores foi digitalizada de figuras."** A análise primária usa só números publicados em texto
ou tabela; os digitalizados entram em S10. A validação cega contra o valor que o mesmo artigo publica, nos
59 pares de cegamento intacto que a emenda de 2026-12-16 define como estimativa principal, dá **erro
relativo absoluto mediano de 0,4% na média** (89% dentro de 5%) e **de 5,1% na dispersão** (49% dentro de
5%). Os dois números precisam aparecer juntos: ler a altura de uma barra é mais
fácil que ler o comprimento de um bigode, e o desfecho primário deste trabalho é o segundo. Reportar só o
0,4% seria usar a precisão de uma medida para avalizar outra.

Essa diferença tem consequência mensurável. Entre os publicados, os grupos cujo valor saiu do texto dão CV
0,217 e os digitalizados dão 0,183 (IC 0,173–0,194).

**"I² de 86% significa que não se deve agrupar."** É o oposto: a heterogeneidade é o achado. Por isso
reportamos intervalo de predição e não apenas IC.

**O ponto fraco real:** S6, o teste mais direto de que estudos melhores relatam mais variabilidade, tem só 17
grupos. Precisa ser apresentado com a imprecisão à mostra, apoiado nos outros quatro sinais e não sozinho.

---

## 10. Confiança na evidência (item 14)

Duas notas, porque uma só engana. Confiança no CV como **estimativa pontual**: muito baixa em todos os oito
estratos. Confiança na **conclusão** de que a variabilidade é alta e heterogênea: moderada em sete dos oito.

Um intervalo de predição largo e um I² alto depõem **contra** a primeira e **a favor** da segunda. São o
achado, não uma falha dele.
