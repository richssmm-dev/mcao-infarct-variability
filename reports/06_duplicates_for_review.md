# Possíveis publicações duplicadas, para decisão do PI

188 pares candidatos entre os 1059 estudos incluídos. Gerado por `analysis/74_duplicate_review.py`.

A evidência forte não é bibliográfica, é o dado: se dois registros trazem grupos controle com a mesma média, a mesma dispersão e o mesmo n, estão relatando os mesmos animais. Os pares estão ordenados por força de evidência, então os decididos vêm primeiro.

Marque a decisão na coluna `decision` de `data/processed/analysis/possible_duplicates_for_review.csv`: `duplicate` (manter só um) ou `not_duplicate`. Para um par duplicado, diga também qual registro fica.


## 0 decided

**R00106 vs R00149** — already decided 2026-12-24: duplicate, kept R00149

- Ding 2003, *Neurological Research*  
  Synaptic plasticity in thalamic nuclei enhanced by motor skill training in rat with transient middle cerebral artery occlusion.  
- Ding 2004, *Neuroscience*  
  Motor balance and coordination training enhances functional outcome in rat with transient middle cerebral artery occlusion.  
  DOI: 10.1016/j.neuroscience.2003.08.031
- **1 grupo(s) controle idêntico(s)**: mean 45, disp 3, n 6
- grupos: 1 e 1 | semelhança de título: 0.353


## Tier 3 — precisam que você leia os títulos

**R01560 vs R01582** — same author, year and journal

- Li 2022, **  
  Naoluo Xintong Decoction Ameliorates Cerebral Ischemia-Reperfusion Injury by Promoting Angiogenesis through Activating the HIF-1α/VEGF Signaling Pathway in Rats.  
- Li 2022, **  
  Luteolin alleviates inflammation and autophagy of hippocampus induced by cerebral ischemia/reperfusion by activating PPAR gamma in rats.  
  DOI: 10.1186/s12906-022-03652-8
- grupos: 1 e 1 | semelhança de título: 0.1

**R01931 vs R01961** — same author, year and journal

- Li 2025, *Brain Research Bulletin*  
  Suhexiang pills inhibit ischemia stroke via targeting miR-24-3p to promote the activation of Keap1/Nrf2 signaling pathway.  
  DOI: 10.1016/j.brainresbull.2025.111478
- Li 2025, *Brain Research Bulletin*  
  Electroacupuncture improves motor function after ischemic stroke via regulating mitochondrial dynamics.  
  DOI: 10.1016/j.brainresbull.2025.111599
- grupos: 1 e 1 | semelhança de título: 0.053

**R01024 vs R01072** — same author, year and journal

- Zhao 2017, *Neurochemical Research*  
  Treadmill Exercise Promotes Neurogenesis in Ischemic Rat Brains via Caveolin-1/VEGF Signaling Pathways.  
  DOI: 10.1007/s11064-016-2081-z
- Zhao 2017, *Neurochemical Research*  
  Neuroprotective Effects of Lycium barbarum Polysaccharide on Focal Cerebral Ischemic Injury in Mice.  
  DOI: 10.1007/s11064-017-2293-x
- grupos: 3 e 1 | semelhança de título: 0.0

**R01354 vs R01378** — same author, year and journal

- Wang 2021, *Journal of Cerebral Blood Flow & Metabolism*  
  MicroRNA-30a regulates acute cerebral ischemia-induced blood-brain barrier damage through ZnT4/zinc pathway.  
  DOI: 10.1177/0271678X20926787
- Wang 2021, *Journal of Cerebral Blood Flow & Metabolism*  
  Remote ischemic conditioning enhances oxygen supply to ischemic brain tissue in a mouse model of stroke: Role of elevated 2,3-biphosphoglycerate in erythrocytes.  
  DOI: 10.1177/0271678X20952264
- grupos: 1 e 2 | semelhança de título: 0.0


## Tier 4 — evidência fraca, provavelmente coincidência

**R01929 vs R01982** — shares the author-year key only (title overlap 0.26)

- Zhang 2025, *Journal of Physiology and Pharmacology*  
  Naloxone modulates the miR-30a-5p/ follistatin-like 1 axis to attenuate neurological deficits and hippocampal neuronal injury in ischemic stroke.  
  DOI: 10.26402/jpp.2025.3.04
- Zhang 2025, *Journal of Radiation Research and Applied Sciences*  
  Hydrogen sulfide modulates the miR-27a/SLC7A11 axis to inhibit ferroptosis and reduce neuronal damage in ischemic stroke  
  DOI: 10.1016/j.jrras.2025.102035
- grupos: 1 e 2 | semelhança de título: 0.263

**R01931 vs R01951** — shares the author-year key only (title overlap 0.21)

- Li 2025, *Brain Research Bulletin*  
  Suhexiang pills inhibit ischemia stroke via targeting miR-24-3p to promote the activation of Keap1/Nrf2 signaling pathway.  
  DOI: 10.1016/j.brainresbull.2025.111478
- Li 2025, *Biochemical Pharmacology*  
  Activation of the Nrf2/HO-1/GPX4 pathway by cGAMP Mitigates oxidative stress and ferroptosis in ischaemic stroke.  
  DOI: 10.1016/j.bcp.2025.117334
- grupos: 1 e 5 | semelhança de título: 0.211

**R00683 vs R00691** — shares the author-year key only (title overlap 0.18)

- Li 2012, *Biological and Pharmaceutical Bulletin*  
  Osthole attenuates focal inflammatory reaction following permanent middle cerebral artery occlusion in rats.  
- Li 2012, *Brain Research*  
  Protective effects of hydrogen-rich saline in a rat model of permanent focal cerebral ischemia via reducing oxidative stress and inflammatory cytokines.  
  DOI: 10.1016/j.brainres.2012.09.031
- grupos: 1 e 1 | semelhança de título: 0.176

**R01433 vs R01444** — shares the author-year key only (title overlap 0.18)

- Li 2021, *International Immunopharmacology*  
  Astragaloside IV promotes microglia/macrophages M2 polarization and enhances neurogenesis and angiogenesis through PPARγ pathway after cerebral ischemia/reperfusion injury in rats.  
  DOI: 10.1016/j.intimp.2020.107335
- Li 2021, *Experimental Neurology*  
  Lipoxin A4 regulates microglial M1/M2 polarization after cerebral ischemia-reperfusion injury via the Notch signaling pathway.  
  DOI: 10.1016/j.expneurol.2021.113645
- grupos: 1 e 2 | semelhança de título: 0.176

**R01779 vs R01816** — shares the author-year key only (title overlap 0.15)

- Li 2024, *CNS Neuroscience & Therapeutics*  
  Mitochondria-associated endoplasmic reticulum membranes tethering protein VAPB-PTPIP51 protects against ischemic stroke through inhibiting the activation of autophagy.  
- Li 2024, *Heliyon*  
  Electroacupuncture protects against cerebral ischemia-reperfusion injury through mitochondrial dynamics.  
  DOI: 10.1016/j.heliyon.2024.e34986
- grupos: 2 e 1 | semelhança de título: 0.15

**R01242 vs R01275** — shares the author-year key only (title overlap 0.14)

- Wang 2019, *ACS Chemical Neuroscience*  
  Ischemic Postconditioning Recovers Cortex Ascorbic Acid during Ischemia/Reperfusion Monitored with an Online Electrochemical System.  
  DOI: 10.1021/acschemneuro.9b00056
- Wang 2019, *Pharmacology*  
  Pharmacodynamic Effect of Ellagic Acid on Ameliorating Cerebral Ischemia/Reperfusion Injury.  
  DOI: 10.1159/000502401
- grupos: 1 e 1 | semelhança de título: 0.143

**R01441 vs R01515** — shares the author-year key only (title overlap 0.13)

- Zhao 2021, *Laboratory Investigation*  
  DDAH-1, via regulation of ADMA levels, protects against ischemia-induced blood-brain barrier leakage.  
  DOI: 10.1038/s41374-021-00541-5
- Zhao 2021, *Oxidative Medicine and Cellular Longevity*  
  p53 Inhibition Protects against Neuronal Ischemia/Reperfusion Injury by the p53/PRAS40/mTOR Pathway.  
- grupos: 3 e 3 | semelhança de título: 0.133

**R01887 vs R01961** — shares the author-year key only (title overlap 0.13)

- Li 2025, *Acta Pharmacologica Sinica*  
  Aberrant neuronal excitation promotes neuroinflammation in the primary motor cortex of ischemic stroke mice.  
  DOI: 10.1038/s41401-025-01518-6
- Li 2025, *Brain Research Bulletin*  
  Electroacupuncture improves motor function after ischemic stroke via regulating mitochondrial dynamics.  
  DOI: 10.1016/j.brainresbull.2025.111599
- grupos: 3 e 1 | semelhança de título: 0.133

**R01779 vs R01861** — shares the author-year key only (title overlap 0.13)

- Li 2024, *CNS Neuroscience & Therapeutics*  
  Mitochondria-associated endoplasmic reticulum membranes tethering protein VAPB-PTPIP51 protects against ischemic stroke through inhibiting the activation of autophagy.  
- Li 2024, *Chinese Journal of Experimental Traditional Medical Formulae*  
  Rehmanniae Radix Praeparata Improves Neurological Function of Ischemic Stroke Rats by Inhibiting Autophagy and Ferroptosis  
  DOI: 10.13422/j.cnki.syfjx.20231317
- grupos: 2 e 1 | semelhança de título: 0.13

**R01031 vs R01145** — shares the author-year key only (title overlap 0.12)

- Zhang 2017, *Neurochemical Research*  
  L-PGDS Mediates Vagus Nerve Stimulation-Induced Neuroprotection in a Rat Model of Ischemic Stroke by Suppressing the Apoptotic Response.  
  DOI: 10.1007/s11064-016-2121-8
- Zhang 2017, *Journal of Stroke and Cerebrovascular Diseases*  
  2-(2-Benzofuranyl)-2-Imidazoline Mediates Neuroprotection by Regulating the Neurovascular Unit Integrity in a Rat Model of Focal Cerebral Ischemia.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2017.12.041
- grupos: 2 e 2 | semelhança de título: 0.118

**R01187 vs R01200** — shares the author-year key only (title overlap 0.12)

- Zhang 2018, *Current Medical Science*  
  Combination Therapy with LXW7 and Ceria Nanoparticles Protects against Acute Cerebral Ischemia/Reperfusion Injury in Rats.  
  DOI: 10.1007/s11596-018-1858-5
- Zhang 2018, *Journal of Neuroscience*  
  In Vivo Expansion of Regulatory T Cells with IL-2/IL-2 Antibody Complex Protects against Transient Ischemic Stroke.  
  DOI: 10.1523/JNEUROSCI.3411-17.2018
- grupos: 1 e 6 | semelhança de título: 0.118

**R01780 vs R01844** — shares the author-year key only (title overlap 0.12)

- Wang 2024, *Heliyon*  
  Protein inhibitor of activated STAT1 (PIAS1) alleviates cerebral infarction and inflammation after cerebral ischemia in rats.  
  DOI: 10.1016/j.heliyon.2024.e24743
- Wang 2024, *Molecular Medicine*  
  Triolein alleviates ischemic stroke brain injury by regulating autophagy and inflammation through the AKT/mTOR signaling pathway.  
  DOI: 10.1186/s10020-024-00995-5
- grupos: 2 e 2 | semelhança de título: 0.118

**R01887 vs R01900** — shares the author-year key only (title overlap 0.12)

- Li 2025, *Acta Pharmacologica Sinica*  
  Aberrant neuronal excitation promotes neuroinflammation in the primary motor cortex of ischemic stroke mice.  
  DOI: 10.1038/s41401-025-01518-6
- Li 2025, *Phytomedicine*  
  Artemisinin alleviates ischemic stroke injury and promotes neurogenesis through PPARγ-mediated M2 polarization of microglia.  
  DOI: 10.1016/j.phymed.2025.156769
- grupos: 3 e 3 | semelhança de título: 0.118

**R01828 vs R01865** — shares the author-year key only (title overlap 0.11)

- Li 2024, *Journal of Agricultural and Food Chemistry*  
  Poria cocos Extract Alleviates tPA-Induced Hemorrhagic Transformation after Ischemic Stroke through Regulation of Microglia M1/M2 Phenotypes Polarization.  
  DOI: 10.1021/acs.jafc.4c06985
- Li 2024, *Physiological Research*  
  Ginsenoside-MC1 Alleviates Stroke by Modulating AMPK/SIRT1 Pathway in a Rat Model  
  DOI: 10.33549/physiolres.935263
- grupos: 2 e 1 | semelhança de título: 0.111

**R00727 vs R00761** — shares the author-year key only (title overlap 0.10)

- Wang 2013, *Brain Research*  
  L-carnosine inhibits neuronal cell apoptosis through signal transducer and activator of transcription 3 signaling pathway after acute focal cerebral ischemia.  
  DOI: 10.1016/j.brainres.2013.02.032
- Wang 2013, *Neurochemical Research*  
  Oxysophoridine protects against focal cerebral ischemic injury by inhibiting oxidative stress and apoptosis in mice.  
  DOI: 10.1007/s11064-013-1153-6
- grupos: 1 e 1 | semelhança de título: 0.1

**R00747 vs R00760** — shares the author-year key only (title overlap 0.09)

- Yang 2013, *Neurological Research*  
  Neuroprotective effects of the SCR1-3 functional domain of CR1 on acute cerebral ischemia and reperfusion injury in rats.  
  DOI: 10.1179/1743132813Y.0000000238
- Yang 2013, *Carbohydrate Polymers*  
  Therapeutic effect of Ginkgo biloba polysaccharide in rats with focal cerebral ischemia/reperfusion (I/R) injury.  
  DOI: 10.1016/j.carbpol.2013.07.045
- grupos: 1 e 1 | semelhança de título: 0.091

**R01805 vs R01808** — shares the author-year key only (title overlap 0.09)

- Jiang 2024, *Biochemical Pharmacology*  
  ARL13B promotes cell cycle through the sonic hedgehog signaling pathway to alleviate nerve damage during cerebral ischemia/reperfusion in rats.  
- Jiang 2024, *Inflammation*  
  Ferritin Light Chain Alleviates Cerebral Ischemic-Reperfusion Injury-Induced Neuroinflammation via the HIF1α Mediated NF-κB Signaling Pathways.  
  DOI: 10.1007/s10753-024-02110-6
- grupos: 3 e 4 | semelhança de título: 0.091

**R01651 vs R01687** — shares the author-year key only (title overlap 0.09)

- Liu 2023, *European Journal of Pharmacology*  
  Icaritin alleviates cerebral ischemia‒reperfusion injury by regulating NMDA receptors through ERK signaling.  
  DOI: 10.1016/j.ejphar.2023.175492
- Liu 2023, *Neuroscience*  
  Downregulated Phosphoglycerate Kinase 1 Attenuates Cerebral Ischemia-Reperfusion Injury by Reversing Neuroinflammation and Oxidative Stress through the Nuclear Factor Erythroid 2 Related Factor 2/ARE Pathway.  
  DOI: 10.1016/j.neuroscience.2023.05.019
- grupos: 3 e 2 | semelhança de título: 0.087

**R01501 vs R01530** — shares the author-year key only (title overlap 0.08)

- Zhang 2021, *International Journal of Molecular Sciences*  
  14,15-EET Reduced Brain Injury from Cerebral Ischemia and Reperfusion via Suppressing Neuronal Parthanatos.  
  DOI: 10.3390/ijms22189660
- Zhang 2021, *Indian Journal of Pharmaceutical Sciences*  
  Effects of Mecobalamin on Cerebral Ischemia-Reperfusion Injury of Spontaneously Hypertensive Stroke Prone Rats  
- grupos: 2 e 1 | semelhança de título: 0.083

**R01767 vs R01798** — shares the author-year key only (title overlap 0.08)

- Liu 2024, *Journal of Pharmaceutical and Biomedical Analysis*  
  Pharmacodynamics and mechanism of Erigeron breviscapus granules in the treatment of ischemic stroke in mice by regulating sphingolipid metabolism based on metabolomics.  
  DOI: 10.1016/j.jpba.2024.116058
- Liu 2024, *Neuroscience*  
  Moxibustion Promoted Axonal Regeneration and Improved Learning and Memory of Post-stroke Cognitive Impairment by Regulating PI3K/AKt and TACC3.  
  DOI: 10.1016/j.neuroscience.2024.05.027
- grupos: 1 e 2 | semelhança de título: 0.083

**R00981 vs R01022** — shares the author-year key only (title overlap 0.08)

- Jiang 2016, *Neurochemistry International*  
  Auricular vagus nerve stimulation promotes functional recovery and enhances the post-ischemic angiogenic response in an ischemia/reperfusion rat model.  
  DOI: 10.1016/j.neuint.2016.02.009
- Jiang 2016, *Translational Stroke Research*  
  A Post-stroke Therapeutic Regimen with Omega-3 Polyunsaturated Fatty Acids that Promotes White Matter Integrity and Beneficial Microglial Responses after Cerebral Ischemia.  
  DOI: 10.1007/s12975-016-0502-6
- grupos: 2 e 1 | semelhança de título: 0.077

**R01439 vs R01530** — shares the author-year key only (title overlap 0.08)

- Zhang 2021, *Biochemical and Biophysical Research Communications*  
  TMEM59 protects against cerebral ischemic stroke by suppressing pyroptosis and microglial activation.  
  DOI: 10.1016/j.bbrc.2020.09.013
- Zhang 2021, *Indian Journal of Pharmaceutical Sciences*  
  Effects of Mecobalamin on Cerebral Ischemia-Reperfusion Injury of Spontaneously Hypertensive Stroke Prone Rats  
- grupos: 1 e 1 | semelhança de título: 0.077

**R01779 vs R01828** — shares the author-year key only (title overlap 0.07)

- Li 2024, *CNS Neuroscience & Therapeutics*  
  Mitochondria-associated endoplasmic reticulum membranes tethering protein VAPB-PTPIP51 protects against ischemic stroke through inhibiting the activation of autophagy.  
- Li 2024, *Journal of Agricultural and Food Chemistry*  
  Poria cocos Extract Alleviates tPA-Induced Hemorrhagic Transformation after Ischemic Stroke through Regulation of Microglia M1/M2 Phenotypes Polarization.  
  DOI: 10.1021/acs.jafc.4c06985
- grupos: 2 e 2 | semelhança de título: 0.074

**R01439 vs R01501** — shares the author-year key only (title overlap 0.07)

- Zhang 2021, *Biochemical and Biophysical Research Communications*  
  TMEM59 protects against cerebral ischemic stroke by suppressing pyroptosis and microglial activation.  
  DOI: 10.1016/j.bbrc.2020.09.013
- Zhang 2021, *International Journal of Molecular Sciences*  
  14,15-EET Reduced Brain Injury from Cerebral Ischemia and Reperfusion via Suppressing Neuronal Parthanatos.  
  DOI: 10.3390/ijms22189660
- grupos: 1 e 2 | semelhança de título: 0.071

**R01456 vs R01530** — shares the author-year key only (title overlap 0.07)

- Zhang 2021, *Neuroimmunomodulation*  
  PKM2 Aggravates Cerebral Ischemia Reperfusion-Induced Neuroinflammation via TLR4/MyD88/TRAF6 Signaling Pathway.  
  DOI: 10.1159/000509710
- Zhang 2021, *Indian Journal of Pharmaceutical Sciences*  
  Effects of Mecobalamin on Cerebral Ischemia-Reperfusion Injury of Spontaneously Hypertensive Stroke Prone Rats  
- grupos: 1 e 1 | semelhança de título: 0.071

**R01560 vs R01577** — shares the author-year key only (title overlap 0.07)

- Li 2022, **  
  Naoluo Xintong Decoction Ameliorates Cerebral Ischemia-Reperfusion Injury by Promoting Angiogenesis through Activating the HIF-1α/VEGF Signaling Pathway in Rats.  
- Li 2022, *Journal of Neuroinflammation*  
  Intermittent theta-burst stimulation improves motor function by inhibiting neuronal pyroptosis and regulating microglial polarization via TLR4/NFκB/NLRP3 signaling pathway in cerebral ischemic mice.  
  DOI: 10.1186/s12974-022-02501-2
- grupos: 1 e 1 | semelhança de título: 0.071

**R01851 vs R01905** — shares the author-year key only (title overlap 0.07)

- Zhang 2025, *Experimental Neurology*  
  Sodium ferulate attenuates ischaemic stroke by mediating the upregulation of thrombospondin-4 expression and combined treatment with bone marrow mesenchymal stem cells.  
  DOI: 10.1016/j.expneurol.2024.115124
- Zhang 2025, *Journal of Medicinal Chemistry*  
  Design, Synthesis, and Biological Evaluation of 4-(Difluoromethyl)-1H-imidazole-5-carboxylic Acids/4-(3-Cyanophenoxy)pyrimidine-5-carboxylic Acids as P2Y1 Receptor Antagonists for Ischemic Stroke Treatment.  
  DOI: 10.1021/acs.jmedchem.4c03117
- grupos: 1 e 1 | semelhança de título: 0.071

**R00981 vs R00983** — shares the author-year key only (title overlap 0.07)

- Jiang 2016, *Neurochemistry International*  
  Auricular vagus nerve stimulation promotes functional recovery and enhances the post-ischemic angiogenic response in an ischemia/reperfusion rat model.  
  DOI: 10.1016/j.neuint.2016.02.009
- Jiang 2016, *Drug Development Research*  
  Neuroprotective Effects of rhGLP-1 in Diabetic Rats with Cerebral Ischemia/Reperfusion Injury.  
  DOI: 10.1002/ddr.21297
- grupos: 2 e 1 | semelhança de título: 0.067

**R00994 vs R01004** — shares the author-year key only (title overlap 0.07)

- Zhang 2016, *Scientific Reports*  
  Regenerative repair of Pifithrin-α in cerebral ischemia via VEGF dependent manner.  
  DOI: 10.1038/srep26295
- Zhang 2016, *Journal of Cerebral Blood Flow & Metabolism*  
  Augmentation of poly(ADP-ribose) polymerase-dependent neuronal cell death by acidosis.  
  DOI: 10.1177/0271678X16658491
- grupos: 2 e 2 | semelhança de título: 0.067

**R01031 vs R01115** — shares the author-year key only (title overlap 0.07)

- Zhang 2017, *Neurochemical Research*  
  L-PGDS Mediates Vagus Nerve Stimulation-Induced Neuroprotection in a Rat Model of Ischemic Stroke by Suppressing the Apoptotic Response.  
  DOI: 10.1007/s11064-016-2121-8
- Zhang 2017, *Chinese Journal of Natural Medicines*  
  Neuroprotective effects of Yiqihuoxue calm wind capsule on ischemic stroke in rats.  
- grupos: 2 e 1 | semelhança de título: 0.067

**R01147 vs R01187** — shares the author-year key only (title overlap 0.07)

- Zhang 2018, *NeuroMolecular Medicine*  
  Neuroprotective Effect and Mechanism of Action of Tetramethylpyrazine Nitrone for Ischemic Stroke Therapy.  
  DOI: 10.1007/s12017-018-8478-x
- Zhang 2018, *Current Medical Science*  
  Combination Therapy with LXW7 and Ceria Nanoparticles Protects against Acute Cerebral Ischemia/Reperfusion Injury in Rats.  
  DOI: 10.1007/s11596-018-1858-5
- grupos: 2 e 1 | semelhança de título: 0.067

**R01268 vs R01276** — shares the author-year key only (title overlap 0.07)

- Zhang 2019, *Frontiers in Pharmacology*  
  Metabolism of IMM-H004 and Its Pharmacokinetic-Pharmacodynamic Analysis in Cerebral Ischemia/Reperfusion Injured Rats.  
- Zhang 2019, *Journal of Ethnopharmacology*  
  Improvement in mitochondrial function underlies the effects of ANNAO tablets on attenuating cerebral ischemia-reperfusion injuries.  
  DOI: 10.1016/j.jep.2019.112212
- grupos: 1 e 2 | semelhança de título: 0.067

**R01336 vs R01340** — shares the author-year key only (title overlap 0.07)

- Li 2020, *Experimental Cell Research*  
  NLRP10 ablation protects against ischemia/reperfusion-associated brain injury by suppression of neuroinflammation.  
  DOI: 10.1016/j.yexcr.2020.111912
- Li 2020, *Acta Pharmacologica Sinica*  
  Cycloastragenol upregulates SIRT1 expression, attenuates apoptosis and suppresses neuroinflammation after brain ischemia.  
- grupos: 1 e 2 | semelhança de título: 0.067

**R01456 vs R01501** — shares the author-year key only (title overlap 0.07)

- Zhang 2021, *Neuroimmunomodulation*  
  PKM2 Aggravates Cerebral Ischemia Reperfusion-Induced Neuroinflammation via TLR4/MyD88/TRAF6 Signaling Pathway.  
  DOI: 10.1159/000509710
- Zhang 2021, *International Journal of Molecular Sciences*  
  14,15-EET Reduced Brain Injury from Cerebral Ischemia and Reperfusion via Suppressing Neuronal Parthanatos.  
  DOI: 10.3390/ijms22189660
- grupos: 1 e 2 | semelhança de título: 0.067

**R01815 vs R01817** — shares the author-year key only (title overlap 0.07)

- Zhang 2024, *NeuroMolecular Medicine*  
  Activation of GPR30 Ameliorates Cerebral Ischemia-Reperfusion Injury by Suppressing Ferroptosis Through Nrf2/GPX4 Signaling Pathway.  
  DOI: 10.1007/s12017-024-08801-5
- Zhang 2024, *Journal of Stroke and Cerebrovascular Diseases*  
  The effects and significance of Dicyclopentadiene on the expression of Intersectin-1 after cerebral ischemia-reperfusion in rats.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2024.107776
- grupos: 2 e 1 | semelhança de título: 0.067

**R01065 vs R01101** — shares the author-year key only (title overlap 0.06)

- Ma 2017, *Experimental Neurology*  
  TDAG8 activation attenuates cerebral ischaemia-reperfusion injury via Akt signalling in rats.  
  DOI: 10.1016/j.expneurol.2017.03.023
- Ma 2017, *Brain Research*  
  Hyperforin protects against acute cerebral ischemic injury through inhibition of interleukin-17A-mediated microglial activation.  
  DOI: 10.1016/j.brainres.2017.08.023
- grupos: 6 e 2 | semelhança de título: 0.062

**R01147 vs R01200** — shares the author-year key only (title overlap 0.06)

- Zhang 2018, *NeuroMolecular Medicine*  
  Neuroprotective Effect and Mechanism of Action of Tetramethylpyrazine Nitrone for Ischemic Stroke Therapy.  
  DOI: 10.1007/s12017-018-8478-x
- Zhang 2018, *Journal of Neuroscience*  
  In Vivo Expansion of Regulatory T Cells with IL-2/IL-2 Antibody Complex Protects against Transient Ischemic Stroke.  
  DOI: 10.1523/JNEUROSCI.3411-17.2018
- grupos: 2 e 6 | semelhança de título: 0.062

**R01861 vs R01865** — shares the author-year key only (title overlap 0.06)

- Li 2024, *Chinese Journal of Experimental Traditional Medical Formulae*  
  Rehmanniae Radix Praeparata Improves Neurological Function of Ischemic Stroke Rats by Inhibiting Autophagy and Ferroptosis  
  DOI: 10.13422/j.cnki.syfjx.20231317
- Li 2024, *Physiological Research*  
  Ginsenoside-MC1 Alleviates Stroke by Modulating AMPK/SIRT1 Pathway in a Rat Model  
  DOI: 10.33549/physiolres.935263
- grupos: 1 e 1 | semelhança de título: 0.062

**R01172 vs R01200** — shares the author-year key only (title overlap 0.06)

- Zhang 2018, *Journal of Photochemistry & Photobiology, B: Biology*  
  Curcumin attenuates cerebral ischemia injury in Sprague-Dawley rats and PC12 cells by suppressing overactivated autophagy.  
  DOI: 10.1016/j.jphotobiol.2018.05.010
- Zhang 2018, *Journal of Neuroscience*  
  In Vivo Expansion of Regulatory T Cells with IL-2/IL-2 Antibody Complex Protects against Transient Ischemic Stroke.  
  DOI: 10.1523/JNEUROSCI.3411-17.2018
- grupos: 1 e 6 | semelhança de título: 0.059

**R01326 vs R01369** — shares the author-year key only (title overlap 0.06)

- Zhang 2020, *Brain Research Bulletin*  
  Neuroprotective effects of leptin on cerebral ischemia through JAK2/STAT3/PGC-1-mediated mitochondrial function modulation.  
  DOI: 10.1016/j.brainresbull.2020.01.002
- Zhang 2020, *Free Radical Biology and Medicine*  
  Rehmapicroside ameliorates cerebral ischemia-reperfusion injury via attenuating peroxynitrite-mediated mitophagy activation.  
  DOI: 10.1016/j.freeradbiomed.2020.06.034
- grupos: 1 e 1 | semelhança de título: 0.059

**R01436 vs R01511** — shares the author-year key only (title overlap 0.06)

- Cheng 2021, *Journal of Neurochemistry*  
  Effects of ML351 and tissue plasminogen activator combination therapy in a rat model of focal embolic stroke.  
  DOI: 10.1111/jnc.15308
- Cheng 2021, *ACS Applied Materials & Interfaces*  
  pH-Responsive Multifunctional Theranostic Rapamycin-Loaded Nanoparticles for Imaging and Treatment of Acute Ischemic Stroke.  
  DOI: 10.1021/acsami.1c16530
- grupos: 1 e 1 | semelhança de título: 0.059

**R01790 vs R01817** — shares the author-year key only (title overlap 0.06)

- Zhang 2024, *Acupuncture Research (Zhen Ci Yan Jiu)*  
  Electro-scalp acupuncture regulates the expression of CYP27a1/b1, CYP24a and related inflammatory cytokines in ischemic cortex of rats with middle cerebral artery occlusion.  
  DOI: 10.13702/j.1000-0607.20221351
- Zhang 2024, *Journal of Stroke and Cerebrovascular Diseases*  
  The effects and significance of Dicyclopentadiene on the expression of Intersectin-1 after cerebral ischemia-reperfusion in rats.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2024.107776
- grupos: 1 e 1 | semelhança de título: 0.059

**R01800 vs R01865** — shares the author-year key only (title overlap 0.06)

- Li 2024, *Chinese Journal of Integrative Medicine*  
  Neuroprotective Effect and Mechanism of Tanreqing Injection on Ischemic Stroke: Insights from Network Pharmacology and in vivo Experiments.  
  DOI: 10.1007/s11655-024-3910-6
- Li 2024, *Physiological Research*  
  Ginsenoside-MC1 Alleviates Stroke by Modulating AMPK/SIRT1 Pathway in a Rat Model  
  DOI: 10.33549/physiolres.935263
- grupos: 1 e 1 | semelhança de título: 0.059

**R01811 vs R01815** — shares the author-year key only (title overlap 0.06)

- Zhang 2024, *Biomedicine & Pharmacotherapy*  
  AD16 attenuates neuroinflammation induced by cerebral ischemia through down-regulating astrocytes A1 polarization.  
  DOI: 10.1016/j.biopha.2024.117209
- Zhang 2024, *NeuroMolecular Medicine*  
  Activation of GPR30 Ameliorates Cerebral Ischemia-Reperfusion Injury by Suppressing Ferroptosis Through Nrf2/GPX4 Signaling Pathway.  
  DOI: 10.1007/s12017-024-08801-5
- grupos: 1 e 2 | semelhança de título: 0.059

**R01875 vs R01961** — shares the author-year key only (title overlap 0.06)

- Li 2025, *Journal of Ethnopharmacology*  
  Multi-omics approaches reveal the therapeutic mechanism of Naoxintong capsule against ischemic stroke.  
  DOI: 10.1016/j.jep.2025.119435
- Li 2025, *Brain Research Bulletin*  
  Electroacupuncture improves motor function after ischemic stroke via regulating mitochondrial dynamics.  
  DOI: 10.1016/j.brainresbull.2025.111599
- grupos: 1 e 1 | semelhança de título: 0.059

**R01900 vs R01961** — shares the author-year key only (title overlap 0.06)

- Li 2025, *Phytomedicine*  
  Artemisinin alleviates ischemic stroke injury and promotes neurogenesis through PPARγ-mediated M2 polarization of microglia.  
  DOI: 10.1016/j.phymed.2025.156769
- Li 2025, *Brain Research Bulletin*  
  Electroacupuncture improves motor function after ischemic stroke via regulating mitochondrial dynamics.  
  DOI: 10.1016/j.brainresbull.2025.111599
- grupos: 3 e 1 | semelhança de título: 0.059

**R00904 vs R00995** — shares the author-year key only (title overlap 0.06)

- Yu 2016, *Nutritional Neuroscience*  
  Dietary supplementation of GrandFusion(®) mitigates cerebral ischemia-induced neuronal damage and attenuates inflammation.  
  DOI: 10.1179/1476830515Y.0000000021
- Yu 2016, *Journal of Neuroinflammation*  
  Inhibition of myeloperoxidase oxidant production by N-acetyl lysyltyrosylcysteine amide reduces brain damage in a murine model of stroke.  
  DOI: 10.1186/s12974-016-0583-x
- grupos: 1 e 1 | semelhança de título: 0.056

**R01263 vs R01268** — shares the author-year key only (title overlap 0.06)

- Zhang 2019, *FASEB Journal*  
  ZIPK mediates endothelial cell contraction through myosin light chain phosphorylation and is required for ischemic-reperfusion injury.  
  DOI: 10.1096/fj.201802052RRR
- Zhang 2019, *Frontiers in Pharmacology*  
  Metabolism of IMM-H004 and Its Pharmacokinetic-Pharmacodynamic Analysis in Cerebral Ischemia/Reperfusion Injured Rats.  
- grupos: 1 e 1 | semelhança de título: 0.056

**R01875 vs R01887** — shares the author-year key only (title overlap 0.06)

- Li 2025, *Journal of Ethnopharmacology*  
  Multi-omics approaches reveal the therapeutic mechanism of Naoxintong capsule against ischemic stroke.  
  DOI: 10.1016/j.jep.2025.119435
- Li 2025, *Acta Pharmacologica Sinica*  
  Aberrant neuronal excitation promotes neuroinflammation in the primary motor cortex of ischemic stroke mice.  
  DOI: 10.1038/s41401-025-01518-6
- grupos: 1 e 3 | semelhança de título: 0.056

**R01951 vs R01961** — shares the author-year key only (title overlap 0.06)

- Li 2025, *Biochemical Pharmacology*  
  Activation of the Nrf2/HO-1/GPX4 pathway by cGAMP Mitigates oxidative stress and ferroptosis in ischaemic stroke.  
  DOI: 10.1016/j.bcp.2025.117334
- Li 2025, *Brain Research Bulletin*  
  Electroacupuncture improves motor function after ischemic stroke via regulating mitochondrial dynamics.  
  DOI: 10.1016/j.brainresbull.2025.111599
- grupos: 5 e 1 | semelhança de título: 0.056

**R00860 vs R00893** — shares the author-year key only (title overlap 0.05)

- Lee 2015, *Journal of Neurochemistry*  
  Progesterone and allopregnanolone improves stroke outcome in male mice via distinct mechanisms but neither promotes neurogenesis.  
  DOI: 10.1111/jnc.12990
- Lee 2015, *American Journal of Physiology - Cell Physiology*  
  A neuroprotective role of the NMDA receptor subunit GluN3A (NR3A) in ischemic stroke of the adult mouse.  
  DOI: 10.1152/ajpcell.00353.2014
- grupos: 3 e 1 | semelhança de título: 0.053

**R01330 vs R01381** — shares the author-year key only (title overlap 0.05)

- Chen 2020, *Experimental Neurology*  
  MicroRNA-193b-3p alleviates focal cerebral ischemia and reperfusion-induced injury in rats by inhibiting 5-lipoxygenase expression.  
  DOI: 10.1016/j.expneurol.2020.113223
- Chen 2020, *Neuropharmacology*  
  A sphingosine kinase 2-mimicking TAT-peptide protects neurons against ischemia-reperfusion injury by activating BNIP3-mediated mitophagy.  
  DOI: 10.1016/j.neuropharm.2020.108326
- grupos: 4 e 3 | semelhança de título: 0.053

**R01758 vs R01844** — shares the author-year key only (title overlap 0.05)

- Wang 2024, *Biomedicines*  
  Systemic Characterization of the Gut Microbiota Profile after Single Mild Ischemic Stroke and Recurrent Stroke in Mice.  
  DOI: 10.3390/biomedicines12010195
- Wang 2024, *Molecular Medicine*  
  Triolein alleviates ischemic stroke brain injury by regulating autophagy and inflammation through the AKT/mTOR signaling pathway.  
  DOI: 10.1186/s10020-024-00995-5
- grupos: 2 e 2 | semelhança de título: 0.053

**R01816 vs R01828** — shares the author-year key only (title overlap 0.05)

- Li 2024, *Heliyon*  
  Electroacupuncture protects against cerebral ischemia-reperfusion injury through mitochondrial dynamics.  
  DOI: 10.1016/j.heliyon.2024.e34986
- Li 2024, *Journal of Agricultural and Food Chemistry*  
  Poria cocos Extract Alleviates tPA-Induced Hemorrhagic Transformation after Ischemic Stroke through Regulation of Microglia M1/M2 Phenotypes Polarization.  
  DOI: 10.1021/acs.jafc.4c06985
- grupos: 1 e 2 | semelhança de título: 0.053

**R01875 vs R01900** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Journal of Ethnopharmacology*  
  Multi-omics approaches reveal the therapeutic mechanism of Naoxintong capsule against ischemic stroke.  
  DOI: 10.1016/j.jep.2025.119435
- Li 2025, *Phytomedicine*  
  Artemisinin alleviates ischemic stroke injury and promotes neurogenesis through PPARγ-mediated M2 polarization of microglia.  
  DOI: 10.1016/j.phymed.2025.156769
- grupos: 1 e 3 | semelhança de título: 0.053

**R01887 vs R01951** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Acta Pharmacologica Sinica*  
  Aberrant neuronal excitation promotes neuroinflammation in the primary motor cortex of ischemic stroke mice.  
  DOI: 10.1038/s41401-025-01518-6
- Li 2025, *Biochemical Pharmacology*  
  Activation of the Nrf2/HO-1/GPX4 pathway by cGAMP Mitigates oxidative stress and ferroptosis in ischaemic stroke.  
  DOI: 10.1016/j.bcp.2025.117334
- grupos: 3 e 5 | semelhança de título: 0.053

**R01192 vs R01216** — shares the author-year key only (title overlap 0.05)

- Zhao 2018, *Journal of Pineal Research*  
  The protective effect of melatonin on brain ischemia and reperfusion in rats and humans: In vivo assessment and a randomized controlled trial.  
  DOI: 10.1111/jpi.12521
- Zhao 2018, *European Review for Medical and Pharmacological Sciences*  
  Retigabine protects the blood-brain barrier by regulating tight junctions between cerebral vascular endothelial cells in cerebral ischemia-reperfusion rats.  
- grupos: 1 e 2 | semelhança de título: 0.05

**R01263 vs R01276** — shares the author-year key only (title overlap 0.05)

- Zhang 2019, *FASEB Journal*  
  ZIPK mediates endothelial cell contraction through myosin light chain phosphorylation and is required for ischemic-reperfusion injury.  
  DOI: 10.1096/fj.201802052RRR
- Zhang 2019, *Journal of Ethnopharmacology*  
  Improvement in mitochondrial function underlies the effects of ANNAO tablets on attenuating cerebral ischemia-reperfusion injuries.  
  DOI: 10.1016/j.jep.2019.112212
- grupos: 1 e 2 | semelhança de título: 0.05

**R01730 vs R01767** — shares the author-year key only (title overlap 0.05)

- Liu 2024, *Neurochemical Research*  
  Transplantation of Neural Stem Cells-Overexpressed Ku70 Improves Neurological Deficits in a Mice Model of Cerebral Ischemia Stroke.  
  DOI: 10.1007/s11064-023-04065-w
- Liu 2024, *Journal of Pharmaceutical and Biomedical Analysis*  
  Pharmacodynamics and mechanism of Erigeron breviscapus granules in the treatment of ischemic stroke in mice by regulating sphingolipid metabolism based on metabolomics.  
  DOI: 10.1016/j.jpba.2024.116058
- grupos: 1 e 1 | semelhança de título: 0.05

**R01800 vs R01861** — shares the author-year key only (title overlap 0.05)

- Li 2024, *Chinese Journal of Integrative Medicine*  
  Neuroprotective Effect and Mechanism of Tanreqing Injection on Ischemic Stroke: Insights from Network Pharmacology and in vivo Experiments.  
  DOI: 10.1007/s11655-024-3910-6
- Li 2024, *Chinese Journal of Experimental Traditional Medical Formulae*  
  Rehmanniae Radix Praeparata Improves Neurological Function of Ischemic Stroke Rats by Inhibiting Autophagy and Ferroptosis  
  DOI: 10.13422/j.cnki.syfjx.20231317
- grupos: 1 e 1 | semelhança de título: 0.05

**R01875 vs R01951** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Journal of Ethnopharmacology*  
  Multi-omics approaches reveal the therapeutic mechanism of Naoxintong capsule against ischemic stroke.  
  DOI: 10.1016/j.jep.2025.119435
- Li 2025, *Biochemical Pharmacology*  
  Activation of the Nrf2/HO-1/GPX4 pathway by cGAMP Mitigates oxidative stress and ferroptosis in ischaemic stroke.  
  DOI: 10.1016/j.bcp.2025.117334
- grupos: 1 e 5 | semelhança de título: 0.05

**R01877 vs R01885** — shares the author-year key only (title overlap 0.05)

- Du 2025, *International Immunopharmacology*  
  ALPK1 signaling pathway activation by HMGB1 drives microglial pyroptosis and ferroptosis and brain injury after acute ischemic stroke.  
  DOI: 10.1016/j.intimp.2025.114229
- Du 2025, *Acta Pharmacologica Sinica*  
  MMP-9 inhibitor SB-3CT improves neurological outcomes in ischemic stroke mice by modulation of astrocytic lipid metabolism.  
  DOI: 10.1038/s41401-025-01505-x
- grupos: 2 e 1 | semelhança de título: 0.05

**R01887 vs R01931** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Acta Pharmacologica Sinica*  
  Aberrant neuronal excitation promotes neuroinflammation in the primary motor cortex of ischemic stroke mice.  
  DOI: 10.1038/s41401-025-01518-6
- Li 2025, *Brain Research Bulletin*  
  Suhexiang pills inhibit ischemia stroke via targeting miR-24-3p to promote the activation of Keap1/Nrf2 signaling pathway.  
  DOI: 10.1016/j.brainresbull.2025.111478
- grupos: 3 e 1 | semelhança de título: 0.05

**R01900 vs R01951** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Phytomedicine*  
  Artemisinin alleviates ischemic stroke injury and promotes neurogenesis through PPARγ-mediated M2 polarization of microglia.  
  DOI: 10.1016/j.phymed.2025.156769
- Li 2025, *Biochemical Pharmacology*  
  Activation of the Nrf2/HO-1/GPX4 pathway by cGAMP Mitigates oxidative stress and ferroptosis in ischaemic stroke.  
  DOI: 10.1016/j.bcp.2025.117334
- grupos: 3 e 5 | semelhança de título: 0.05

**R01949 vs R01966** — shares the author-year key only (title overlap 0.05)

- Dai 2025, *Phytomedicine*  
  DST-3, a novel cryptotanshinone derivate, attenuates glutamate excitotoxicity after ischemic stroke via CREB-Homer1 axis activation.  
  DOI: 10.1016/j.phymed.2025.157223
- Dai 2025, *Neurochemical Research*  
  Ciwujianoside C Attenuates Cerebral Ischemia-Reperfusion Injury by Suppressing Ferroptosis via NNAT-Mediated Inhibition of NF-κB Signaling.  
  DOI: 10.1007/s11064-025-04622-5
- grupos: 1 e 1 | semelhança de título: 0.05

**R00256 vs R00270** — shares the author-year key only (title overlap 0.05)

- Xu 2006, *Journal of Cerebral Blood Flow & Metabolism*  
  Extended therapeutic window and functional recovery after intraarterial administration of neuregulin-1 after focal ischemic stroke.  
  DOI: 10.1038/sj.jcbfm.9600212
- Xu 2006, *Brain Research*  
  Enhancement of neuroprotection and heat shock protein induction by combined prostaglandin A1 and lithium in rodent models of focal ischemia.  
  DOI: 10.1016/j.brainres.2006.04.111
- grupos: 2 e 1 | semelhança de título: 0.048

**R00655 vs R00696** — shares the author-year key only (title overlap 0.05)

- Liu 2012, *Journal of Neuroscience*  
  G-protein-coupled receptor 30 mediates rapid neuroprotective effects of estrogen via depression of NR2B-containing NMDA receptors.  
  DOI: 10.1523/JNEUROSCI.5828-11.2012
- Liu 2012, *Chinese Medical Journal*  
  Flurbiprofen axetil promotes neuroprotection by activation of cerebral peroxisome proliferator-activated receptor gamma after focal cerebral ischemia in rats.  
  DOI: 10.3760/cma.j.issn.0366-6999.2012.20.022
- grupos: 1 e 1 | semelhança de título: 0.048

**R01143 vs R01207** — shares the author-year key only (title overlap 0.05)

- Xu 2018, *Scientific Reports*  
  Ischemia Reperfusion Injury after Gradual versus Rapid Flow Restoration for Middle Cerebral Artery Occlusion Rats.  
  DOI: 10.1038/s41598-018-20095-9
- Xu 2018, *Biomedicine & Pharmacotherapy*  
  Estrogen and propofol combination therapy inhibits endoplasmic reticulum stress and remarkably attenuates cerebral ischemia-reperfusion injury and OGD injury in hippocampus.  
  DOI: 10.1016/j.biopha.2018.09.167
- grupos: 3 e 1 | semelhança de título: 0.048

**R01875 vs R01931** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Journal of Ethnopharmacology*  
  Multi-omics approaches reveal the therapeutic mechanism of Naoxintong capsule against ischemic stroke.  
  DOI: 10.1016/j.jep.2025.119435
- Li 2025, *Brain Research Bulletin*  
  Suhexiang pills inhibit ischemia stroke via targeting miR-24-3p to promote the activation of Keap1/Nrf2 signaling pathway.  
  DOI: 10.1016/j.brainresbull.2025.111478
- grupos: 1 e 1 | semelhança de título: 0.048

**R01889 vs R01923** — shares the author-year key only (title overlap 0.05)

- Song 2025, *Acta Pharmacologica Sinica*  
  p-Coumaric acid alleviates neuronal damage in ischemic stroke mice by promoting BACH1 nuclear export and degradation.  
  DOI: 10.1038/s41401-025-01510-0
- Song 2025, *European Journal of Medicinal Chemistry*  
  Targeting RIPK1-mediated necroptosis, oxidative stress, and ferroptosis: A novel multitarget therapy for ischemic stroke.  
  DOI: 10.1016/j.ejmech.2025.117884
- grupos: 2 e 1 | semelhança de título: 0.048

**R01900 vs R01931** — shares the author-year key only (title overlap 0.05)

- Li 2025, *Phytomedicine*  
  Artemisinin alleviates ischemic stroke injury and promotes neurogenesis through PPARγ-mediated M2 polarization of microglia.  
  DOI: 10.1016/j.phymed.2025.156769
- Li 2025, *Brain Research Bulletin*  
  Suhexiang pills inhibit ischemia stroke via targeting miR-24-3p to promote the activation of Keap1/Nrf2 signaling pathway.  
  DOI: 10.1016/j.brainresbull.2025.111478
- grupos: 3 e 1 | semelhança de título: 0.048

**R01378 vs R01518** — shares the author-year key only (title overlap 0.05)

- Wang 2021, *Journal of Cerebral Blood Flow & Metabolism*  
  Remote ischemic conditioning enhances oxygen supply to ischemic brain tissue in a mouse model of stroke: Role of elevated 2,3-biphosphoglycerate in erythrocytes.  
  DOI: 10.1177/0271678X20952264
- Wang 2021, *Frontiers in Neuroscience*  
  Total Flavonoids of Chuju Decrease Oxidative Stress and Cell Apoptosis in Ischemic Stroke Rats: Network and Experimental Analyses.  
  DOI: 10.3389/fnins.2021.772401
- grupos: 2 e 1 | semelhança de título: 0.045

**R01477 vs R01484** — shares the author-year key only (title overlap 0.05)

- Yang 2021, *Journal of Ethnopharmacology*  
  Trillium tschonoskii rhizomes' saponins induces oligodendrogenesis and axonal reorganization for ischemic stroke recovery in rats.  
  DOI: 10.1016/j.jep.2021.114358
- Yang 2021, *Metabolic Brain Disease*  
  Long non-coding RNA Gm11974 aggravates oxygen-glucose deprivation-induced injury via miR-122-5p/SEMA3A axis in ischaemic stroke.  
  DOI: 10.1007/s11011-021-00792-7
- grupos: 1 e 2 | semelhança de título: 0.045

**R01730 vs R01798** — shares the author-year key only (title overlap 0.05)

- Liu 2024, *Neurochemical Research*  
  Transplantation of Neural Stem Cells-Overexpressed Ku70 Improves Neurological Deficits in a Mice Model of Cerebral Ischemia Stroke.  
  DOI: 10.1007/s11064-023-04065-w
- Liu 2024, *Neuroscience*  
  Moxibustion Promoted Axonal Regeneration and Improved Learning and Memory of Post-stroke Cognitive Impairment by Regulating PI3K/AKt and TACC3.  
  DOI: 10.1016/j.neuroscience.2024.05.027
- grupos: 1 e 2 | semelhança de título: 0.045

**R01779 vs R01865** — shares the author-year key only (title overlap 0.05)

- Li 2024, *CNS Neuroscience & Therapeutics*  
  Mitochondria-associated endoplasmic reticulum membranes tethering protein VAPB-PTPIP51 protects against ischemic stroke through inhibiting the activation of autophagy.  
- Li 2024, *Physiological Research*  
  Ginsenoside-MC1 Alleviates Stroke by Modulating AMPK/SIRT1 Pathway in a Rat Model  
  DOI: 10.33549/physiolres.935263
- grupos: 2 e 1 | semelhança de título: 0.045

**R01828 vs R01861** — shares the author-year key only (title overlap 0.05)

- Li 2024, *Journal of Agricultural and Food Chemistry*  
  Poria cocos Extract Alleviates tPA-Induced Hemorrhagic Transformation after Ischemic Stroke through Regulation of Microglia M1/M2 Phenotypes Polarization.  
  DOI: 10.1021/acs.jafc.4c06985
- Li 2024, *Chinese Journal of Experimental Traditional Medical Formulae*  
  Rehmanniae Radix Praeparata Improves Neurological Function of Ischemic Stroke Rats by Inhibiting Autophagy and Ferroptosis  
  DOI: 10.13422/j.cnki.syfjx.20231317
- grupos: 2 e 1 | semelhança de título: 0.045

**R00671 vs R00681** — shares the author-year key only (title overlap 0.04)

- Zhang 2012, *Arteriosclerosis, Thrombosis, and Vascular Biology*  
  Combination therapy with VELCADE and tissue plasminogen activator is neuroprotective in aged rats after stroke and targets microRNA-146a and the toll-like receptor signaling pathway.  
  DOI: 10.1161/ATVBAHA.112.252619
- Zhang 2012, *Journal of Biological Chemistry*  
  TIPE2, a novel regulator of immunity, protects against experimental stroke.  
  DOI: 10.1074/jbc.M112.348755
- grupos: 1 e 1 | semelhança de título: 0.043

**R01661 vs R01710** — shares the author-year key only (title overlap 0.04)

- Li 2023, *Stroke*  
  MicroRNA-210 Downregulates TET2 (Ten-Eleven Translocation Methylcytosine Dioxygenase 2) and Contributes to Neuroinflammation in Ischemic Stroke of Adult Mice.  
  DOI: 10.1161/STROKEAHA.122.041651
- Li 2023, *Advanced Healthcare Materials*  
  Near Infrared Emissive Lanthanide Luminescence Nanoparticle Used in Early Diagnosis and Brain Temperature Detection for Ischemic Stroke.  
  DOI: 10.1002/adhm.202302276
- grupos: 2 e 4 | semelhança de título: 0.043

**R01800 vs R01828** — shares the author-year key only (title overlap 0.04)

- Li 2024, *Chinese Journal of Integrative Medicine*  
  Neuroprotective Effect and Mechanism of Tanreqing Injection on Ischemic Stroke: Insights from Network Pharmacology and in vivo Experiments.  
  DOI: 10.1007/s11655-024-3910-6
- Li 2024, *Journal of Agricultural and Food Chemistry*  
  Poria cocos Extract Alleviates tPA-Induced Hemorrhagic Transformation after Ischemic Stroke through Regulation of Microglia M1/M2 Phenotypes Polarization.  
  DOI: 10.1021/acs.jafc.4c06985
- grupos: 1 e 2 | semelhança de título: 0.043

**R00727 vs R00758** — shares the author-year key only (title overlap 0.04)

- Wang 2013, *Brain Research*  
  L-carnosine inhibits neuronal cell apoptosis through signal transducer and activator of transcription 3 signaling pathway after acute focal cerebral ischemia.  
  DOI: 10.1016/j.brainres.2013.02.032
- Wang 2013, *Free Radical Biology and Medicine*  
  NOX2 deficiency ameliorates cerebral injury through reduction of complexin II-mediated glutamate excitotoxicity in experimental stroke.  
  DOI: 10.1016/j.freeradbiomed.2013.08.166
- grupos: 1 e 2 | semelhança de título: 0.042

**R01830 vs R01941** — shares the author-year key only (title overlap 0.04)

- Liu 2025, *Applied Biochemistry and Biotechnology*  
  Electro-acupuncture Suppresses Ferroptosis to Alleviate Cerebral Ischemia-Reperfusion Injury Through KAT3B-Mediated Succinylation of ACSL4.  
  DOI: 10.1007/s12010-024-05063-6
- Liu 2025, *Brain and Behavior*  
  Comprehensive Transcriptomic Analysis of Brain Tissues From the Infarcted Area of MCAO Rats Revealed That Acupuncture Attenuates Brain Injury via the Complement System.  
  DOI: 10.1002/brb3.70740
- grupos: 1 e 1 | semelhança de título: 0.042

**R01905 vs R01929** — shares the author-year key only (title overlap 0.04)

- Zhang 2025, *Journal of Medicinal Chemistry*  
  Design, Synthesis, and Biological Evaluation of 4-(Difluoromethyl)-1H-imidazole-5-carboxylic Acids/4-(3-Cyanophenoxy)pyrimidine-5-carboxylic Acids as P2Y1 Receptor Antagonists for Ischemic Stroke Treatment.  
  DOI: 10.1021/acs.jmedchem.4c03117
- Zhang 2025, *Journal of Physiology and Pharmacology*  
  Naloxone modulates the miR-30a-5p/ follistatin-like 1 axis to attenuate neurological deficits and hippocampal neuronal injury in ischemic stroke.  
  DOI: 10.26402/jpp.2025.3.04
- grupos: 1 e 1 | semelhança de título: 0.04

**R01905 vs R01982** — shares the author-year key only (title overlap 0.04)

- Zhang 2025, *Journal of Medicinal Chemistry*  
  Design, Synthesis, and Biological Evaluation of 4-(Difluoromethyl)-1H-imidazole-5-carboxylic Acids/4-(3-Cyanophenoxy)pyrimidine-5-carboxylic Acids as P2Y1 Receptor Antagonists for Ischemic Stroke Treatment.  
  DOI: 10.1021/acs.jmedchem.4c03117
- Zhang 2025, *Journal of Radiation Research and Applied Sciences*  
  Hydrogen sulfide modulates the miR-27a/SLC7A11 axis to inhibit ferroptosis and reduce neuronal damage in ischemic stroke  
  DOI: 10.1016/j.jrras.2025.102035
- grupos: 1 e 2 | semelhança de título: 0.04

**R01168 vs R01189** — shares the author-year key only (title overlap 0.04)

- Li 2018, *Biomedicine & Pharmacotherapy*  
  Investigation of Ginkgo biloba extract (EGb 761) promotes neurovascular restoration and axonal remodeling after embolic stroke in rat using magnetic resonance imaging and histopathological analysis.  
  DOI: 10.1016/j.biopha.2018.04.125
- Li 2018, *Neuroscience*  
  Neuroprotective Effects of DTIO, A Novel Analog of Nec-1, in Acute and Chronic Stages After Ischemic Stroke.  
  DOI: 10.1016/j.neuroscience.2018.07.044
- grupos: 1 e 2 | semelhança de título: 0.038

**R01651 vs R01660** — shares the author-year key only (title overlap 0.04)

- Liu 2023, *European Journal of Pharmacology*  
  Icaritin alleviates cerebral ischemia‒reperfusion injury by regulating NMDA receptors through ERK signaling.  
  DOI: 10.1016/j.ejphar.2023.175492
- Liu 2023, *Molecular Neurobiology*  
  Extracellular Vesicles Derived from Bone Mesenchymal Stem Cells Carrying circ_0000075 Relieves Cerebral Ischemic Injury by Competitively Inhibiting miR-218-5p and Up-regulating E3 Ubiquitin Ligase SMURF2.  
  DOI: 10.1007/s12035-022-03192-9
- grupos: 3 e 2 | semelhança de título: 0.038

**R01730 vs R01752** — shares the author-year key only (title overlap 0.04)

- Liu 2024, *Neurochemical Research*  
  Transplantation of Neural Stem Cells-Overexpressed Ku70 Improves Neurological Deficits in a Mice Model of Cerebral Ischemia Stroke.  
  DOI: 10.1007/s11064-023-04065-w
- Liu 2024, *Experimental Neurology*  
  ALKBH5 protects against stroke by reducing endoplasmic reticulum stress-dependent inflammation injury via the STAT5/PERK/EIF2α/CHOP signaling pathway in an m6A-YTHDF1-dependent manner  
  DOI: 10.1016/j.expneurol.2023.114629
- grupos: 1 e 2 | semelhança de título: 0.038

**R01779 vs R01800** — shares the author-year key only (title overlap 0.04)

- Li 2024, *CNS Neuroscience & Therapeutics*  
  Mitochondria-associated endoplasmic reticulum membranes tethering protein VAPB-PTPIP51 protects against ischemic stroke through inhibiting the activation of autophagy.  
- Li 2024, *Chinese Journal of Integrative Medicine*  
  Neuroprotective Effect and Mechanism of Tanreqing Injection on Ischemic Stroke: Insights from Network Pharmacology and in vivo Experiments.  
  DOI: 10.1007/s11655-024-3910-6
- grupos: 2 e 1 | semelhança de título: 0.038

**R01851 vs R01929** — shares the author-year key only (title overlap 0.04)

- Zhang 2025, *Experimental Neurology*  
  Sodium ferulate attenuates ischaemic stroke by mediating the upregulation of thrombospondin-4 expression and combined treatment with bone marrow mesenchymal stem cells.  
  DOI: 10.1016/j.expneurol.2024.115124
- Zhang 2025, *Journal of Physiology and Pharmacology*  
  Naloxone modulates the miR-30a-5p/ follistatin-like 1 axis to attenuate neurological deficits and hippocampal neuronal injury in ischemic stroke.  
  DOI: 10.26402/jpp.2025.3.04
- grupos: 1 e 1 | semelhança de título: 0.037

**R01851 vs R01982** — shares the author-year key only (title overlap 0.04)

- Zhang 2025, *Experimental Neurology*  
  Sodium ferulate attenuates ischaemic stroke by mediating the upregulation of thrombospondin-4 expression and combined treatment with bone marrow mesenchymal stem cells.  
  DOI: 10.1016/j.expneurol.2024.115124
- Zhang 2025, *Journal of Radiation Research and Applied Sciences*  
  Hydrogen sulfide modulates the miR-27a/SLC7A11 axis to inhibit ferroptosis and reduce neuronal damage in ischemic stroke  
  DOI: 10.1016/j.jrras.2025.102035
- grupos: 1 e 2 | semelhança de título: 0.037

**R01752 vs R01767** — shares the author-year key only (title overlap 0.03)

- Liu 2024, *Experimental Neurology*  
  ALKBH5 protects against stroke by reducing endoplasmic reticulum stress-dependent inflammation injury via the STAT5/PERK/EIF2α/CHOP signaling pathway in an m6A-YTHDF1-dependent manner  
  DOI: 10.1016/j.expneurol.2023.114629
- Liu 2024, *Journal of Pharmaceutical and Biomedical Analysis*  
  Pharmacodynamics and mechanism of Erigeron breviscapus granules in the treatment of ischemic stroke in mice by regulating sphingolipid metabolism based on metabolomics.  
  DOI: 10.1016/j.jpba.2024.116058
- grupos: 2 e 1 | semelhança de título: 0.034

**R01752 vs R01798** — shares the author-year key only (title overlap 0.03)

- Liu 2024, *Experimental Neurology*  
  ALKBH5 protects against stroke by reducing endoplasmic reticulum stress-dependent inflammation injury via the STAT5/PERK/EIF2α/CHOP signaling pathway in an m6A-YTHDF1-dependent manner  
  DOI: 10.1016/j.expneurol.2023.114629
- Liu 2024, *Neuroscience*  
  Moxibustion Promoted Axonal Regeneration and Improved Learning and Memory of Post-stroke Cognitive Impairment by Regulating PI3K/AKt and TACC3.  
  DOI: 10.1016/j.neuroscience.2024.05.027
- grupos: 2 e 2 | semelhança de título: 0.032

**R00235 vs R00240** — shares the author-year key only (title overlap 0.00)

- Kilic 2005, *FASEB Journal*  
  Brain-derived erythropoietin protects from focal cerebral ischemia by dual activation of ERK-1/-2 and Akt pathways.  
  DOI: 10.1096/fj.05-3941fje
- Kilic 2005, *Neurodegenerative Diseases*  
  Tissue plasminogen activator-induced ischemic injury is reversed by NMDA antagonist MK-801 in vivo.  
  DOI: 10.1159/000089283
- grupos: 1 e 1 | semelhança de título: 0.0

**R00283 vs R00349** — shares the author-year key only (title overlap 0.00)

- Wang 2007, *Experimental Brain Research*  
  Neuroprotective effects of safflor yellow B on brain ischemic injury.  
  DOI: 10.1007/s00221-006-0705-2
- Wang 2007, *Current Neurovascular Research*  
  A non-steroidal anti-inflammatory agent provides significant protection during focal ischemic stroke with decreased expression of matrix metalloproteinases.  
- grupos: 1 e 1 | semelhança de título: 0.0

**R00394 vs R00399** — shares the author-year key only (title overlap 0.00)

- Liu 2008, *Shock*  
  Human amniotic epithelial cells ameliorate behavioral dysfunction and reduce infarct size in the rat middle cerebral artery occlusion model.  
  DOI: 10.1097/SHK.0b013e318157e845
- Liu 2008, *Brain Research*  
  Pinocembrin protects rat brain against oxidation and apoptosis induced by ischemia-reperfusion both in vivo and in vitro.  
  DOI: 10.1016/j.brainres.2008.03.049
- grupos: 2 e 1 | semelhança de título: 0.0

**R00578 vs R00581** — shares the author-year key only (title overlap 0.00)

- Yang 2011, *Anesthesia & Analgesia*  
  Sevoflurane preconditioning induces neuroprotection through reactive oxygen species-mediated up-regulation of antioxidant enzymes in rats.  
  DOI: 10.1213/ANE.0b013e31820bcfa4
- Yang 2011, *Journal of Ethnopharmacology*  
  Effect of ginkgolide B on striatal extracellular amino acids in middle cerebral artery occluded rats.  
  DOI: 10.1016/j.jep.2011.04.027
- grupos: 4 e 1 | semelhança de título: 0.0

**R00578 vs R00604** — shares the author-year key only (title overlap 0.00)

- Yang 2011, *Anesthesia & Analgesia*  
  Sevoflurane preconditioning induces neuroprotection through reactive oxygen species-mediated up-regulation of antioxidant enzymes in rats.  
  DOI: 10.1213/ANE.0b013e31820bcfa4
- Yang 2011, *Neuroscience*  
  Interleukin-1 receptor associated kinases-1/4 inhibition protects against acute hypoxia/ischemia-induced neuronal injury in vivo and in vitro.  
  DOI: 10.1016/j.neuroscience.2011.08.059
- grupos: 4 e 1 | semelhança de título: 0.0

**R00581 vs R00604** — shares the author-year key only (title overlap 0.00)

- Yang 2011, *Journal of Ethnopharmacology*  
  Effect of ginkgolide B on striatal extracellular amino acids in middle cerebral artery occluded rats.  
  DOI: 10.1016/j.jep.2011.04.027
- Yang 2011, *Neuroscience*  
  Interleukin-1 receptor associated kinases-1/4 inhibition protects against acute hypoxia/ischemia-induced neuronal injury in vivo and in vitro.  
  DOI: 10.1016/j.neuroscience.2011.08.059
- grupos: 1 e 1 | semelhança de título: 0.0

**R00612 vs R00652** — shares the author-year key only (title overlap 0.00)

- Wang 2012, *Stroke*  
  Neuroprotective effect of acute ethanol administration in a rat with transient cerebral ischemia.  
  DOI: 10.1161/STROKEAHA.111.629576
- Wang 2012, *Journal of Neurochemistry*  
  A natural coumarin derivative esculetin offers neuroprotection on cerebral ischemia/reperfusion injury in mice.  
  DOI: 10.1111/j.1471-4159.2012.07744.x
- grupos: 1 e 2 | semelhança de título: 0.0

**R00616 vs R00671** — shares the author-year key only (title overlap 0.00)

- Zhang 2012, *Neuroscience*  
  Treatment with edaravone attenuates ischemic brain injury and inhibits neurogenesis in the subventricular zone of adult rats after focal cerebral ischemia and reperfusion injury.  
  DOI: 10.1016/j.neuroscience.2011.11.005
- Zhang 2012, *Arteriosclerosis, Thrombosis, and Vascular Biology*  
  Combination therapy with VELCADE and tissue plasminogen activator is neuroprotective in aged rats after stroke and targets microRNA-146a and the toll-like receptor signaling pathway.  
  DOI: 10.1161/ATVBAHA.112.252619
- grupos: 1 e 1 | semelhança de título: 0.0

**R00616 vs R00681** — shares the author-year key only (title overlap 0.00)

- Zhang 2012, *Neuroscience*  
  Treatment with edaravone attenuates ischemic brain injury and inhibits neurogenesis in the subventricular zone of adult rats after focal cerebral ischemia and reperfusion injury.  
  DOI: 10.1016/j.neuroscience.2011.11.005
- Zhang 2012, *Journal of Biological Chemistry*  
  TIPE2, a novel regulator of immunity, protects against experimental stroke.  
  DOI: 10.1074/jbc.M112.348755
- grupos: 1 e 1 | semelhança de título: 0.0

**R00616 vs R00686** — shares the author-year key only (title overlap 0.00)

- Zhang 2012, *Neuroscience*  
  Treatment with edaravone attenuates ischemic brain injury and inhibits neurogenesis in the subventricular zone of adult rats after focal cerebral ischemia and reperfusion injury.  
  DOI: 10.1016/j.neuroscience.2011.11.005
- Zhang 2012, *Canadian Journal of Neurological Sciences*  
  The effects of exercise intensity on p-NR2B expression in cerebral ischemic rats.  
  DOI: 10.1017/S0317167100015341
- grupos: 1 e 3 | semelhança de título: 0.0

**R00655 vs R00668** — shares the author-year key only (title overlap 0.00)

- Liu 2012, *Journal of Neuroscience*  
  G-protein-coupled receptor 30 mediates rapid neuroprotective effects of estrogen via depression of NR2B-containing NMDA receptors.  
  DOI: 10.1523/JNEUROSCI.5828-11.2012
- Liu 2012, **  
  Loss of vascular early response gene reduces edema formation after experimental stroke.  
- grupos: 1 e 2 | semelhança de título: 0.0

**R00668 vs R00696** — shares the author-year key only (title overlap 0.00)

- Liu 2012, **  
  Loss of vascular early response gene reduces edema formation after experimental stroke.  
- Liu 2012, *Chinese Medical Journal*  
  Flurbiprofen axetil promotes neuroprotection by activation of cerebral peroxisome proliferator-activated receptor gamma after focal cerebral ischemia in rats.  
  DOI: 10.3760/cma.j.issn.0366-6999.2012.20.022
- grupos: 2 e 1 | semelhança de título: 0.0

**R00671 vs R00686** — shares the author-year key only (title overlap 0.00)

- Zhang 2012, *Arteriosclerosis, Thrombosis, and Vascular Biology*  
  Combination therapy with VELCADE and tissue plasminogen activator is neuroprotective in aged rats after stroke and targets microRNA-146a and the toll-like receptor signaling pathway.  
  DOI: 10.1161/ATVBAHA.112.252619
- Zhang 2012, *Canadian Journal of Neurological Sciences*  
  The effects of exercise intensity on p-NR2B expression in cerebral ischemic rats.  
  DOI: 10.1017/S0317167100015341
- grupos: 1 e 3 | semelhança de título: 0.0

**R00681 vs R00686** — shares the author-year key only (title overlap 0.00)

- Zhang 2012, *Journal of Biological Chemistry*  
  TIPE2, a novel regulator of immunity, protects against experimental stroke.  
  DOI: 10.1074/jbc.M112.348755
- Zhang 2012, *Canadian Journal of Neurological Sciences*  
  The effects of exercise intensity on p-NR2B expression in cerebral ischemic rats.  
  DOI: 10.1017/S0317167100015341
- grupos: 1 e 3 | semelhança de título: 0.0

**R00758 vs R00761** — shares the author-year key only (title overlap 0.00)

- Wang 2013, *Free Radical Biology and Medicine*  
  NOX2 deficiency ameliorates cerebral injury through reduction of complexin II-mediated glutamate excitotoxicity in experimental stroke.  
  DOI: 10.1016/j.freeradbiomed.2013.08.166
- Wang 2013, *Neurochemical Research*  
  Oxysophoridine protects against focal cerebral ischemic injury by inhibiting oxidative stress and apoptosis in mice.  
  DOI: 10.1007/s11064-013-1153-6
- grupos: 2 e 1 | semelhança de título: 0.0

**R00802 vs R00804** — shares the author-year key only (title overlap 0.00)

- Tang 2014, *Cell Transplantation*  
  Melatonin Pretreatment Improves the Survival and Function of Transplanted Mesenchymal Stem Cells after Focal Cerebral Ischemia.  
  DOI: 10.3727/096368913X667510
- Tang 2014, **  
  CX3CR1 deficiency suppresses activation and neurotoxicity of microglia/macrophage in experimental ischemic stroke.  
- grupos: 1 e 2 | semelhança de título: 0.0

**R00901 vs R00922** — shares the author-year key only (title overlap 0.00)

- Wang 2015, *Pakistan Journal of Pharmaceutical Sciences*  
  Exercise preconditioning reduces ischemia reperfusion-induced focal cerebral infarct volume through up-regulating the expression of HIF-1α.  
- Wang 2015, *Clinical and Experimental Pharmacology and Physiology*  
  Picroside II has a neuroprotective effect by inhibiting ERK1/2 activation after cerebral ischemic injury in rats.  
  DOI: 10.1111/1440-1681.12445
- grupos: 1 e 1 | semelhança de título: 0.0

**R00983 vs R01022** — shares the author-year key only (title overlap 0.00)

- Jiang 2016, *Drug Development Research*  
  Neuroprotective Effects of rhGLP-1 in Diabetic Rats with Cerebral Ischemia/Reperfusion Injury.  
  DOI: 10.1002/ddr.21297
- Jiang 2016, *Translational Stroke Research*  
  A Post-stroke Therapeutic Regimen with Omega-3 Polyunsaturated Fatty Acids that Promotes White Matter Integrity and Beneficial Microglial Responses after Cerebral Ischemia.  
  DOI: 10.1007/s12975-016-0502-6
- grupos: 1 e 1 | semelhança de título: 0.0

**R00989 vs R00991** — shares the author-year key only (title overlap 0.00)

- Huang 2016, *Brain Research*  
  D-allose protects the blood brain barrier through PPARγ-mediated anti-inflammatory pathway in the mice model of ischemia reperfusion injury.  
  DOI: 10.1016/j.brainres.2016.04.038
- Huang 2016, *Magnetic Resonance Imaging*  
  Early prediction of functional outcome using dynamic contrast enhanced magnetic resonance imaging in experimental stroke.  
  DOI: 10.1016/j.mri.2016.04.015
- grupos: 1 e 5 | semelhança de título: 0.0

**R01092 vs R01132** — shares the author-year key only (title overlap 0.00)

- Li 2017, *Journal of Neurochemistry*  
  Salvianolic acids enhance cerebral angiogenesis and neurological recovery by activating JAK2/STAT3 signaling pathway after ischemic stroke in mice.  
  DOI: 10.1111/jnc.14140
- Li 2017, *Biomedical Research*  
  Effects of PPARγ agonist decreasing the IL-1B, IL-6 and TNF-α content in rats on focal cerebral ischemia-reperfusion injury  
- grupos: 1 e 1 | semelhança de título: 0.0

**R01115 vs R01145** — shares the author-year key only (title overlap 0.00)

- Zhang 2017, *Chinese Journal of Natural Medicines*  
  Neuroprotective effects of Yiqihuoxue calm wind capsule on ischemic stroke in rats.  
- Zhang 2017, *Journal of Stroke and Cerebrovascular Diseases*  
  2-(2-Benzofuranyl)-2-Imidazoline Mediates Neuroprotection by Regulating the Neurovascular Unit Integrity in a Rat Model of Focal Cerebral Ischemia.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2017.12.041
- grupos: 1 e 2 | semelhança de título: 0.0

**R01136 vs R01149** — shares the author-year key only (title overlap 0.00)

- Wang 2018, *FASEB Journal*  
  MicroRNA-130a regulates cerebral ischemia-induced blood-brain barrier permeability by targeting Homeobox A5.  
  DOI: 10.1096/fj.201700139RRR
- Wang 2018, *Neuroscience Letters*  
  Lig4-4 selectively inhibits TREK-1 and plays potent neuroprotective roles in vitro and in rat MCAO model.  
  DOI: 10.1016/j.neulet.2018.02.015
- grupos: 2 e 1 | semelhança de título: 0.0

**R01147 vs R01172** — shares the author-year key only (title overlap 0.00)

- Zhang 2018, *NeuroMolecular Medicine*  
  Neuroprotective Effect and Mechanism of Action of Tetramethylpyrazine Nitrone for Ischemic Stroke Therapy.  
  DOI: 10.1007/s12017-018-8478-x
- Zhang 2018, *Journal of Photochemistry & Photobiology, B: Biology*  
  Curcumin attenuates cerebral ischemia injury in Sprague-Dawley rats and PC12 cells by suppressing overactivated autophagy.  
  DOI: 10.1016/j.jphotobiol.2018.05.010
- grupos: 2 e 1 | semelhança de título: 0.0

**R01168 vs R01190** — shares the author-year key only (title overlap 0.00)

- Li 2018, *Biomedicine & Pharmacotherapy*  
  Investigation of Ginkgo biloba extract (EGb 761) promotes neurovascular restoration and axonal remodeling after embolic stroke in rat using magnetic resonance imaging and histopathological analysis.  
  DOI: 10.1016/j.biopha.2018.04.125
- Li 2018, *Cellular Physiology and Biochemistry*  
  Elevated Serum Potassium Concentration Alleviates Cerebral Ischemia-Reperfusion Injury via Mitochondrial Preservation.  
  DOI: 10.1159/000492289
- grupos: 1 e 1 | semelhança de título: 0.0

**R01172 vs R01187** — shares the author-year key only (title overlap 0.00)

- Zhang 2018, *Journal of Photochemistry & Photobiology, B: Biology*  
  Curcumin attenuates cerebral ischemia injury in Sprague-Dawley rats and PC12 cells by suppressing overactivated autophagy.  
  DOI: 10.1016/j.jphotobiol.2018.05.010
- Zhang 2018, *Current Medical Science*  
  Combination Therapy with LXW7 and Ceria Nanoparticles Protects against Acute Cerebral Ischemia/Reperfusion Injury in Rats.  
  DOI: 10.1007/s11596-018-1858-5
- grupos: 1 e 1 | semelhança de título: 0.0

**R01179 vs R01224** — shares the author-year key only (title overlap 0.00)

- Chen 2018, *European Journal of Pharmacology*  
  Ginkgolide K promotes angiogenesis in a middle cerebral artery occlusion mouse model via activating JAK2/STAT3 pathway.  
- Chen 2018, *Chinese Journal of Tissue Engineering Research*  
  Human placenta-derived mesenchymal stem cell transplantation provides neuroprotection against cerebral infarction in rats  
  DOI: 10.3969/j.issn.2095-4344.0412
- grupos: 1 e 1 | semelhança de título: 0.0

**R01189 vs R01190** — shares the author-year key only (title overlap 0.00)

- Li 2018, *Neuroscience*  
  Neuroprotective Effects of DTIO, A Novel Analog of Nec-1, in Acute and Chronic Stages After Ischemic Stroke.  
  DOI: 10.1016/j.neuroscience.2018.07.044
- Li 2018, *Cellular Physiology and Biochemistry*  
  Elevated Serum Potassium Concentration Alleviates Cerebral Ischemia-Reperfusion Injury via Mitochondrial Preservation.  
  DOI: 10.1159/000492289
- grupos: 2 e 1 | semelhança de título: 0.0

**R01212 vs R01263** — shares the author-year key only (title overlap 0.00)

- Zhang 2019, *Brain Research Bulletin*  
  Neuroprotective effects of matrix metalloproteinases in cerebral ischemic rats by promoting activation and migration of astrocytes and microglia.  
  DOI: 10.1016/j.brainresbull.2018.11.003
- Zhang 2019, *FASEB Journal*  
  ZIPK mediates endothelial cell contraction through myosin light chain phosphorylation and is required for ischemic-reperfusion injury.  
  DOI: 10.1096/fj.201802052RRR
- grupos: 1 e 1 | semelhança de título: 0.0

**R01212 vs R01268** — shares the author-year key only (title overlap 0.00)

- Zhang 2019, *Brain Research Bulletin*  
  Neuroprotective effects of matrix metalloproteinases in cerebral ischemic rats by promoting activation and migration of astrocytes and microglia.  
  DOI: 10.1016/j.brainresbull.2018.11.003
- Zhang 2019, *Frontiers in Pharmacology*  
  Metabolism of IMM-H004 and Its Pharmacokinetic-Pharmacodynamic Analysis in Cerebral Ischemia/Reperfusion Injured Rats.  
- grupos: 1 e 1 | semelhança de título: 0.0

**R01212 vs R01276** — shares the author-year key only (title overlap 0.00)

- Zhang 2019, *Brain Research Bulletin*  
  Neuroprotective effects of matrix metalloproteinases in cerebral ischemic rats by promoting activation and migration of astrocytes and microglia.  
  DOI: 10.1016/j.brainresbull.2018.11.003
- Zhang 2019, *Journal of Ethnopharmacology*  
  Improvement in mitochondrial function underlies the effects of ANNAO tablets on attenuating cerebral ischemia-reperfusion injuries.  
  DOI: 10.1016/j.jep.2019.112212
- grupos: 1 e 2 | semelhança de título: 0.0

**R01242 vs R01266** — shares the author-year key only (title overlap 0.00)

- Wang 2019, *ACS Chemical Neuroscience*  
  Ischemic Postconditioning Recovers Cortex Ascorbic Acid during Ischemia/Reperfusion Monitored with an Online Electrochemical System.  
  DOI: 10.1021/acschemneuro.9b00056
- Wang 2019, **  
  Exercise Preconditioning Attenuates Neurological Injury by Preserving Old and Newly Formed HSP72-Containing Neurons in Focal Brain Ischemia Rats.  
- grupos: 1 e 1 | semelhança de título: 0.0

**R01242 vs R01281** — shares the author-year key only (title overlap 0.00)

- Wang 2019, *ACS Chemical Neuroscience*  
  Ischemic Postconditioning Recovers Cortex Ascorbic Acid during Ischemia/Reperfusion Monitored with an Online Electrochemical System.  
  DOI: 10.1021/acschemneuro.9b00056
- Wang 2019, *Human Gene Therapy Methods*  
  Effects of Inhibition of miR-155-5p in Neural Stem Cell Subarachnoid Transplant on Rats with Cerebral Infarction.  
  DOI: 10.1089/hgtb.2019.118
- grupos: 1 e 1 | semelhança de título: 0.0

**R01266 vs R01275** — shares the author-year key only (title overlap 0.00)

- Wang 2019, **  
  Exercise Preconditioning Attenuates Neurological Injury by Preserving Old and Newly Formed HSP72-Containing Neurons in Focal Brain Ischemia Rats.  
- Wang 2019, *Pharmacology*  
  Pharmacodynamic Effect of Ellagic Acid on Ameliorating Cerebral Ischemia/Reperfusion Injury.  
  DOI: 10.1159/000502401
- grupos: 1 e 1 | semelhança de título: 0.0

**R01266 vs R01281** — shares the author-year key only (title overlap 0.00)

- Wang 2019, **  
  Exercise Preconditioning Attenuates Neurological Injury by Preserving Old and Newly Formed HSP72-Containing Neurons in Focal Brain Ischemia Rats.  
- Wang 2019, *Human Gene Therapy Methods*  
  Effects of Inhibition of miR-155-5p in Neural Stem Cell Subarachnoid Transplant on Rats with Cerebral Infarction.  
  DOI: 10.1089/hgtb.2019.118
- grupos: 1 e 1 | semelhança de título: 0.0

**R01275 vs R01281** — shares the author-year key only (title overlap 0.00)

- Wang 2019, *Pharmacology*  
  Pharmacodynamic Effect of Ellagic Acid on Ameliorating Cerebral Ischemia/Reperfusion Injury.  
  DOI: 10.1159/000502401
- Wang 2019, *Human Gene Therapy Methods*  
  Effects of Inhibition of miR-155-5p in Neural Stem Cell Subarachnoid Transplant on Rats with Cerebral Infarction.  
  DOI: 10.1089/hgtb.2019.118
- grupos: 1 e 1 | semelhança de título: 0.0

**R01327 vs R01389** — shares the author-year key only (title overlap 0.00)

- Wu 2020, *Neurochemical Research*  
  miR-124-5p/NOX2 Axis Modulates the ROS Production and the Inflammatory Microenvironment to Protect Against the Cerebral I/R Injury.  
  DOI: 10.1007/s11064-019-02931-0
- Wu 2020, **  
  Circular RNA circCCDC9 alleviates ischaemic stroke ischaemia/reperfusion injury via the Notch pathway.  
- grupos: 4 e 1 | semelhança de título: 0.0

**R01336 vs R01337** — shares the author-year key only (title overlap 0.00)

- Li 2020, *Experimental Cell Research*  
  NLRP10 ablation protects against ischemia/reperfusion-associated brain injury by suppression of neuroinflammation.  
  DOI: 10.1016/j.yexcr.2020.111912
- Li 2020, *Frontiers in Neuroscience*  
  Identification of Blood Circular RNAs as Potential Biomarkers for Acute Ischemic Stroke.  
  DOI: 10.3389/fnins.2020.00081
- grupos: 1 e 3 | semelhança de título: 0.0

**R01336 vs R01388** — shares the author-year key only (title overlap 0.00)

- Li 2020, *Experimental Cell Research*  
  NLRP10 ablation protects against ischemia/reperfusion-associated brain injury by suppression of neuroinflammation.  
  DOI: 10.1016/j.yexcr.2020.111912
- Li 2020, *Journal of Stroke and Cerebrovascular Diseases*  
  Combination of Scalp Acupuncture with Exercise Therapy Effectively Counteracts Ischemic Brain Injury in Rats.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2020.105286
- grupos: 1 e 1 | semelhança de título: 0.0

**R01337 vs R01340** — shares the author-year key only (title overlap 0.00)

- Li 2020, *Frontiers in Neuroscience*  
  Identification of Blood Circular RNAs as Potential Biomarkers for Acute Ischemic Stroke.  
  DOI: 10.3389/fnins.2020.00081
- Li 2020, *Acta Pharmacologica Sinica*  
  Cycloastragenol upregulates SIRT1 expression, attenuates apoptosis and suppresses neuroinflammation after brain ischemia.  
- grupos: 3 e 2 | semelhança de título: 0.0

**R01337 vs R01388** — shares the author-year key only (title overlap 0.00)

- Li 2020, *Frontiers in Neuroscience*  
  Identification of Blood Circular RNAs as Potential Biomarkers for Acute Ischemic Stroke.  
  DOI: 10.3389/fnins.2020.00081
- Li 2020, *Journal of Stroke and Cerebrovascular Diseases*  
  Combination of Scalp Acupuncture with Exercise Therapy Effectively Counteracts Ischemic Brain Injury in Rats.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2020.105286
- grupos: 3 e 1 | semelhança de título: 0.0

**R01340 vs R01388** — shares the author-year key only (title overlap 0.00)

- Li 2020, *Acta Pharmacologica Sinica*  
  Cycloastragenol upregulates SIRT1 expression, attenuates apoptosis and suppresses neuroinflammation after brain ischemia.  
- Li 2020, *Journal of Stroke and Cerebrovascular Diseases*  
  Combination of Scalp Acupuncture with Exercise Therapy Effectively Counteracts Ischemic Brain Injury in Rats.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2020.105286
- grupos: 2 e 1 | semelhança de título: 0.0

**R01346 vs R01526** — shares the author-year key only (title overlap 0.00)

- Xu 2021, *Cellular and Molecular Neurobiology*  
  CD151 Alleviates Early Blood-Brain Barrier Dysfunction After Experimental Focal Brain Ischemia in Rats.  
  DOI: 10.1007/s10571-020-00842-1
- Xu 2021, *CNS Neuroscience & Therapeutics*  
  Ultrastructural studies of the neurovascular unit reveal enhanced endothelial transcytosis in hyperglycemia-enhanced hemorrhagic transformation after stroke  
  DOI: 10.1111/cns.13571
- grupos: 1 e 1 | semelhança de título: 0.0

**R01349 vs R01440** — shares the author-year key only (title overlap 0.00)

- Liang 2021, *Restorative Neurology and Neuroscience*  
  Astragaloside IV regulates the HIF/VEGF/Notch signaling pathway through miRNA-210 to promote angiogenesis after ischemic stroke.  
  DOI: 10.3233/RNN-201001
- Liang 2021, *Journal of Neuroinflammation*  
  TGR5 activation attenuates neuroinflammation via Pellino3 inhibition of caspase-8/NLRP3 after middle cerebral artery occlusion in rats.  
  DOI: 10.1186/s12974-021-02087-1
- grupos: 1 e 4 | semelhança de título: 0.0

**R01354 vs R01473** — shares the author-year key only (title overlap 0.00)

- Wang 2021, *Journal of Cerebral Blood Flow & Metabolism*  
  MicroRNA-30a regulates acute cerebral ischemia-induced blood-brain barrier damage through ZnT4/zinc pathway.  
  DOI: 10.1177/0271678X20926787
- Wang 2021, *Journal of Ethnopharmacology*  
  Autophagy is involved in the neuroprotective effect of nicotiflorin.  
  DOI: 10.1016/j.jep.2021.114279
- grupos: 1 e 2 | semelhança de título: 0.0

**R01354 vs R01518** — shares the author-year key only (title overlap 0.00)

- Wang 2021, *Journal of Cerebral Blood Flow & Metabolism*  
  MicroRNA-30a regulates acute cerebral ischemia-induced blood-brain barrier damage through ZnT4/zinc pathway.  
  DOI: 10.1177/0271678X20926787
- Wang 2021, *Frontiers in Neuroscience*  
  Total Flavonoids of Chuju Decrease Oxidative Stress and Cell Apoptosis in Ischemic Stroke Rats: Network and Experimental Analyses.  
  DOI: 10.3389/fnins.2021.772401
- grupos: 1 e 1 | semelhança de título: 0.0

**R01365 vs R01499** — shares the author-year key only (title overlap 0.00)

- Wu 2021, *Autophagy*  
  BNIP3L/NIX degradation leads to mitophagy deficiency in ischemic brains.  
  DOI: 10.1080/15548627.2020.1802089
- Wu 2021, *Frontiers in Neurology*  
  Integrated Bioinformatics Analysis of Potential mRNA and miRNA Regulatory Networks in Mice With Ischemic Stroke Treated by Electroacupuncture.  
  DOI: 10.3389/fneur.2021.719354
- grupos: 3 e 1 | semelhança de título: 0.0

**R01378 vs R01473** — shares the author-year key only (title overlap 0.00)

- Wang 2021, *Journal of Cerebral Blood Flow & Metabolism*  
  Remote ischemic conditioning enhances oxygen supply to ischemic brain tissue in a mouse model of stroke: Role of elevated 2,3-biphosphoglycerate in erythrocytes.  
  DOI: 10.1177/0271678X20952264
- Wang 2021, *Journal of Ethnopharmacology*  
  Autophagy is involved in the neuroprotective effect of nicotiflorin.  
  DOI: 10.1016/j.jep.2021.114279
- grupos: 2 e 2 | semelhança de título: 0.0

**R01395 vs R01437** — shares the author-year key only (title overlap 0.00)

- Shen 2021, *ACS Chemical Neuroscience*  
  FPS-ZM1 Alleviates Neuroinflammation in Focal Cerebral Ischemia Rats via Blocking Ligand/RAGE/DIAPH1 Pathway.  
  DOI: 10.1021/acschemneuro.0c00530
- Shen 2021, *Life Sciences*  
  Treadmill exercise enhances synaptic plasticity in the ischemic penumbra of MCAO mice by inducing the expression of Camk2a via CYFIP1 upregulation.  
  DOI: 10.1016/j.lfs.2021.119033
- grupos: 1 e 2 | semelhança de título: 0.0

**R01402 vs R01438** — shares the author-year key only (title overlap 0.00)

- Chen 2021, *Biological and Pharmaceutical Bulletin*  
  Artesunate Provides Neuroprotection against Cerebral Ischemia-Reperfusion Injury via the TLR-4/NF-κB Pathway in Rats.  
- Chen 2021, *Free Radical Biology and Medicine*  
  Peroxynitrite activates NLRP3 inflammasome and contributes to hemorrhagic transformation and poor outcome in ischemic stroke with hyperglycemia.  
  DOI: 10.1016/j.freeradbiomed.2021.01.030
- grupos: 1 e 2 | semelhança de título: 0.0

**R01439 vs R01456** — shares the author-year key only (title overlap 0.00)

- Zhang 2021, *Biochemical and Biophysical Research Communications*  
  TMEM59 protects against cerebral ischemic stroke by suppressing pyroptosis and microglial activation.  
  DOI: 10.1016/j.bbrc.2020.09.013
- Zhang 2021, *Neuroimmunomodulation*  
  PKM2 Aggravates Cerebral Ischemia Reperfusion-Induced Neuroinflammation via TLR4/MyD88/TRAF6 Signaling Pathway.  
  DOI: 10.1159/000509710
- grupos: 1 e 1 | semelhança de título: 0.0

**R01443 vs R01621** — shares the author-year key only (title overlap 0.00)

- Ma 2021, *Experimental Brain Research*  
  Investigation of brain damage mechanism in middle cerebral artery occlusion/reperfusion rats based on i-TRAQ quantitative proteomics.  
  DOI: 10.1007/s00221-021-06054-3
- Ma 2021, *Research Square preprint*  
  Endothelial progenitor cell transplantation attenuates synaptic loss associated with enhancing complement receptor 3-dependent microglial/macrophage phagocytosis in ischemic mice.  
  DOI: 10.21203/rs.3.rs-870799/v1
- grupos: 1 e 1 | semelhança de título: 0.0

**R01473 vs R01518** — shares the author-year key only (title overlap 0.00)

- Wang 2021, *Journal of Ethnopharmacology*  
  Autophagy is involved in the neuroprotective effect of nicotiflorin.  
  DOI: 10.1016/j.jep.2021.114279
- Wang 2021, *Frontiers in Neuroscience*  
  Total Flavonoids of Chuju Decrease Oxidative Stress and Cell Apoptosis in Ischemic Stroke Rats: Network and Experimental Analyses.  
  DOI: 10.3389/fnins.2021.772401
- grupos: 2 e 1 | semelhança de título: 0.0

**R01514 vs R01542** — shares the author-year key only (title overlap 0.00)

- He 2022, *Neurotoxicity Research*  
  Interfering TUG1 Attenuates Cerebrovascular Endothelial Apoptosis and Inflammatory injury After Cerebral Ischemia/Reperfusion via TUG1/miR-410/FOXO3 ceRNA Axis.  
  DOI: 10.1007/s12640-021-00446-7
- He 2022, *Neurocritical Care*  
  Timely and Appropriate Administration of Inhaled Argon Provides Better Outcomes for tMCAO Mice: A Controlled, Randomized, and Double-Blind Animal Study.  
  DOI: 10.1007/s12028-022-01448-9
- grupos: 2 e 5 | semelhança de título: 0.0

**R01547 vs R01564** — shares the author-year key only (title overlap 0.00)

- Zhu 2022, *Neurochemical Research*  
  Transcription Factor HEY1 Improves Brain Vascular Endothelial Cell Function and Alleviates Ischemic Stroke by Upregulating NOTCH3.  
  DOI: 10.1007/s11064-022-03544-w
- Zhu 2022, *Pharmacological Research*  
  Ginkgolide B targets and inhibits creatine kinase B to regulate the CCT/TRiC-SK1 axis and exerts pro-angiogenic activity in middle cerebral artery occlusion mice.  
  DOI: 10.1016/j.phrs.2022.106240
- grupos: 3 e 2 | semelhança de título: 0.0

**R01553 vs R01567** — shares the author-year key only (title overlap 0.00)

- Wang 2022, *Metabolic Brain Disease*  
  SAM, a cystathionine beta-synthase activator, promotes hydrogen sulfide to promote neural repair resulting from massive cerebral infarction induced by middle cerebral artery occlusion.  
  DOI: 10.1007/s11011-022-00976-9
- Wang 2022, **  
  Systemically Silencing Long Non-coding RNAs Maclpil With Short Interfering RNA Nanoparticles Alleviates Experimental Ischemic Stroke by Promoting Macrophage Apoptosis and Anti-inflammatory Activation.  
- grupos: 1 e 1 | semelhança de título: 0.0

**R01560 vs R01568** — shares the author-year key only (title overlap 0.00)

- Li 2022, **  
  Naoluo Xintong Decoction Ameliorates Cerebral Ischemia-Reperfusion Injury by Promoting Angiogenesis through Activating the HIF-1α/VEGF Signaling Pathway in Rats.  
- Li 2022, *Journal of Traditional Chinese Medicine*  
  Effcacy-oriented compatibility for Tianma (), Yanlingcao () and Bingpian () on improving cerebral ischemia stroke by network pharmacology and serum pharmacological methods.  
  DOI: 10.19852/j.cnki.jtcm.2022.03.007
- grupos: 1 e 1 | semelhança de título: 0.0

**R01568 vs R01577** — shares the author-year key only (title overlap 0.00)

- Li 2022, *Journal of Traditional Chinese Medicine*  
  Effcacy-oriented compatibility for Tianma (), Yanlingcao () and Bingpian () on improving cerebral ischemia stroke by network pharmacology and serum pharmacological methods.  
  DOI: 10.19852/j.cnki.jtcm.2022.03.007
- Li 2022, *Journal of Neuroinflammation*  
  Intermittent theta-burst stimulation improves motor function by inhibiting neuronal pyroptosis and regulating microglial polarization via TLR4/NFκB/NLRP3 signaling pathway in cerebral ischemic mice.  
  DOI: 10.1186/s12974-022-02501-2
- grupos: 1 e 1 | semelhança de título: 0.0

**R01568 vs R01582** — shares the author-year key only (title overlap 0.00)

- Li 2022, *Journal of Traditional Chinese Medicine*  
  Effcacy-oriented compatibility for Tianma (), Yanlingcao () and Bingpian () on improving cerebral ischemia stroke by network pharmacology and serum pharmacological methods.  
  DOI: 10.19852/j.cnki.jtcm.2022.03.007
- Li 2022, **  
  Luteolin alleviates inflammation and autophagy of hippocampus induced by cerebral ischemia/reperfusion by activating PPAR gamma in rats.  
  DOI: 10.1186/s12906-022-03652-8
- grupos: 1 e 1 | semelhança de título: 0.0

**R01577 vs R01582** — shares the author-year key only (title overlap 0.00)

- Li 2022, *Journal of Neuroinflammation*  
  Intermittent theta-burst stimulation improves motor function by inhibiting neuronal pyroptosis and regulating microglial polarization via TLR4/NFκB/NLRP3 signaling pathway in cerebral ischemic mice.  
  DOI: 10.1186/s12974-022-02501-2
- Li 2022, **  
  Luteolin alleviates inflammation and autophagy of hippocampus induced by cerebral ischemia/reperfusion by activating PPAR gamma in rats.  
  DOI: 10.1186/s12906-022-03652-8
- grupos: 1 e 1 | semelhança de título: 0.0

**R01651 vs R01718** — shares the author-year key only (title overlap 0.00)

- Liu 2023, *European Journal of Pharmacology*  
  Icaritin alleviates cerebral ischemia‒reperfusion injury by regulating NMDA receptors through ERK signaling.  
  DOI: 10.1016/j.ejphar.2023.175492
- Liu 2023, *eBioMedicine*  
  Plasma metabolomic profiling of patients with transient ischemic attack reveals positive role of neutrophils in ischemic tolerance.  
  DOI: 10.1016/j.ebiom.2023.104845
- grupos: 3 e 5 | semelhança de título: 0.0

**R01660 vs R01687** — shares the author-year key only (title overlap 0.00)

- Liu 2023, *Molecular Neurobiology*  
  Extracellular Vesicles Derived from Bone Mesenchymal Stem Cells Carrying circ_0000075 Relieves Cerebral Ischemic Injury by Competitively Inhibiting miR-218-5p and Up-regulating E3 Ubiquitin Ligase SMURF2.  
  DOI: 10.1007/s12035-022-03192-9
- Liu 2023, *Neuroscience*  
  Downregulated Phosphoglycerate Kinase 1 Attenuates Cerebral Ischemia-Reperfusion Injury by Reversing Neuroinflammation and Oxidative Stress through the Nuclear Factor Erythroid 2 Related Factor 2/ARE Pathway.  
  DOI: 10.1016/j.neuroscience.2023.05.019
- grupos: 2 e 2 | semelhança de título: 0.0

**R01660 vs R01718** — shares the author-year key only (title overlap 0.00)

- Liu 2023, *Molecular Neurobiology*  
  Extracellular Vesicles Derived from Bone Mesenchymal Stem Cells Carrying circ_0000075 Relieves Cerebral Ischemic Injury by Competitively Inhibiting miR-218-5p and Up-regulating E3 Ubiquitin Ligase SMURF2.  
  DOI: 10.1007/s12035-022-03192-9
- Liu 2023, *eBioMedicine*  
  Plasma metabolomic profiling of patients with transient ischemic attack reveals positive role of neutrophils in ischemic tolerance.  
  DOI: 10.1016/j.ebiom.2023.104845
- grupos: 2 e 5 | semelhança de título: 0.0

**R01661 vs R01715** — shares the author-year key only (title overlap 0.00)

- Li 2023, *Stroke*  
  MicroRNA-210 Downregulates TET2 (Ten-Eleven Translocation Methylcytosine Dioxygenase 2) and Contributes to Neuroinflammation in Ischemic Stroke of Adult Mice.  
  DOI: 10.1161/STROKEAHA.122.041651
- Li 2023, *Neurochemistry International*  
  DJ-1 inhibits ferroptosis in cerebral ischemia-reperfusion via ATF4/HSPA5 pathway  
  DOI: 10.1016/j.neuint.2023.105628
- grupos: 2 e 2 | semelhança de título: 0.0

**R01687 vs R01718** — shares the author-year key only (title overlap 0.00)

- Liu 2023, *Neuroscience*  
  Downregulated Phosphoglycerate Kinase 1 Attenuates Cerebral Ischemia-Reperfusion Injury by Reversing Neuroinflammation and Oxidative Stress through the Nuclear Factor Erythroid 2 Related Factor 2/ARE Pathway.  
  DOI: 10.1016/j.neuroscience.2023.05.019
- Liu 2023, *eBioMedicine*  
  Plasma metabolomic profiling of patients with transient ischemic attack reveals positive role of neutrophils in ischemic tolerance.  
  DOI: 10.1016/j.ebiom.2023.104845
- grupos: 2 e 5 | semelhança de título: 0.0

**R01710 vs R01715** — shares the author-year key only (title overlap 0.00)

- Li 2023, *Advanced Healthcare Materials*  
  Near Infrared Emissive Lanthanide Luminescence Nanoparticle Used in Early Diagnosis and Brain Temperature Detection for Ischemic Stroke.  
  DOI: 10.1002/adhm.202302276
- Li 2023, *Neurochemistry International*  
  DJ-1 inhibits ferroptosis in cerebral ischemia-reperfusion via ATF4/HSPA5 pathway  
  DOI: 10.1016/j.neuint.2023.105628
- grupos: 4 e 2 | semelhança de título: 0.0

**R01730 vs R01778** — shares the author-year key only (title overlap 0.00)

- Liu 2024, *Neurochemical Research*  
  Transplantation of Neural Stem Cells-Overexpressed Ku70 Improves Neurological Deficits in a Mice Model of Cerebral Ischemia Stroke.  
  DOI: 10.1007/s11064-023-04065-w
- Liu 2024, *Phytomedicine*  
  Baicalin attenuates neuronal damage associated with SDH activation and PDK2-PDH axis dysfunction in early reperfusion.  
  DOI: 10.1016/j.phymed.2024.155570
- grupos: 1 e 1 | semelhança de título: 0.0

**R01752 vs R01778** — shares the author-year key only (title overlap 0.00)

- Liu 2024, *Experimental Neurology*  
  ALKBH5 protects against stroke by reducing endoplasmic reticulum stress-dependent inflammation injury via the STAT5/PERK/EIF2α/CHOP signaling pathway in an m6A-YTHDF1-dependent manner  
  DOI: 10.1016/j.expneurol.2023.114629
- Liu 2024, *Phytomedicine*  
  Baicalin attenuates neuronal damage associated with SDH activation and PDK2-PDH axis dysfunction in early reperfusion.  
  DOI: 10.1016/j.phymed.2024.155570
- grupos: 2 e 1 | semelhança de título: 0.0

**R01758 vs R01777** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Biomedicines*  
  Systemic Characterization of the Gut Microbiota Profile after Single Mild Ischemic Stroke and Recurrent Stroke in Mice.  
  DOI: 10.3390/biomedicines12010195
- Wang 2024, *Journal of Toxicology and Environmental Health, Part A*  
  The protective effect and mechanism of glycosides of cistanche deserticola on rats in middle cerebral artery occlusion (MCAO) model.  
  DOI: 10.1080/15287394.2024.2337365
- grupos: 2 e 1 | semelhança de título: 0.0

**R01758 vs R01780** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Biomedicines*  
  Systemic Characterization of the Gut Microbiota Profile after Single Mild Ischemic Stroke and Recurrent Stroke in Mice.  
  DOI: 10.3390/biomedicines12010195
- Wang 2024, *Heliyon*  
  Protein inhibitor of activated STAT1 (PIAS1) alleviates cerebral infarction and inflammation after cerebral ischemia in rats.  
  DOI: 10.1016/j.heliyon.2024.e24743
- grupos: 2 e 2 | semelhança de título: 0.0

**R01758 vs R01782** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Biomedicines*  
  Systemic Characterization of the Gut Microbiota Profile after Single Mild Ischemic Stroke and Recurrent Stroke in Mice.  
  DOI: 10.3390/biomedicines12010195
- Wang 2024, *Journal of Neuroimmunology*  
  MiR-24-3p enhances the Treg/Th17 balance to improve cerebral ischemic injury by suppressing acetyl-CoA carboxylase 1 expression.  
  DOI: 10.1016/j.jneuroim.2024.578344
- grupos: 2 e 1 | semelhança de título: 0.0

**R01764 vs R01789** — shares the author-year key only (title overlap 0.00)

- Zhu 2024, *Gene*  
  MSCs-derived exosomes containing miR-486-5p attenuate cerebral ischemia and reperfusion (I/R) injury.  
  DOI: 10.1016/j.gene.2024.148262
- Zhu 2024, *Brain Research*  
  Inactivation of cGAS signaling pathway mediated by TDP-43 deficiency protects microglia from hypoxia/reoxygenation induced injury.  
  DOI: 10.1016/j.brainres.2024.148999
- grupos: 1 e 2 | semelhança de título: 0.0

**R01767 vs R01778** — shares the author-year key only (title overlap 0.00)

- Liu 2024, *Journal of Pharmaceutical and Biomedical Analysis*  
  Pharmacodynamics and mechanism of Erigeron breviscapus granules in the treatment of ischemic stroke in mice by regulating sphingolipid metabolism based on metabolomics.  
  DOI: 10.1016/j.jpba.2024.116058
- Liu 2024, *Phytomedicine*  
  Baicalin attenuates neuronal damage associated with SDH activation and PDK2-PDH axis dysfunction in early reperfusion.  
  DOI: 10.1016/j.phymed.2024.155570
- grupos: 1 e 1 | semelhança de título: 0.0

**R01777 vs R01780** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Journal of Toxicology and Environmental Health, Part A*  
  The protective effect and mechanism of glycosides of cistanche deserticola on rats in middle cerebral artery occlusion (MCAO) model.  
  DOI: 10.1080/15287394.2024.2337365
- Wang 2024, *Heliyon*  
  Protein inhibitor of activated STAT1 (PIAS1) alleviates cerebral infarction and inflammation after cerebral ischemia in rats.  
  DOI: 10.1016/j.heliyon.2024.e24743
- grupos: 1 e 2 | semelhança de título: 0.0

**R01777 vs R01782** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Journal of Toxicology and Environmental Health, Part A*  
  The protective effect and mechanism of glycosides of cistanche deserticola on rats in middle cerebral artery occlusion (MCAO) model.  
  DOI: 10.1080/15287394.2024.2337365
- Wang 2024, *Journal of Neuroimmunology*  
  MiR-24-3p enhances the Treg/Th17 balance to improve cerebral ischemic injury by suppressing acetyl-CoA carboxylase 1 expression.  
  DOI: 10.1016/j.jneuroim.2024.578344
- grupos: 1 e 1 | semelhança de título: 0.0

**R01777 vs R01844** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Journal of Toxicology and Environmental Health, Part A*  
  The protective effect and mechanism of glycosides of cistanche deserticola on rats in middle cerebral artery occlusion (MCAO) model.  
  DOI: 10.1080/15287394.2024.2337365
- Wang 2024, *Molecular Medicine*  
  Triolein alleviates ischemic stroke brain injury by regulating autophagy and inflammation through the AKT/mTOR signaling pathway.  
  DOI: 10.1186/s10020-024-00995-5
- grupos: 1 e 2 | semelhança de título: 0.0

**R01778 vs R01798** — shares the author-year key only (title overlap 0.00)

- Liu 2024, *Phytomedicine*  
  Baicalin attenuates neuronal damage associated with SDH activation and PDK2-PDH axis dysfunction in early reperfusion.  
  DOI: 10.1016/j.phymed.2024.155570
- Liu 2024, *Neuroscience*  
  Moxibustion Promoted Axonal Regeneration and Improved Learning and Memory of Post-stroke Cognitive Impairment by Regulating PI3K/AKt and TACC3.  
  DOI: 10.1016/j.neuroscience.2024.05.027
- grupos: 1 e 2 | semelhança de título: 0.0

**R01780 vs R01782** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Heliyon*  
  Protein inhibitor of activated STAT1 (PIAS1) alleviates cerebral infarction and inflammation after cerebral ischemia in rats.  
  DOI: 10.1016/j.heliyon.2024.e24743
- Wang 2024, *Journal of Neuroimmunology*  
  MiR-24-3p enhances the Treg/Th17 balance to improve cerebral ischemic injury by suppressing acetyl-CoA carboxylase 1 expression.  
  DOI: 10.1016/j.jneuroim.2024.578344
- grupos: 2 e 1 | semelhança de título: 0.0

**R01782 vs R01844** — shares the author-year key only (title overlap 0.00)

- Wang 2024, *Journal of Neuroimmunology*  
  MiR-24-3p enhances the Treg/Th17 balance to improve cerebral ischemic injury by suppressing acetyl-CoA carboxylase 1 expression.  
  DOI: 10.1016/j.jneuroim.2024.578344
- Wang 2024, *Molecular Medicine*  
  Triolein alleviates ischemic stroke brain injury by regulating autophagy and inflammation through the AKT/mTOR signaling pathway.  
  DOI: 10.1186/s10020-024-00995-5
- grupos: 1 e 2 | semelhança de título: 0.0

**R01790 vs R01811** — shares the author-year key only (title overlap 0.00)

- Zhang 2024, *Acupuncture Research (Zhen Ci Yan Jiu)*  
  Electro-scalp acupuncture regulates the expression of CYP27a1/b1, CYP24a and related inflammatory cytokines in ischemic cortex of rats with middle cerebral artery occlusion.  
  DOI: 10.13702/j.1000-0607.20221351
- Zhang 2024, *Biomedicine & Pharmacotherapy*  
  AD16 attenuates neuroinflammation induced by cerebral ischemia through down-regulating astrocytes A1 polarization.  
  DOI: 10.1016/j.biopha.2024.117209
- grupos: 1 e 1 | semelhança de título: 0.0

**R01790 vs R01815** — shares the author-year key only (title overlap 0.00)

- Zhang 2024, *Acupuncture Research (Zhen Ci Yan Jiu)*  
  Electro-scalp acupuncture regulates the expression of CYP27a1/b1, CYP24a and related inflammatory cytokines in ischemic cortex of rats with middle cerebral artery occlusion.  
  DOI: 10.13702/j.1000-0607.20221351
- Zhang 2024, *NeuroMolecular Medicine*  
  Activation of GPR30 Ameliorates Cerebral Ischemia-Reperfusion Injury by Suppressing Ferroptosis Through Nrf2/GPX4 Signaling Pathway.  
  DOI: 10.1007/s12017-024-08801-5
- grupos: 1 e 2 | semelhança de título: 0.0

**R01800 vs R01816** — shares the author-year key only (title overlap 0.00)

- Li 2024, *Chinese Journal of Integrative Medicine*  
  Neuroprotective Effect and Mechanism of Tanreqing Injection on Ischemic Stroke: Insights from Network Pharmacology and in vivo Experiments.  
  DOI: 10.1007/s11655-024-3910-6
- Li 2024, *Heliyon*  
  Electroacupuncture protects against cerebral ischemia-reperfusion injury through mitochondrial dynamics.  
  DOI: 10.1016/j.heliyon.2024.e34986
- grupos: 1 e 1 | semelhança de título: 0.0

**R01811 vs R01817** — shares the author-year key only (title overlap 0.00)

- Zhang 2024, *Biomedicine & Pharmacotherapy*  
  AD16 attenuates neuroinflammation induced by cerebral ischemia through down-regulating astrocytes A1 polarization.  
  DOI: 10.1016/j.biopha.2024.117209
- Zhang 2024, *Journal of Stroke and Cerebrovascular Diseases*  
  The effects and significance of Dicyclopentadiene on the expression of Intersectin-1 after cerebral ischemia-reperfusion in rats.  
  DOI: 10.1016/j.jstrokecerebrovasdis.2024.107776
- grupos: 1 e 1 | semelhança de título: 0.0

**R01816 vs R01861** — shares the author-year key only (title overlap 0.00)

- Li 2024, *Heliyon*  
  Electroacupuncture protects against cerebral ischemia-reperfusion injury through mitochondrial dynamics.  
  DOI: 10.1016/j.heliyon.2024.e34986
- Li 2024, *Chinese Journal of Experimental Traditional Medical Formulae*  
  Rehmanniae Radix Praeparata Improves Neurological Function of Ischemic Stroke Rats by Inhibiting Autophagy and Ferroptosis  
  DOI: 10.13422/j.cnki.syfjx.20231317
- grupos: 1 e 1 | semelhança de título: 0.0

**R01816 vs R01865** — shares the author-year key only (title overlap 0.00)

- Li 2024, *Heliyon*  
  Electroacupuncture protects against cerebral ischemia-reperfusion injury through mitochondrial dynamics.  
  DOI: 10.1016/j.heliyon.2024.e34986
- Li 2024, *Physiological Research*  
  Ginsenoside-MC1 Alleviates Stroke by Modulating AMPK/SIRT1 Pathway in a Rat Model  
  DOI: 10.33549/physiolres.935263
- grupos: 1 e 1 | semelhança de título: 0.0

**R01830 vs R01938** — shares the author-year key only (title overlap 0.00)

- Liu 2025, *Applied Biochemistry and Biotechnology*  
  Electro-acupuncture Suppresses Ferroptosis to Alleviate Cerebral Ischemia-Reperfusion Injury Through KAT3B-Mediated Succinylation of ACSL4.  
  DOI: 10.1007/s12010-024-05063-6
- Liu 2025, *Chemistry & Biodiversity*  
  Deciphering the Pharmacological Mechanism of Huayu Jiedu Formula in Acute Cerebral Infarction by Ultra-High-Performance Liquid Chromatography-Quadrupole-Exactive-Mass Spectrometry, Network Pharmacology, and Experimental Validation.  
  DOI: 10.1002/cbdv.202501114
- grupos: 1 e 1 | semelhança de título: 0.0

**R01830 vs R01983** — shares the author-year key only (title overlap 0.00)

- Liu 2025, *Applied Biochemistry and Biotechnology*  
  Electro-acupuncture Suppresses Ferroptosis to Alleviate Cerebral Ischemia-Reperfusion Injury Through KAT3B-Mediated Succinylation of ACSL4.  
  DOI: 10.1007/s12010-024-05063-6
- Liu 2025, *Journal of Traditional Chinese Medical Sciences*  
  Ginkgo biloba extract EGb761 mitigates ischemic stroke via metabolic pathway modulation  
  DOI: 10.1016/j.jtcms.2024.10.001
- grupos: 1 e 1 | semelhança de título: 0.0

**R01913 vs R01927** — shares the author-year key only (title overlap 0.00)

- Xu 2025, *Neurochemical Research*  
  Dragon's Blood Modulates Disulfidptosis-Related Genes to Alleviate Ischemic Brain Injury in Mice.  
  DOI: 10.1007/s11064-025-04428-5
- Xu 2025, *American Journal of Translational Research*  
  Electroacupuncture attenuated cerebral ischemia injury correlated with increased glucose consumption and elevated hippocampal GLUT1/3 expression.  
  DOI: 10.62347/JESQ9191
- grupos: 2 e 1 | semelhança de título: 0.0

**R01913 vs R01935** — shares the author-year key only (title overlap 0.00)

- Xu 2025, *Neurochemical Research*  
  Dragon's Blood Modulates Disulfidptosis-Related Genes to Alleviate Ischemic Brain Injury in Mice.  
  DOI: 10.1007/s11064-025-04428-5
- Xu 2025, *Physiological Reports*  
  Conditional neuronal deletion of microRNA-141/200c cluster, but not microRNA-181a/b-1 cluster, is protective against experimental stroke in male mice.  
  DOI: 10.14814/phy2.70505
- grupos: 2 e 2 | semelhança de título: 0.0

**R01927 vs R01935** — shares the author-year key only (title overlap 0.00)

- Xu 2025, *American Journal of Translational Research*  
  Electroacupuncture attenuated cerebral ischemia injury correlated with increased glucose consumption and elevated hippocampal GLUT1/3 expression.  
  DOI: 10.62347/JESQ9191
- Xu 2025, *Physiological Reports*  
  Conditional neuronal deletion of microRNA-141/200c cluster, but not microRNA-181a/b-1 cluster, is protective against experimental stroke in male mice.  
  DOI: 10.14814/phy2.70505
- grupos: 1 e 2 | semelhança de título: 0.0

**R01938 vs R01941** — shares the author-year key only (title overlap 0.00)

- Liu 2025, *Chemistry & Biodiversity*  
  Deciphering the Pharmacological Mechanism of Huayu Jiedu Formula in Acute Cerebral Infarction by Ultra-High-Performance Liquid Chromatography-Quadrupole-Exactive-Mass Spectrometry, Network Pharmacology, and Experimental Validation.  
  DOI: 10.1002/cbdv.202501114
- Liu 2025, *Brain and Behavior*  
  Comprehensive Transcriptomic Analysis of Brain Tissues From the Infarcted Area of MCAO Rats Revealed That Acupuncture Attenuates Brain Injury via the Complement System.  
  DOI: 10.1002/brb3.70740
- grupos: 1 e 1 | semelhança de título: 0.0

**R01938 vs R01983** — shares the author-year key only (title overlap 0.00)

- Liu 2025, *Chemistry & Biodiversity*  
  Deciphering the Pharmacological Mechanism of Huayu Jiedu Formula in Acute Cerebral Infarction by Ultra-High-Performance Liquid Chromatography-Quadrupole-Exactive-Mass Spectrometry, Network Pharmacology, and Experimental Validation.  
  DOI: 10.1002/cbdv.202501114
- Liu 2025, *Journal of Traditional Chinese Medical Sciences*  
  Ginkgo biloba extract EGb761 mitigates ischemic stroke via metabolic pathway modulation  
  DOI: 10.1016/j.jtcms.2024.10.001
- grupos: 1 e 1 | semelhança de título: 0.0

**R01941 vs R01983** — shares the author-year key only (title overlap 0.00)

- Liu 2025, *Brain and Behavior*  
  Comprehensive Transcriptomic Analysis of Brain Tissues From the Infarcted Area of MCAO Rats Revealed That Acupuncture Attenuates Brain Injury via the Complement System.  
  DOI: 10.1002/brb3.70740
- Liu 2025, *Journal of Traditional Chinese Medical Sciences*  
  Ginkgo biloba extract EGb761 mitigates ischemic stroke via metabolic pathway modulation  
  DOI: 10.1016/j.jtcms.2024.10.001
- grupos: 1 e 1 | semelhança de título: 0.0

