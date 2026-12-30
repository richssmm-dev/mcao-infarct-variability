# Concordância entre as duas extrações independentes (item 10.4)

Data: 2026-12-24. Script: `analysis/63_extraction_agreement.R`.
Resultados: `data/processed/analysis/extraction_agreement.csv` (67 campos).

## Amostra

A concordância foi calculada **na amostra aleatória de 30%** sorteada em 2026-12-06 (semente 20261206),
como manda a emenda daquela data. As extrações E2 feitas fora do sorteio existem no banco e foram
conciliadas, mas estão excluídas deste cálculo: não são amostra aleatória e inflariam a concordância,
porque os primeiros artigos duplamente extraídos foram os mais fáceis.

Pareamento: 435 unidades no nível do estudo e 454 no nível do grupo. Grupos foram pareados por rótulo
normalizado quando o rótulo é único dentro do artigo nas duas extrações, e por posição quando as duas
encontraram o mesmo número de grupos. Sem esse pareamento, apenas 9 a 18 grupos casavam, porque E1 e E2
nomeiam o mesmo grupo de formas diferentes ("Control", "Vehicle", "MCAO").

Estatísticas: kappa de Cohen para campos categóricos (com a concordância bruta ao lado) e CCI(2,1) de
duas vias com erro relativo absoluto mediano para campos numéricos.

## Os campos que sustentam a análise primária

| Campo | n | Estatística | Valor |
|---|---|---|---|
| `infarct_mean` | 184 | CCI | **1,000** (erro relativo mediano 0) |
| `dispersion_value` | 169 | CCI | **0,990** (erro relativo mediano 0) |
| `n_analyzed` | 430 | CCI | **0,981** |
| `n_allocated` | 259 | CCI | 0,988 |
| `dispersion_type` (SD/SEM/incerto) | 454 | kappa | **0,936** |
| `species` | 454 | kappa | 1,000 |
| `infarct_method` | 454 | kappa | 0,954 |
| `occlusion_duration_min` | 362 | CCI | 0,998 |
| `unit_category` | 454 | kappa | 0,822 |
| `ft_decision` (elegibilidade) | 435 | kappa | 0,944 |

**Todos passam com folga.** O desfecho primário não está em risco por erro de extração. O erro relativo
mediano zero nos campos numéricos significa que, quando as duas extrações leem o mesmo número, leem
exatamente o mesmo número: as divergências são de localização, não de leitura.

## O paradoxo do kappa

Vinte e nove campos ficam abaixo de 0,80, e a regra do protocolo manda reextrair. Aplicá-la ao pé da
letra seria errado na maioria dos casos. Quando quase tudo cai numa só categoria, o kappa desaba mesmo
com concordância alta, porque a concordância esperada ao acaso já é quase total:

| Campo | kappa | concordância bruta |
|---|---|---|
| `range` | −0,001 | 0,996 |
| `surgeon_experience_reported` | 0,798 | 0,996 |
| `measure_role` | 0,705 | 0,976 |
| `comorbidity_model` | 0,560 | 0,930 |
| `allocation_concealment` | 0,215 | 0,880 |

`allocation_concealment` é o caso exemplar: 88% de concordância, kappa 0,215, porque 99% dos estudos
não descrevem o item. Reextrair não melhoraria nada — as duas extrações já concordam que não está escrito.

## Campos de texto livre

Outro grupo não deveria entrar na regra: `ambiguity_note`, `page_or_section`, `experiment_label`,
`figure_id`, `table_or_figure_id`, `funding_source`, `exclusion_reasons`, `supplier`. São anotações e
rótulos de procedência, não variáveis. Concordância bruta de 0,03 a 0,73 apenas reflete que duas pessoas
descrevem a mesma coisa com palavras diferentes ("Fig 2A" contra "Figure 2, painel A"). Nenhum entra em
análise.

## Os campos com problema real

Restam seis onde a concordância **bruta** também é baixa, e aí há divergência verdadeira:

| Campo | kappa | bruta | Entra em |
|---|---|---|---|
| `unit_reported` | 0,450 | 0,500 | nada direto (`unit_category`, derivado, tem kappa 0,822) |
| `filament_type_coating` | 0,569 | 0,599 | meta-regressão |
| `anesthetic_agent` | 0,580 | 0,612 | meta-regressão |
| `neuro_score_scale` | 0,601 | 0,667 | análise de escores neurológicos (fase 6) |
| `edema_correction` | 0,553 | 0,700 | meta-regressão |
| `n_reported_how` | 0,623 | 0,747 | rastreabilidade do n |

A causa provável é vocabulário não padronizado: "isoflurano", "isoflurane 2%", "inalatório"; "revestido
de silicone", "silicone-coated", "poli-L-lisina". É problema de codificação, não de leitura.

**Consequência:** a estimativa agrupada do CV não é afetada. A **meta-regressão** é, nos coeficientes de
anestésico, filamento e correção de edema. A análise de escores neurológicos da fase 6 depende de
`neuro_score_scale` e ficaria sobre base frágil.

## Decisão necessária do PI

A regra do protocolo (reextrair campo com concordância < 0,80 em todos os artigos) precisa ser
interpretada, e a interpretação precisa ser registrada como emenda. Três caminhos:

1. **Harmonizar por dicionário, sem reextrair.** Mapear os valores observados desses seis campos para
   categorias fechadas por script, como foi feito com `sequence_generation` no risco de viés. Custo baixo,
   e atinge a causa real. Recomendado.
2. **Reextrair os seis campos nos 1.060 artigos.** Caro e provavelmente reproduz a mesma divergência de
   vocabulário, porque o problema está na ausência de categorias fechadas no formulário.
3. **Reportar e limitar.** Manter como está e declarar que esses moderadores têm concordância moderada,
   retirando-os da meta-regressão principal.

Recomendo a 1, com a 3 como complemento: harmonizar e, ainda assim, reportar a concordância original.

Registre-se também que a regra de 0,80 do protocolo foi escrita sem prever o paradoxo do kappa, e que a
aplicação passa a ser: **concordância bruta abaixo de 0,80 em campo que entra em análise**, excluídos os
campos de texto livre e de procedência.
