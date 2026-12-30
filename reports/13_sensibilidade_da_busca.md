# Sensibilidade da estratégia de busca

**Data:** 2026-12-30 · **Script:** `analysis/111_search_recall.py` · **Dados:** `data/processed/analysis/search_recall_gold_standard.csv`

O protocolo (item 7) prevê testar a estratégia contra um conjunto de estudos sabidamente
elegíveis, com meta de recuperar ao menos 19 de 20 no PubMed. O teste não tinha sido executado.

## Como o conjunto-ouro foi montado

Escolher os estudos da nossa própria amostra tornaria o teste circular: a string obviamente
recupera o que ela mesma trouxe. Escolhê-los de revisões organizadas **pelo modelo** teria o
mesmo problema de forma mais sutil, porque essas revisões acham justamente os estudos que dizem
"MCAO" no título ou no resumo.

O conjunto veio das listas de referências de **oito meta-análises pré-clínicas organizadas por
intervenção**, não por modelo: resveratrol, berberina, ácido úrico, sulfeto de hidrogênio,
apelina, nitroglicerina, febre e rapamicina. Esses grupos acharam os estudos pelo nome da
substância, então a forma como cada estudo nomeia o modelo é independente da busca que o
encontrou.

Das 424 referências únicas de 2000 a 2025 com PMID, 92 passaram por uma triagem de elegibilidade
feita sobre o **conteúdo** do resumo (isquemia focal em roedor, com volume ou tamanho de infarto
medido), nunca sobre a presença dos termos que a string procura, o que anularia o teste.

## Resultado

| Estratégia | Recuperados de 92 | % |
|---|---|---|
| String atual (v0.2) | 76 | **82,6** |
| + `"MCA occlusion"[tiab]` | 79 | 85,9 |
| + termos embólicos | 78 | 84,8 |
| + `"Infarction, Middle Cerebral Artery"[mh]` | 80 | 87,0 |
| + `"middle cerebral artery"[tiab]` sem "occlusion" | 86 | 93,5 |
| Todos os acréscimos | 87 | **94,6** |

**A meta de 95% não é alcançada pela string atual.** A recuperação medida é de 82,6%, o que
significa que cerca de um em cada seis estudos elegíveis não entra no universo da amostragem.

## Por que os 16 escapam

Nenhum dos 16 traz qualquer termo do bloco 1 no título ou no resumo. Eles nomeiam o modelo de
outras formas:

- modelo embólico descrito como "focal embolic model of cerebral ischemia", que é elegível pelos
  nossos critérios;
- "MCA occlusion" com a sigla, em vez da frase por extenso ou de "MCAO";
- "middle cerebral artery ischemia" em vez de "occlusion";
- descrições genéricas como "focal ischemic stroke" ou "cerebral ischemia-reperfusion".

A perda é **terminológica e sistemática**, não aleatória. Os termos que a recuperariam estão
listados no próprio `protocol/search_strategies.md`, sob "Acréscimos candidatos, a testar antes de
congelar a estratégia", e esse teste nunca foi executado antes de a busca ser congelada.

## O que isso significa para os resultados

A cobertura é incompleta de forma conhecida e caracterizável. Não há razão aparente para que a
escolha de palavras com que um artigo nomeia o modelo se correlacione com a variabilidade do
infarto que ele relata, mas isso é uma suposição, não uma medida: não testamos a variabilidade dos
16 perdidos. A limitação entra no manuscrito com o número medido, em lugar da declaração genérica
que havia antes.

Refazer a busca com a string ampliada exigiria nova amostragem, nova triagem e nova extração, e
não é viável nesta submissão.

## Direção do viés, se houver

A pergunta que decide se a cobertura incompleta importa não é o seu tamanho, e sim se os perdidos
diferem dos recuperados naquilo que medimos.

Diferem. Entre os 16 perdidos, 4 (25%) descrevem modelo embólico, contra 3 de 76 (4%) entre os
recuperados (Fisher unilateral, p = 0,016). Isso tem causa clara: o nosso bloco de modelo não
cobre "focal embolic model" nem "preformed clot", e esses estudos são elegíveis pelos critérios.

No conjunto principal, o modelo embólico é o mais variável que medimos:

| Método de oclusão | n | CV mediano | IQR |
|---|---|---|---|
| filamento | 501 | 0,209 | 0,13–0,34 |
| eletrocoagulação distal | 86 | 0,261 | 0,16–0,41 |
| coágulo embólico | 10 | 0,293 | 0,22–0,38 |

As duas observações juntas indicam que a cobertura incompleta **deprime** a estimativa agrupada,
em vez de inflá-la. A direção coincide com a dos cinco sinais de condução do estudo: o 0,217 é um
piso, e esta é mais uma razão para lê-lo assim.

A cautela devida: são 10 grupos embólicos no conjunto principal e 4 entre os perdidos. A direção
é consistente, a magnitude não é estimável com esses números.
