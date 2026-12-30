# Piloto, etapa 1: triagem por título e resumo

**Data:** 2026-11-12 · **Status:** concluída. Aguarda a rotulagem do PI e a decisão sobre a etapa de texto completo.

## Amostra
- 250 registros sorteados com semente 20261112 (`analysis/01_pilot_sample.R`):
  - **Universo A** (string principal, com o bloco de desfecho): 150 de 6.927.
  - **Universo F−A** (registros que só aparecem sem o bloco de desfecho): 100 de 9.169.
- Fonte: PubMed, formato MEDLINE (`data/raw/search_results/01_pilot_sample_2026-11-12.nbib`).
- 1 registro sem resumo.

## Método
- Skill sr-screener v1.0.0.
- Protocolo de triagem v1.0, confirmado pelo PI em 2026-11-12, enviado sem alteração aos revisores.
- Dois revisores independentes e cegos entre si:
  - A: perfil de pesquisador experimental em AVC;
  - B: perfil de metodologista.
- Ambos rodaram em Claude Sonnet 5.5, em 7 lotes (14 chamadas).
- Adjudicador previsto para divergências; não foi acionado porque não houve divergência.
- Rechecagem obrigatória das exclusões conjuntas por um revisor sênior (1 chamada).

## Resultados

| | Universo A (n = 150) | Universo F−A (n = 100) | Total (n = 250) |
|---|---|---|---|
| Incluir | 145 | 94 | 239 |
| Incerto | 2 | 4 | 6 |
| Excluir | 3 | 2 | 5 |
| **Seguem para texto completo** | **147 (98%)** | **98 (98%)** | **245 (98%)** |

**Motivos das exclusões:**
- E3 (endotelina-1): 2 registros.
- E3 (fototrombose): 2 registros.
- E1 (nota de retratação): 1 registro.

A rechecagem sênior manteve as 5 exclusões.

**Concordância A × B (avança vs exclui):**
- 250 de 250 registros concordantes; kappa = 1,00; PABAK = 1,00.
- O kappa é pouco informativo aqui, porque 98% dos registros avançaram.

## Leitura
1. **Título e resumo não separam os elegíveis.** Quase todos os registros das duas strings são estudos experimentais de MCAO em ratos ou camundongos. O que decide a elegibilidade (volume de infarto do controle com dispersão e n) só aparece no texto completo. Isso vale para o universo F−A também: 98% avançam. Então a pergunta "o bloco de desfecho perde estudos elegíveis?" só será respondida no texto completo.
2. **Consequência para a busca completa:** a triagem por título e resumo vai custar pouco e excluir pouco. O custo real do projeto está na leitura do texto completo e na extração.
3. **Os 6 incertos:**
   - neonatos P7 sem modelo definido;
   - artigos metodológicos (software de TTC, coloração de IgG, harmonização de escore neurológico);
   - um registro com desfecho muscular.

## Pendências
- **Rotulagem do PI** em `data/processed/pilot_labels_PI_TO_FILL.csv`. A skill exige comparar as decisões automáticas com os rótulos humanos antes da triagem completa. Pelas regras da skill, a triagem completa não é liberada se algum registro que o PI incluiu tiver sido excluído pelos revisores automáticos.
- **Etapa de texto completo do piloto:** é ela que fornece as estimativas que o piloto precisa medir:
  - fração elegível;
  - grupos controle por estudo;
  - proporção de dispersões ambíguas (SD ou SEM);
  - proporção de valores só em figura;
  - proporção de estudos que relatam mortalidade.
- **Textos completos disponíveis:** 99 dos 250 registros têm texto aberto no Europe PMC.

## Arquivos
- `data/processed/sr_pilot/Screening_TA_pilot/`:
  - log completo em CSV;
  - arquivos RIS por decisão;
  - contagens PRISMA;
  - rascunho do texto de métodos.
- `data/processed/sr_pilot/results_ta_pilot/`: decisões brutas de cada revisor (15 arquivos).
