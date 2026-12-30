# Piloto, etapa 2: texto completo e parâmetros de rendimento

**Data:** 2026-11-13 · **Status:** concluída. Aguarda as decisões do PI (seção 6) antes de fechar o protocolo.

Etapa anterior: `reports/01_pilot_TA_screening.md`. Dados brutos: `reports/01_pilot_yield.csv` e `reports/01_pilot_extraction_agreement.csv`. Scripts: `analysis/02_fetch_oa_fulltext.py` e `analysis/03_pilot_yield.py`.

## 1. Textos completos obtidos

| | Universo A | Universo F−A | Total |
|---|---|---|---|
| Seguiram para texto completo | 147 | 98 | 245 |
| Com texto aberto obtido via Europe PMC (XML) | **32** | **28** | **60** |
| No Europe PMC, mas fora do subconjunto aberto (a API devolve erro) | 19 | 15 | 34 |
| Sem texto no Europe PMC | 96 | 55 | 151 |

O XML foi convertido em texto, preservando seções, tabelas (linha a linha) e legendas de figura. As imagens das figuras não estão disponíveis.

> **Limitação principal:** as estimativas vêm só dos 60 artigos de acesso aberto, que podem diferir dos demais (periódico, país, ano). Os intervalos de confiança são largos.

## 2. Triagem do texto completo (skill sr-screener, protocolo `protocol/screening/ft_screening_protocol.md`)

- Dois revisores independentes, cegos entre si (Claude Sonnet 5.5), com adjudicador previsto para divergências.
- Os 120 prompts são da skill, sem alteração: verifiquei que todos trazem o mesmo protocolo (um único hash).
- Cada agente processou 6 artigos em sequência, cada um com seu próprio prompt.
- Concordância incluir × não incluir: 60/60, kappa = 1,00. Não houve divergência, então o adjudicador não foi acionado.

| | Universo A (n = 32) | Universo F−A (n = 28) |
|---|---|---|
| **Elegíveis** | **29 (91%; IC95% 76–97%)** | **16 (57%; IC95% 39–73%)** |
| Incertos (dados só em material suplementar não recebido) | 1 | 1 |
| Excluídos | 2 | 11 |

**Motivos de exclusão:**
- Universo A: E3, fototrombose rotulada como "dMCAo" no resumo (1); E6, n dos animais não informado (1).
- Universo F−A: E5, sem volume de infarto (10: só escore neurológico, histologia qualitativa, Evans blue, proteômica ou imagens representativas); E1, reanálise de dados públicos (1).

## 3. Extração-piloto (dupla, independente) nos 45 elegíveis

O roteiro está em `protocol/screening/pilot_extraction_prompt.md`. Dois extratores (X e Y) trabalharam em lotes de 5 artigos. Sete lotes pararam no limite de uso da API e foram retomados depois. Nenhum dado se perdeu.

| Parâmetro | Estimativa | IC95% |
|---|---|---|
| **Grupos controle elegíveis por estudo** | **1,44** (mediana 1; 1 a 4) | 1,24–1,65 |
| Dispersão SEM | 45% dos grupos | 37–54% |
| Dispersão SD | 42% | 33–50% |
| Dispersão sem rótulo (SD ou SEM ambíguo) | 3% | 1–8% |
| IIQ, pontos individuais ou amplitude | 10% | — |
| **Valor do controle só em figura (exige digitalização)** | **72%** | 64–79% |
| n não exato (faixa, derivável ou ausente) | 18% | 13–26% |
| Unidade mm³ | 17% | 11–24% |
| Unidade % do hemisfério | 23% | 17–31% |
| Unidade % do cérebro | 22% | 16–30% |
| **Unidade "outra", quase sempre "%" sem denominador especificado** | **35%** | 28–44% |
| **Estudos que relatam mortalidade** | **22%** | 13–36% |
| Estudos que relatam exclusões | 7% | 2–19% |

As proporções por grupo somam as duas extrações (130 linhas), então cada grupo entra duas vezes.

**Concordância entre os extratores (nível do artigo):**

| Item | Concordância |
|---|---|
| Número de grupos | 40/45 (89%) |
| Relato de mortalidade | 45/45 (100%) |
| Relato de exclusões | 43/45 (96%) |
| Tipo de dispersão (1º grupo) | 42/44 (95%) |
| Unidade (1º grupo) | 40/44 (91%) |
| Origem do valor (1º grupo) | 44/44 (100%) |
| Espécie (1º grupo) | 44/44 (100%) |
| Método de oclusão (1º grupo) | 42/44 (95%) |

As divergências na contagem de grupos vêm de casos que o roteiro não previa, como medidas repetidas no mesmo animal (RM nos dias 2, 4, 6 e 16) e dois controles (sem tratamento e vetor vazio) plotados juntos.

## 4. O que muda no desenho

1. **O bloco de desfecho deve sair da string.**
   - Fração elegível no universo F (16.096 registros, sem o bloco): 72%.
   - Cerca de **45% dos estudos elegíveis** só aparecem sem o bloco.
   - Esses estudos (em geral mecanísticos, com o infarto como desfecho secundário) podem ter variabilidade diferente. Excluí-los enviesaria a amostra.
   - O custo extra é pequeno: amostrar de F exige cerca de 27% mais registros para o mesmo número de grupos.

2. **Tamanho da amostra (amostrando de F, estratificado por ano):**

   | Meta de grupos controle | Registros a sortear |
   |---|---|
   | 800 | ~780 |
   | 1.500 | ~1.460 |
   | 2.000 | ~1.940 |

   Esses números assumem 72% de elegibilidade e 1,44 grupo por estudo, ambos medidos em artigos de acesso aberto. Recomendo sortear 2.000 registros, o que deve render perto de 2.000 grupos, com margem para a incerteza.

3. **A digitalização é o maior volume de trabalho:** 72% dos grupos controle só têm o valor em figura. Em 2.000 grupos, são cerca de 1.400 digitalizações. A análise de sensibilidade "excluindo digitalizados" vai trabalhar com cerca de 28% dos dados. A Fase 4 precisa de um fluxo de digitalização com conferência.

4. **Unidade "%" sem denominador (35% dos grupos):** não cabe nas categorias do protocolo (item 12.1).

5. **A ambiguidade SD/SEM é rara (3%)**, mas SEM é a dispersão mais usada (45%). A conversão SEM → SD vai valer para quase metade dos dados.

6. **Mortalidade:** só 22% dos estudos a relatam, e exclusões só 7%. Os desfechos secundários vão ter poucos dados. A análise de viés de atrito (item 12.9 do protocolo) continua possível, porque "não relata" é a categoria majoritária.

7. **Regras de contagem de grupos a acrescentar ao protocolo (item 10.1):**
   - medidas repetidas nos mesmos animais contam como um único grupo, no momento mais próximo de 24 h (os demais momentos só como dado secundário);
   - controle "vetor vazio" ou "shRNA não alvo" conta como controle elegível;
   - modelo FeCl₃ distal conta como oclusão distal da ACM.

## 5. Limitações do piloto

- Só 60 textos completos, todos de acesso aberto.
- Todas as decisões são de modelos de linguagem. A concordância de 100% entre os revisores na triagem pode refletir erros correlacionados, já que é o mesmo modelo com prompts diferentes. **A comparação com os rótulos do PI continua pendente e é obrigatória.**
- Não houve conferência humana da triagem do texto completo nem da extração. Antes da Fase 4, proponho uma amostra de 10 artigos para o PI conferir.

## 6. Decisões para o PI

1. Tirar o bloco de desfecho e amostrar do universo F (16.096 registros, 2000–2025)?
2. N = 2.000 registros?
3. Unidade "%" sem denominador:
   - (a) categoria própria, analisada à parte; ou
   - (b) agrupada com "% do hemisfério" só em análise de sensibilidade.
4. Aprovar as regras de contagem de grupos da seção 4.7?
5. Rotulagem do piloto pelo PI (`data/processed/pilot_labels_PI_TO_FILL.csv`) e conferência de 10 artigos do texto completo.
