# Estratégias de busca

*Versão 0.2, 2026-11-13. O bloco de desfecho (#3) foi retirado por decisão do PI depois do piloto: ele deixava de fora cerca de 45% dos estudos elegíveis (`reports/01_pilot_fulltext_yield.md`). A versão final depende ainda do teste de sensibilidade com os 20 estudos sabidamente elegíveis indicados pelo PI.*

As strings de busca ficam em inglês, como são digitadas nas bases.

**Limites para todas as bases:**
- Anos de publicação de 2000 a 2025 (data de corte 31/12/2025, aprovada pelo PI em 2026-11-13).
- Sem restrição de idioma.
- Revisões, comentários e editoriais são removidos por filtro quando a base permite. Os demais registros que não forem estudos primários são excluídos na triagem.

## Blocos de conceitos

| Bloco | Significado |
|---|---|
| #1 Modelo | MCAO / isquemia cerebral focal |
| #2 Espécie | Rato, camundongo, roedor |
| ~~#3 Desfecho~~ | Retirado na v0.2 (mantido abaixo só para registro) |
| #4 Filtro de tipo de publicação | Remove revisões, comentários e editoriais |

Estratégia principal (v0.2) = #1 AND #2 NOT #4.
Estratégia principal anterior (v0.1, universo A do piloto) = #1 AND #2 AND #3 NOT #4.

---

## 1. PubMed (executada via E-utilities)

```
#1 ("middle cerebral artery occlusion"[tiab] OR MCAO[tiab] OR tMCAO[tiab] OR pMCAO[tiab]
    OR "focal cerebral ischemia"[tiab] OR "focal cerebral ischaemia"[tiab]
    OR "intraluminal filament"[tiab] OR "intraluminal suture"[tiab])
#2 (rat[tiab] OR rats[tiab] OR mouse[tiab] OR mice[tiab] OR rodent*[tiab]
    OR Rats[mh] OR Mice[mh] OR Rodentia[mh])
#3 ("infarct volume"[tiab] OR "infarct size"[tiab] OR "lesion volume"[tiab]
    OR "infarct area"[tiab] OR TTC[tiab] OR triphenyltetrazolium[tiab])
#4 (review[pt] OR systematic review[pt] OR meta-analysis[pt] OR comment[pt] OR editorial[pt])

Principal (v0.2): #1 AND #2 NOT #4 AND 2000:2025[dp]          -> 16.096 registros (2026-11-12 e 2026-11-17)
v0.1:             #1 AND #2 AND #3 NOT #4 AND 2000:2025[dp]   -> 6.927 registros (2026-11-12)
```

A busca final (2026-11-17) foi baixada em 4 faixas de anos, porque a API entrega no máximo 10.000 registros por busca (`analysis/10_search_pubmed.R`).

**Acréscimos candidatos, a testar antes de congelar a estratégia** (cada um só fica se trouxer registros elegíveis novos):
- MeSH do modelo: `"Infarction, Middle Cerebral Artery"[mh]`. Esse descritor também cobre AVC humano, então depende do bloco #2 para ter especificidade.
- Outros termos de modelo:
  - `"MCA occlusion"[tiab]`;
  - `"MCAo"`, que já está coberto, porque o PubMed não diferencia maiúsculas;
  - `"distal MCA"[tiab]`, `"embolic stroke"[tiab]`, `"thromboembolic"[tiab]`, `"experimental stroke"[tiab]`;
  - `"ischemic stroke"[tiab] AND (rat OR mouse)`.

## 2. Europe PMC (API REST)

```
(TITLE_ABS:("middle cerebral artery occlusion" OR MCAO OR tMCAO OR pMCAO OR "focal cerebral ischemia"
            OR "focal cerebral ischaemia" OR "intraluminal filament" OR "intraluminal suture"))
AND (TITLE_ABS:(rat OR rats OR mouse OR mice OR rodent*))
AND PUB_YEAR:[2000 TO 2025]
AND NOT PUB_TYPE:"review"
```

- Busca final (2026-11-17): 15.883 registros (`analysis/11_search_europepmc.R`).
- Os registros também indexados no MEDLINE são removidos na deduplicação.
- Os preprints ficam separados (protocolo, item 5.1, critério 5).

## 3. Embase (interface Elsevier; executada pelo PI)

*Os termos Emtree abaixo precisam ser conferidos no navegador do Emtree antes da busca: eles não foram validados no tesauro atual.*

*Atualização de 2026-11-20: a primeira execução com `'brain ischemia'/exp` trouxe sobretudo isquemia global e outros modelos (só 1% dos registros exclusivos do Embase citava o modelo no título/resumo). Use a versão restrita, sem esse termo (linha #1 abaixo, sem `OR 'brain ischemia'/exp`), e exporte todos os lotes de 10.000. Antes:* *Sem o bloco de desfecho, `'brain ischemia'/exp` pode trazer muitos registros de isquemia global. Se o número de resultados passar muito dos ~16 mil do PubMed, restrinja o #1 a `'middle cerebral artery occlusion'/exp` mais os termos livres, e anote a mudança no arquivo de histórico.*

```
#1 'middle cerebral artery occlusion'/exp
   OR ('middle cerebral artery occlusion' OR mcao OR tmcao OR pmcao OR 'focal cerebral ischemia'
       OR 'focal cerebral ischaemia' OR 'intraluminal filament' OR 'intraluminal suture'):ti,ab
#2 'rat'/exp OR 'mouse'/exp OR 'rodent'/exp OR (rat OR rats OR mouse OR mice OR rodent*):ti,ab
#3 #1 AND #2
#4 #3 AND [2000-2025]/py
#5 #4 NOT ([review]/lim OR [conference abstract]/lim OR [editorial]/lim OR [letter]/lim OR [note]/lim)
```

- **Exportação:** RIS, todos os campos, incluindo o resumo e o número de acesso do Embase.
- **Arquivo:** `data/raw/search_results/embase_AAAA-MM-DD.ris`.

## 4. Web of Science Core Collection (executada pelo PI)

```
#1 TS=("middle cerebral artery occlusion" OR MCAO OR tMCAO OR pMCAO OR "focal cerebral ischemia"
       OR "focal cerebral ischaemia" OR "intraluminal filament" OR "intraluminal suture")
#2 TS=(rat OR rats OR mouse OR mice OR rodent*)
#3 #1 AND #2
Refine: Publication Years 2000–2025; Document Types = Article (excluir Review, Meeting Abstract, Editorial)
```

- **Exportação:** "Full Record", em RIS ou "tab-delimited", em lotes de 1.000.
- **Arquivos:** `data/raw/search_results/wos_AAAA-MM-DD_<lote>.ris` (ou `.txt`, se for tab-delimited).

## 5. Scopus (executada pelo PI)

```
TITLE-ABS-KEY("middle cerebral artery occlusion" OR mcao OR tmcao OR pmcao OR "focal cerebral ischemia"
              OR "focal cerebral ischaemia" OR "intraluminal filament" OR "intraluminal suture")
AND TITLE-ABS-KEY(rat OR rats OR mouse OR mice OR rodent*)
AND PUBYEAR > 1999 AND PUBYEAR < 2026
AND (LIMIT-TO(DOCTYPE, "ar"))
```

- **Exportação:** RIS ou CSV, com "Citation information" e "Abstract & keywords". Use lotes de até 2.000 se o limite de exportação exigir.
- **Arquivos:** `data/raw/search_results/scopus_AAAA-MM-DD_<lote>.ris` (ou `.csv`).

## 6. Instruções para as exportações do PI

1. Se possível, rode as estratégias no mesmo dia e anote a data e o número exato de resultados que a interface mostra.
2. Copie o histórico final da busca (com as linhas numeradas e os números de resultados) para um arquivo de texto ao lado da exportação: `<base>_<data>_history.txt`.
3. Coloque os arquivos em `data/raw/search_results/`, com os nomes indicados acima. Não edite os arquivos: a deduplicação é feita por código (`analysis/12_deduplicate.R`).

## 7. Teste de sensibilidade

- **Entrada:** 20 estudos sabidamente elegíveis (PMID ou DOI), indicados pelo PI, em `protocol/known_eligible_studies.csv`.
- **Critério:** a estratégia principal no PubMed recupera pelo menos 19 dos 20. Cada estudo não recuperado é examinado para ver qual bloco falhou, e o bloco é revisado.
- **Relatório:** `reports/02_search_sensitivity.md`.
