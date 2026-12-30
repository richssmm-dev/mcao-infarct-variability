# Fase 3: triagem por título e resumo (amostra de 2.000)

**Concluída em:** 2026-11-24 · **Status:** aguardando aprovação do PI.

Ferramenta: skill sr-screener 1.0.0, com o protocolo de triagem v1.0 (`protocol/screening/screening_protocol.md`) enviado sem alteração aos revisores.

Saídas:
- `data/processed/screening_ta.csv` (decisão final por registro);
- `data/processed/sr_main/Screening_TA/` (log, arquivos RIS por decisão, contagens PRISMA, rascunho de métodos);
- `data/processed/fulltext_needed.csv`.

## Resultado

| | Registros |
|---|---|
| Triados | 2.000 |
| **Incluídos** | **1.783** |
| **Incertos** (seguem para o texto completo) | **86** |
| **Excluídos** | **131** |
| E1, tipo de publicação (errata, capítulo, congresso, revisão) | 45 |
| E2, não é rato ou camundongo in vivo | 36 |
| E3, modelo não é MCAO | 32 |
| E6, sem desfecho no cérebro | 18 |
| **Textos completos necessários** | **1.869** |
| Em acesso aberto no Europe PMC | 391 |
| A obter pelo PI | 1.478 |

## Controle de qualidade
- **Concordância A × B (avança × exclui):** observada 0,992; kappa 0,935; PABAK 0,984. Houve 16 divergências, todas resolvidas pelo adjudicador.
- **Rechecagem obrigatória:** 130 exclusões (amostra de exclusões conjuntas mais casos "near-miss") foram rechecadas por um revisor sênior, que não reverteu nenhuma.
- **Modelos:**
  - revisores A e B: Claude Sonnet 5.5, exceto o revisor A dos lotes b007 e b024, que rodou em Claude Haiku 5.5 (economia de uso, por instrução do PI em 2026-11-22);
  - adjudicação e rechecagem: sempre Sonnet;
  - registro de quem rodou cada tarefa: `data/processed/sr_main/model_log.csv`.
- **Sem piloto humano** (decisão do PI em 2026-11-20, registrada em `data/processed/sr_main/pilot_override.json`, que entra no texto de métodos). Os dois revisores são do mesmo fornecedor de modelo, então seus erros podem ser correlacionados. **Recomendação:** antes do relato final, o PI confere as 131 exclusões e uma amostra de 10% das inclusões.

## Questões para a Fase 4
1. **Textos completos.** São 1.478 artigos que não estão em acesso aberto. Opções:
   - (a) o PI obtém os PDFs pelo acesso institucional (Periódicos CAPES) e os coloca em `data/raw/pdfs/`;
   - (b) o Unpaywall pode achar mais versões abertas, mas exige um e-mail de contato nas consultas. Só uso o seu com autorização.
2. **Custo da leitura do texto completo.** Revisão dupla de 1.869 artigos, mais a extração dupla, é a etapa mais cara do projeto. Proposta para economizar sem perder rigor:
   - cada artigo é lido uma única vez, por um revisor Sonnet que faz a elegibilidade e a extração no mesmo passo;
   - um segundo revisor independente refaz 20% dos artigos, sorteados, e todas as exclusões;
   - o PI confere 20% dos grupos extraídos, como pede o brief.
