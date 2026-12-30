# Fase 0: checagem da lacuna e viabilidade

**Projeto:** mcao-variability
**Data de execução:** 2026-11-12
**Status:** aprovado pelo PI em 2026-11-12. Errata no mesmo dia (abaixo).

> **Errata (2026-11-12, após a aprovação).** Os totais de períodos da versão aprovada somavam as contagens anuais. Isso conta duas vezes os artigos cuja publicação eletrônica e impressa caem em anos diferentes, porque o campo `[dp]` do PubMed casa com as duas datas. Com uma única consulta de intervalo (registros únicos), os totais corretos da variante pm_C são: **2000–2025 = 6.927** (e não 7.919); 2015–2025 = 4.108 (e não 4.703); 2020–2025 = 2.473 (e não 2.811). Sem o bloco de desfecho (pm_F), 2000–2025 continua em 16.096, porque esse número já vinha de uma consulta de intervalo. Logo, o bloco de desfecho corta 57% dos registros, não 50%. As contagens anuais do CSV continuam válidas como contagens por ano, mas não devem ser somadas. A recomendação (opção c) não muda; N = 2.000 passa a corresponder a ≈ 29% do universo. Os números abaixo já estão corrigidos.

---

## 1. Resumo executivo

1. **Lacuna confirmada, mas com concorrentes diretos.** Três meta-pesquisas já analisaram a variabilidade do volume de infarto em grupos controle de MCAO: Ström et al. 2013 (ratos, 502 grupos), Ingberg et al. 2016 (camundongos, 500 grupos) e Usui et al. 2021 (ratos, 1.318 grupos, base CAMARADES). Nenhuma delas oferece tabelas de tamanho amostral, intervalos de predição ou ferramenta online. Os dados de Ström e Ingberg param em 2011–2012. O manuscrito precisa citar os três e explicar o que acrescenta; não dá para dizer que "ninguém fez".
2. **Volume de literatura (PubMed, 2000–2025):** 6.927 registros únicos com a string do brief restrita a título/resumo e sem revisões. Se o bloco de desfecho for retirado, são 16.096 registros (o bloco corta cerca de 57%).
3. **Recomendação de amostragem:** opção (c), amostra aleatória estratificada por ano (2000–2025), com cerca de 1.500 a 2.000 registros (≈ 22–29% por ano, semente fixa). Antes de fechar o tamanho, um piloto de 150 registros para estimar a taxa real de elegibilidade.
4. **Pendência de ambiente:** Git, R e Python **não estão instalados** nesta máquina. Criei a estrutura de pastas, mas **não consegui inicializar o controle de versão**. Os scripts da Fase 0 foram escritos em PowerShell para rodar já. Peço autorização para instalar Git e R (ver seção 7).

---

## 2. Métodos da checagem

| Etapa | Fonte | Script | Saída bruta |
|---|---|---|---|
| Busca de revisões e meta-pesquisas prévias | PubMed (6 estratégias) + Europe PMC (1 estratégia) | `analysis/00_prior_reviews_search.ps1` | `data/raw/search_results/00_prior_reviews_*_2026-11-12.*` |
| Buscas dirigidas (Howells 2010, Holman 2016, Crossley 2008, Dirnagl 2006, calculadoras online, CV recente) | PubMed | comandos ad hoc, registrados neste relatório | — |
| Contagem por ano | PubMed E-utilities (`rettype=count`) e Europe PMC (`hitCount`) | `analysis/00_pubmed_counts_by_year.ps1` | `reports/00_record_counts_by_year.csv`, `data/raw/search_results/00_count_queries_2026-11-12.json` |
| Cenários de amostragem | aritmética sobre as contagens | `analysis/00_sampling_scenarios.ps1` | `reports/00_sampling_scenarios.csv` |

As 6 estratégias do PubMed devolveram 390 registros únicos e o Europe PMC, 159. Fiz a triagem por título e li o resumo dos 20 mais próximos. Nos quatro trabalhos centrais (Ström 2013, Ingberg 2016, Usui 2021, Holman 2016), conferi os números no texto completo em acesso aberto (Europe PMC, PMC3637133, PMC4753409, PMC8168858, PMC4699644).

**Limite desta checagem:** a busca de trabalhos prévios foi feita só em PubMed e Europe PMC. Não procurei em Embase, Scopus, Web of Science nem na literatura cinzenta (por exemplo, relatórios do MultiPART), e não li todos os 390 registros na íntegra.

---

## 3. Tabela comparativa dos trabalhos existentes

### 3.1 Meta-pesquisas sobre variabilidade e mortalidade em grupos controle (concorrentes diretos)

| Trabalho | Espécie | Fonte e período dos dados | Estudos / grupos controle | Desfechos | Método | Valores-chave reportados | Tabelas de n ou ferramenta? |
|---|---|---|---|---|---|---|---|
| Ström JO et al. 2013, *BMC Neurosci* 14:41. PMID 23548160, doi:10.1186/1471-2202-14-41 | Rato | Medline; inclusão consecutiva retroativa a partir de 10/06/2011 até "saturação"; 1.430 artigos avaliados | 346 artigos / 502 grupos | CV do infarto; mortalidade | Regressão múltipla do CV bruto (em pontos percentuais absolutos), ponderada pelo n | CV médio 28,9%; n médio por grupo 9,0. Wistar e filamento com silicone dão menor CV; método embólico aumenta mortalidade | Não |
| Ingberg E et al. 2016, *Sci Rep* 6:21086. PMID 26876353, doi:10.1038/srep21086 | Camundongo | Medline; consecutiva retroativa a partir de 09/01/2012; 2.118 artigos avaliados | 334 artigos / 500 grupos | CV do infarto; mortalidade | Mesmo desenho de Ström 2013 | CV médio 29,5%; mortalidade 14 ± 12% (**calculada em só 80 dos 500 grupos que a reportaram**). Oclusão permanente, Swiss e C57BL/6 dão menor CV; êmbolo aumenta CV; laser Doppler reduz CV | Não. Os autores dizem que o estudo "permite estimar a variabilidade a priori", mas não fornecem tabela nem ferramenta |
| Usui T, Macleod MR, McCann SK et al. 2021, *PLoS Biol* 19:e3001009. PMID 34010281, doi:10.1371/journal.pbio.3001009 | Rato | Base CAMARADES (período não verificado no texto) | 778 estudos / 1.318 grupos | lnCV nos controles; lnRR e lnCVR dos tratamentos | Metanálise e meta-regressão multinível do lnCV; imputação múltipla | CV geral ≈ 23,6% | Não. O objetivo é defender a "heterogeneização" do desenho, não planejar tamanho amostral |

**Observação técnica sobre Usui 2021:** no texto, o SD foi calculado como SEM × √(n − 1). A conversão padrão é SEM × √n. Para grupos de n ≈ 8 a 10, isso subestima o SD em cerca de 5–7%. Não é motivo de crítica no manuscrito, mas reforça que o nosso protocolo deve especificar a conversão.

### 3.2 Trabalhos relacionados (não concorrentes diretos)

| Trabalho | Escopo | Relação com o projeto |
|---|---|---|
| Holman C et al. 2016, *PLoS Biol* 14:e1002331. PMID 26726833 | Atrito (perda de animais) em estudos de AVC e câncer: simulação + amostra de 100 artigos (316 experimentos de infarto) | Mostra que o atrito quase nunca é explicado (13/38 experimentos de AVC com atrito documentado). Sustenta a nossa análise de viés de atrito, mas não estima variabilidade |
| Crossley NA et al. 2008, *Stroke* 39:929. PMID 18239164 | Meta-epidemiologia: 13 metanálises, 15.635 animais | Efeito do cegamento e da comorbidade sobre o tamanho de efeito; não trata da variabilidade dos controles |
| Howells DW et al. 2010, *JCBFM* 30:1412. PMID 20485296 | Revisão narrativa dos modelos de isquemia focal | Contexto sobre os determinantes do desfecho; não é sistemática |
| Dirnagl U 2006, *JCBFM* 26:1465. PMID 16525413 | Revisão narrativa sobre qualidade e poder estatístico | Contexto |
| Li Y et al. 2023, *Sci Rep* 13:10247. PMID 37353569 | RS/MA Koizumi vs Zea Longa (infarto, sobrevida, FSC) | Compara médias entre técnicas; não analisa variabilidade nem tamanho amostral |
| Mendes P et al. 2026, *Curr Issues Mol Biol* 48:632. PMID 42353636 (PROSPERO CRD420251140869) | RS de tMCAO por filamento em ratos, 125 estudos, até março de 2025 | Síntese narrativa da heterogeneidade metodológica; sem metanálise de variabilidade |
| Ingberg E et al. 2018, *BMC Neurosci* 19:24. PMID 29673328 | Experimento com 80 ratas: laser Doppler e 45 vs 60 min | Resultado inconclusivo por variabilidade e mortalidade altas. Exemplo do problema que o projeto quer resolver |
| SPAN: Morais A et al. 2023, *Stroke* 54:620 (PMID 36601951); Morais A et al. 2024, *Circ Res* 135:575 (PMID 39034919); Jin X et al. 2025, *Stroke* 56:2734 (PMID 40396268) | Ensaio pré-clínico multicêntrico: 421 camundongos controle (2023), 1.789 camundongos (2024), 698 ratos (2025) | Dados primários prospectivos com preditores de infarto e mortalidade. **Pode servir de validação externa** das nossas estimativas (comparar o CV previsto com o observado no SPAN) |
| Llovera G et al. 2015, *Sci Transl Med* (PMID 26246166); Llovera G et al. 2024, *Stroke* 55:2522 (PMID 39315830) | pRCT multicêntrico; padronização de protocolo entre centros | A padronização e o treinamento reduziram a variabilidade do infarto em 40–50%. Mostra que o CV depende do centro e do treinamento, o que justifica reportar intervalos de predição |
| Bath PM et al. 2009, *Int J Stroke* (PMID 19930059) | Proposta de ensaios multicêntricos pré-clínicos | Base conceitual do MultiPART |
| Rewell SS et al. 2017, *PLoS One* 12:e0171688. PMID 28182727 | Cálculo de poder para desfechos crônicos em SHR, um laboratório | Exemplo de cálculo de n a partir de dados de um único centro |
| Zwetsloot PP et al. 2017, *Sci Rep* 7:14218. PMID 29079786 | Grupos controle de modelos de IAM em animais grandes (246 estudos) | Análogo metodológico em outra área; mostra que a abordagem "metanálise de controles" é publicável |

**Buscas negativas:** não encontrei nenhuma calculadora online ou tabela de referência de tamanho amostral para MCAO baseada em metanálise (PubMed: 0 registros para calculadora/ferramenta web + tamanho amostral + AVC pré-clínico). Também não encontrei nenhuma meta-pesquisa de variabilidade em controles publicada depois de Usui 2021.

---

## 4. Contagem de registros por ano

Arquivo completo: `reports/00_record_counts_by_year.csv` (strings exatas em `data/raw/search_results/00_count_queries_2026-11-12.json`).

| Variante | Descrição | Total sem restrição de ano |
|---|---|---|
| pm_A | String do brief, sem tags de campo | 8.093 |
| pm_B | Termos em [tiab] + MeSH de espécie | 8.069 |
| **pm_C** | **pm_B sem revisões, comentários e editoriais (variante de referência)** | **7.989** |
| pm_F | Só modelo + espécie, **sem o bloco de desfecho** | 18.689 |
| epmc_D | Europe PMC, TITLE_ABS, todas as fontes | 8.074 |
| epmc_E | Europe PMC, só registros fora do MEDLINE (sobretudo preprints) | 309 |

pm_C por ano (registros): 2000: 111 · 2005: 170 · 2010: 255 · 2015: 360 · 2020: 403 · 2021: 481 · 2022: 447 · 2023: 440 · 2024: 489 · 2025: 551 · 2026 (parcial, até 12/11): 574.

| Período (consulta de intervalo, registros únicos) | pm_C | pm_F |
|---|---|---|
| 2000–2025 | 6.927 | 16.096 |
| 2015–2025 | 4.108 | 9.360 |
| 2020–2025 | 2.473 | — |

*As contagens anuais não somam esses totais: um artigo com data eletrônica e impressa em anos diferentes aparece nos dois anos.*

**Leitura:** a produção cresceu cerca de 5 vezes desde 2000. O Europe PMC acrescenta poucos registros únicos além do PubMed (309, sobretudo preprints a partir de 2020). A diferença entre pm_C e pm_F é o ponto crítico de sensibilidade. Muitos estudos de MCAO informam o volume de infarto só nos resultados, não no resumo. Exigir o termo de desfecho no título/resumo provavelmente perde estudos elegíveis.

---

## 5. Proposta de estratégia de amostragem

### 5.1 Premissas de rendimento (explícitas, a substituir pelo piloto)

- **Grupos controle por estudo:** 1,45 (Ström 2013: 502/346) a 1,69 (Usui 2021: 1.318/778). Esses valores são publicados.
- **Fração de registros com grupo controle extraível** (média e dispersão e n): 40%, 55% ou 70%. **Esses valores são premissas, não dados.** Para referência, Ström e Ingberg incluíram 24% e 16% dos artigos avaliados, mas partiram de buscas muito mais amplas (qualquer "stroke" ou "cerebral ischemia", sem termo de desfecho). Com a nossa string, que já exige termo de infarto, a fração deve ser maior, mas isso precisa ser medido.

### 5.2 Cenários (`reports/00_sampling_scenarios.csv`)

| Estratégia | Registros a triar | Grupos controle esperados | Avaliação |
|---|---|---|---|
| (a) Censo 2000–2025 | 6.927 | ~4.000–8.200 | Inviável para extração com dupla checagem; ultrapassa muito a meta |
| (b1) Janela 2015–2025 | 4.108 | ~2.400–4.900 | Acima da meta; perde a comparação com os períodos de Ström e Ingberg |
| (b2) Janela 2020–2025 | 2.473 | ~1.400–2.900 | Viável, mas elimina a análise temporal prevista na Fase 6 |
| **(c) Amostra estratificada, N = 1.500** | 1.500 | ~870–1.800 | **Dentro da meta** |
| **(c) Amostra estratificada, N = 2.000** | 2.000 | ~1.150–2.350 | **Dentro da meta, com margem** |

### 5.3 Recomendação: opção (c)

- **Universo:** pm_C, 2000–2025 (anos completos). 2026 entra só se a data de corte da busca da Fase 2 for definida (por exemplo, 31/12/2026).
- **Desenho:** amostra aleatória estratificada por ano de publicação, alocação proporcional (≈ 29% de cada ano com N = 2.000, mínimo de 30 por ano; cada registro atribuído a um único ano, o da data de publicação principal do PubMed), semente fixa registrada no script. A alocação proporcional já dá peso maior aos anos recentes (cerca de 60% da amostra vem de 2015 em diante), o que é o que interessa para a calculadora, sem perder a série histórica.
- **Tamanho:** começar com N = 2.000. Se o piloto mostrar elegibilidade ≥ 65%, reduzir para cerca de 1.500.
- **Piloto antes do protocolo final:** 150 registros aleatórios de pm_C, triados até o texto completo, para medir (i) a fração elegível, (ii) os grupos por estudo, (iii) a proporção com SD/SEM ambíguo e (iv) a proporção com valores só em figura.
- **Sensibilidade da string:** sortear também 100 registros de pm_F que não estão em pm_C e verificar quantos seriam elegíveis. Se forem muitos, a Fase 1 deve redefinir o universo (por exemplo, amostrar de pm_F). Isso se soma ao teste com os 20 estudos sabidamente elegíveis previsto na Fase 2.

**Por que não (b):** a janela recente sozinha impede a análise de tendência da variabilidade e da qualidade de relato e não permite comparar com os períodos de Ström/Ingberg (≤ 2011–2012). **Por que não (a):** o volume é 4 a 5 vezes maior que a meta, sem ganho proporcional de precisão para os estratos principais.

---

## 6. Justificativa da lacuna (rascunho)

> Três meta-pesquisas já quantificaram a variabilidade do volume de infarto em grupos controle de modelos de oclusão da artéria cerebral média. Ström et al. (2013) analisaram 502 grupos controle de ratos e Ingberg et al. (2016) analisaram 500 grupos de camundongos. Os dois estudos usaram dados publicados até 2011–2012 e regressão linear do coeficiente de variação bruto, e mostraram que linhagem, método de oclusão e tipo de filamento modificam a variabilidade e a mortalidade. Usui et al. (2021) reanalisaram 1.318 grupos controle de ratos da base CAMARADES com modelos multinível do log do CV. O foco desse trabalho foi a heterogeneização do desenho experimental, e não o planejamento de tamanho amostral. Nenhum desses trabalhos fornece intervalos de predição, tabelas de tamanho amostral ou uma ferramenta que permita ao pesquisador obter a variabilidade esperada para a sua combinação de espécie, linhagem, método e desfecho. Na prática, os cálculos de n continuam apoiados em um estudo prévio ou em dados do próprio laboratório. A mortalidade, por sua vez, foi reportada em apenas 16% dos grupos controle de camundongos (80 de 500), e o atrito raramente é explicado (Holman et al., 2016). O presente estudo atualiza e amplia essa base: inclui ratos e camundongos no mesmo protocolo pré-registrado, cobre 2000–2025, separa as análises por unidade de medida e sinaliza separadamente os valores digitalizados e as dispersões convertidas ou ambíguas. Também estima, com metanálise multinível, o volume esperado, o log SD, o log CV e intervalos de predição de 95% por estrato de modelo, e examina se a falta de relato de mortalidade e exclusões se associa a menor variabilidade aparente. Os resultados são traduzidos em tabelas de tamanho amostral com ajuste para perdas esperadas e em uma calculadora online aberta e versionada, que pode ser validada contra dados multicêntricos prospectivos como os do SPAN.

---

## 7. Problemas encontrados e decisões pendentes

| # | Problema | Impacto | Proposta |
|---|---|---|---|
| 1 | **Git, R e Python não estão instalados** | Sem controle de versão; as Fases 2–6 (deduplicação, metafor, renv) dependem de R | Instalar via `winget` (Git.Git e RProject.R; Python opcional). **Preciso da sua autorização** para instalar software |
| 2 | O bloco de desfecho em [tiab] corta cerca de 57% dos registros | Possível perda de estudos elegíveis | Piloto de sensibilidade com pm_F (seção 5.3) + teste com os seus 20 estudos conhecidos |
| 3 | Concorrentes diretos (Ström, Ingberg, Usui) | Revisores vão cobrar a diferenciação | Diferenciação explícita na seção 6; considerar convidar ou citar os grupos de Linköping/CAMARADES |
| 4 | Mortalidade pouco reportada (16% dos grupos em Ingberg 2016) | O desfecho secundário de mortalidade terá poucos dados em alguns estratos | Tratar "mortalidade não reportada" como variável (análise de viés de atrito) e não como dado faltante a imputar |
| 5 | 2026 é ano parcial | A tendência temporal do último ano fica distorcida | Data de corte fixa na Fase 2 |
| 6 | Limite de 3 requisições/s da NCBI (estourado uma vez durante buscas paralelas) | Lentidão nas buscas grandes da Fase 2 | Opcional: chave de API gratuita da NCBI, criada por você e guardada fora do repositório |
| 7 | Período dos dados de Usui 2021 não verificado no texto | Comparação temporal imprecisa | Conferir o S3 Fig e o material suplementar na Fase 1 |

---

## 8. Arquivos gerados nesta fase

- `README.md`, `.gitignore` (PDFs excluídos do versionamento)
- `analysis/00_pubmed_counts_by_year.ps1`, `analysis/00_prior_reviews_search.ps1`, `analysis/00_sampling_scenarios.ps1`
- `reports/00_gap_analysis.md` (este arquivo), `reports/00_record_counts_by_year.csv`, `reports/00_sampling_scenarios.csv`
- `data/raw/search_results/`: resultados brutos e strings de busca com data

**Próximo passo, após a sua aprovação:** Fase 1 (protocolo PRISMA-P, com o piloto de 150 registros para calibrar N).
