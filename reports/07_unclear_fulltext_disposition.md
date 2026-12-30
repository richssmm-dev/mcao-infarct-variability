# Os 31 artigos com elegibilidade "unclear", e onde eles entram no PRISMA

Gerado ao montar o fluxograma, que não fechava: 1.482 avaliados em texto completo menos 392 excluídos dá
1.090, e os incluídos são 1.058. A diferença são estes 31, registrados com `ft_decision = "unclear"`.

Cada um tem motivo registrado, e eles não têm todos o mesmo destino. O PRISMA 2020 separa *estudos incluídos
na revisão* de *estudos incluídos na síntese*, e é essa distinção que resolve o caso.

## Grupo 1 — 5 artigos: na verdade texto completo não recuperado

O arquivo que temos não é o artigo, ou é só parte dele. Não houve julgamento de elegibilidade porque não houve
o que julgar.

| ID | Problema |
|---|---|
| R00027 | O PDF tem só a capa do artigo de Ginkgo/MCAO; o resto são páginas de um trabalho de glioma sem relação |
| R00169 | Só o resumo |
| R00408 | Só as páginas 1 e 2 (resumo e métodos); resultados ausentes |
| R00553 | É uma revisão em russo sobre pós-condicionamento, não o artigo esperado |
| R00112 | Arquivo não corresponde ao registro |

**Proposta:** mover para "texto completo não recuperado", que passa de 116 para 121, e tirá-los dos 1.482
avaliados, que passam para 1.477. É o que de fato aconteceu com eles.

## Grupo 2 — 26 artigos: elegíveis, sem dado utilizável

São estudos de MCAO em roedor com grupo controle, dentro dos critérios. O que falta é o dado.

| Subgrupo | n | Natureza |
|---|---|---|
| Valor só em figura inacessível ou em suplemento não fornecido | 16 | R01067, R01335, R01396, R01600, R01618, R01727, R01807, R01834, R01850, R01140, R01450, R01489, R01791, R00520, R00344, R00910 |
| O n do grupo controle nunca é declarado | 7 | R00347, R00449, R00519, R00745, R01197, R01206, R01854 |
| A medida não é volume de infarto comparável (área por fatia, atrofia de superfície, valor agrupado) | 3 | R00224, R00933, R01581 |

**Proposta:** reportar como **incluídos na revisão e excluídos da síntese, por ausência de dado utilizável**,
que é a categoria que o PRISMA 2020 prevê. Não são exclusões por inelegibilidade: dizer que foram excluídos
subestimaria quanto da literatura é elegível mas inutilizável, e esse número é por si um achado do trabalho —
26 estudos elegíveis que não se pode sintetizar porque o dado não está publicado de forma recuperável.

## Efeito no fluxograma, se as duas propostas forem aceitas

| Caixa | Agora | Proposto |
|---|---|---|
| Texto completo não recuperado | 116 | 121 |
| Texto completo avaliado | 1.482 | 1.477 |
| Excluídos no texto completo | 392 | 392 |
| Publicação duplicada removida | 1 | 1 |
| **Incluídos na revisão** | 1.058 | **1.084** |
| Excluídos da síntese por ausência de dado utilizável | — | 26 |
| **Incluídos na síntese** | 1.058 | **1.058** |

A conta fecha: 1.477 − 392 − 1 = 1.084, e 1.084 − 26 = 1.058.

Nenhuma estimativa muda. O que muda é a honestidade do fluxograma e a possibilidade de reportar os 26 como
resultado: a proporção da literatura elegível que não pode ser sintetizada.

## Decisão necessária

1. Mover os 5 para "não recuperado"?
2. Reportar os 26 como incluídos na revisão e fora da síntese, em vez de excluídos?

Recomendo sim para as duas. A alternativa — mantê-los como "unclear" — deixa o fluxograma sem fechar, e um
revisor vai perguntar.
