# Fase 2: busca e deduplicação

**Data das buscas:** 2026-11-17 (PubMed, Europe PMC) e 2026-11-20 (Embase, Scopus, WoS) · **Status:** concluída; amostra de 2.000 sorteada. Pendentes: teste de sensibilidade e revisão de possíveis duplicatas.

Estratégia: `protocol/search_strategies.md` v0.2 (modelo E espécie, sem bloco de desfecho, sem revisões, anos 2000–2025). Contagens: `reports/02_prisma_counts.json`.

## Identificação

| Fonte | Registros | Observação |
|---|---|---|
| PubMed | 16.096 | Baixado em 4 faixas de anos por causa do limite de 10.000 registros por busca da API; a soma bate com a contagem total da busca |
| Europe PMC | 15.883 | Por origem: MEDLINE 15.214, preprints 478, CBA 102, ETH (teses) 34, AGR 31, PAT (patentes) 15, PMC 9 |
| **Total identificado** | **31.979** | |
| Duplicatas removidas | 15.422 | Ligações: PMID 15.200, DOI 11.385, título + ano 15.194 (uma mesma duplicata pode ser ligada por mais de uma regra) |
| **Registros únicos** | **16.557** | Origem: 15.203 nas duas fontes, 874 só no PubMed, 480 só no Europe PMC |
| Possíveis duplicatas não fundidas | 22 pares | Para revisão do PI: `data/processed/possible_duplicates_for_review.csv` |

## Universo de amostragem

| | Registros |
|---|---|
| Únicos | 16.557 |
| Preprints separados (sem versão publicada encontrada) | 317 |
| **Universo de amostragem** | **16.240** |

Teses e patentes (cerca de 50) ficam no universo e serão excluídas na triagem com o código E1.

**Ano de estratificação:** o mais antigo entre o ano do fascículo e o da publicação eletrônica. Assim, 154 artigos com fascículo de 2026 e versão eletrônica até 2025 entram no estrato do ano eletrônico.

## Problemas encontrados e soluções

1. **Limite de 10.000 registros da API do PubMed.** A primeira execução falhou com erro HTTP 400. A busca agora é feita em faixas de anos, e o script confere que o total bate.
2. **Quedas de rede (DNS) repetidas.** Os scripts agora tentam de novo após falha de conexão. O PubMed grava um arquivo por lote: uma execução interrompida pode ser retomada com `RUN_DATE=<data>`, e os lotes já baixados são pulados.
3. **Tamanho dos arquivos.** Os brutos (59 MB e 22 MB) e os CSVs por fonte ficam no disco, fora do git. São versionados as strings de busca, as contagens e a base deduplicada compactada (`records_deduplicated.csv.gz`, 12 MB). O arquivamento dos brutos fica para o Zenodo, no fim do projeto.

## Pendências
1. **Exportações do PI** (instruções na seção 6 de `protocol/search_strategies.md`): Embase, Web of Science e Scopus em `data/raw/search_results/`. Depois, rodar de novo `analysis/12_deduplicate.R`, que já lê RIS, o CSV do Scopus e o texto delimitado do WoS.
2. **Teste de sensibilidade:** os 20 estudos que o PI sabe serem elegíveis.
3. **Revisão dos 22 pares de possíveis duplicatas.**
4. **Sorteio estratificado dos 2.000 registros:** feito só depois de entrarem todas as fontes, porque o universo muda com elas.

---

## Atualização de 2026-11-20: Embase, Scopus e Web of Science (provisória)

| Fonte | Registros |
|---|---|
| PubMed | 16.096 |
| Europe PMC | 15.883 |
| Scopus | 19.516 |
| Web of Science | 19.437 (20 lotes) |
| Embase | 10.000. **Incompleto:** os arquivos embase1 a embase3 eram cópias de embase0 e foram pulados pelo script |
| **Total identificado** | **80.932** |
| Duplicatas removidas | 51.948 |
| **Únicos** | **28.984** |
| Fora de 2000–2025 | 13 |
| Preprints separados | 312 |
| Removidos por critério automático de título/resumo | 9.700 |
| **Universo de amostragem (provisório)** | **18.959** |

**Regra harmonizada de título/resumo** (emenda aprovada pelo PI em 2026-11-20; protocolo, item 8):
- Os registros encontrados só no Embase, no Scopus ou no WoS entram no universo apenas se o título ou o resumo contiver um termo do bloco de modelo.
- Sem a regra, os registros exclusivos dessas bases eram em grande parte irrelevantes. Com o termo do modelo no título ou resumo: só Embase 37/4.250; só WoS 279/3.661; só Scopus 1.658/2.761.
- Contribuição das outras bases ao universo: 2.715 registros, a maioria do Scopus (1.642 só no Scopus).

**Pendente:**
- **Embase completo:** refazer a busca com a string restrita (sem `'brain ischemia'/exp`) e exportar todos os lotes de 10.000. Depois disso, rodar de novo `analysis/12_deduplicate.R` e fazer o sorteio.
- **Revisão de 41 pares de possíveis duplicatas** (`data/processed/possible_duplicates_for_review.csv`).

---

## Resultado final (2026-11-20): todas as fontes e sorteio

| Etapa (PRISMA 2020, identificação) | Registros |
|---|---|
| PubMed | 16.096 |
| Europe PMC | 15.883 |
| Embase (string restrita, 3 lotes) | 19.488; a interface informou 19.489 (diferença de 1 registro, sem causa identificada) |
| Scopus | 19.516 |
| Web of Science | 19.437 |
| **Total identificado** | **90.420** |
| Duplicatas removidas | 65.380 |
| **Únicos** | **25.040** |
| Fora de 2000–2025 | 13 |
| Preprints separados | 251 |
| Removidos por critério automático de título/resumo | 5.593 |
| **Universo de amostragem** | **19.183** |
| **Amostra sorteada** (estratificada por ano, semente 20261120) | **2.000** (cerca de 10,4% de cada ano) |

**A amostra (`data/processed/sample_2000.csv`):**
- 1.665 registros estão no PubMed, 27 só no Europe PMC e 308 só nas demais bases.
- 1.995 têm resumo.
- Alocação por ano: `reports/02_sample_allocation.csv`.
- Script: `analysis/13_draw_sample.R`.

**Pendentes:**
- Revisão dos 36 pares de possíveis duplicatas.
- Teste de sensibilidade com os 20 estudos do PI.
- Rotulagem do piloto pelo PI, exigida antes da triagem completa.
