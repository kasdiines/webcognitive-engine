# Corpus thématique

## Thème

**La transition énergétique en France : scénarios 2050, programmation 2026-2035 et bilan électrique 2025.**

Thème unique et délimité, premier exemple suggéré par la fiche du projet. Les documents se répondent entre eux et permettent des questions chiffrées vérifiables. Trois sous-groupes :

- **Scénarios prospectifs** (15) : RTE (Futurs énergétiques 2050), ADEME (Transition(s) 2050), association négaWatt (scénario 2022) et leurs commentaires.
- **Programmation (PPE 3)** (10) : la programmation pluriannuelle de l'énergie 2026-2035 et les réactions de la presse, de juristes et du Sénat.
- **Bilan électrique 2025** (7) : les publications de RTE sur la production, la consommation et les exportations.

Les sources mêlent documents officiels, documents d'associations, presse spécialisée et réponses parlementaires. C'est utile pour un moteur de recherche : des documents d'origines différentes peuvent se contredire ou employer des définitions différentes (voir les pièges dans `docs/questions_validation.md`).

## Hétérogénéité des formats

Répartition : **17 PDF, 7 HTML, 5 DOCX, 3 TXT** (32 documents, au-dessus du minimum de 30).

| Format | Comment l'obtenir |
|---|---|
| PDF | Télécharger directement le fichier depuis le lien |
| HTML | Navigateur : « Enregistrer sous… » > page web, HTML seulement |
| DOCX | Le n° 25 se télécharge tel quel ; pour les autres, copier le texte de la page dans Word puis enregistrer en `.docx` |
| TXT | Copier le texte de la page dans un fichier `.txt` |

## Liste des sources

Même liste dans `data/corpus_manifest.csv` (colonne `statut` à mettre à jour : à collecter, collecté, vérifié). La colonne « Remarque » signale ce que l'on a déjà constaté ou ce qu'il faudra contrôler dans le texte extrait.

| # | Groupe | Titre | Source | Date | Format | Fichier | Remarque |
|---|---|---|---|---|---|---|---|
| 01 | Scénarios prospectifs | [Actualisation des Futurs énergétiques 2050 : consultation publique, synthèse](https://assets.rte-france.com/prod/public/2026-04/RTE-Reactualisation-FE-2050-consultation-publique-2026-synthese.pdf) | RTE | 2026-04-03 | pdf | `01_rte_actualisation-des-futurs-ene.pdf` | Testé : texte propre ; lignes coupées et quelques mots collés |
| 02 | Scénarios prospectifs | [Transition(s) 2050 : synthèse](https://www.ort.bourgogne-franche-comte.developpement-durable.gouv.fr/IMG/pdf/transitions2050-synthese.pdf) | ADEME | 2021 | pdf | `02_ademe_transition-s-2050-synthese.pdf` | Mise en page en colonnes : extraction à contrôler |
| 03 | Scénarios prospectifs | [Synthèse de la réunion Hauts-de-France, concertation sur le mix énergétique](https://www.hauts-de-france.developpement-durable.gouv.fr/IMG/pdf/2022-11-14_synthese_reunion_hauts-de-france_tour_de_france_concertation_mix_energetique_validee.pdf) | Ministère de la Transition écologique | 2022-11-14 | pdf | `03_ministere-de-la-tr_synthese-de-la-reunion-hauts.pdf` |  |
| 04 | Programmation (PPE 3) | [Programmation pluriannuelle de l'énergie 2026-2035 (annexe au décret du 12 février 2026, version illustrée)](https://www.connaissancedesenergies.org/sites/connaissancedesenergies.org/files/pdf-actualites/dae_20260213_0003_0001.pdf) | Gouvernement | 2026-02-13 | pdf | `04_gouvernement_programmation-pluriannuelle.pdf` | Mise en page illustrée : extraction à contrôler |
| 05 | Bilan électrique 2025 | [Bilan électrique 2025 : premières tendances](https://assets.rte-france.com/analyse-et-donnees/2026-01/2026-01-02-bilan-electrique-2025-premieres-tendances.pdf) | RTE | 2026-01-02 | pdf | `05_rte_bilan-electrique-2025-premie.pdf` | Chiffres provisoires (astérisques) |
| 06 | Bilan électrique 2025 | [Bilan électrique 2025 : rapport complet](https://assets.rte-france.com/analyse-et-donnees/2026-03/BE2025%20-%20Rapport%20Complet.pdf) | RTE | 2026-03 | pdf | `06_rte_bilan-electrique-2025-rappor.pdf` | Long document (plus de 140 pages) |
| 07 | Bilan électrique 2025 | [Bilan électrique 2025 : principaux résultats](https://assets.rte-france.com/prod/public/2026-02/Bilan-electrique-2025-principaux-resultats.pdf) | RTE | 2026-02 | pdf | `07_rte_bilan-electrique-2025-princi.pdf` |  |
| 08 | Bilan électrique 2025 | [Perspectives pour le système électrique, hiver 2025-2026](https://assets.rte-france.com/prod/public/2025-12/2025-12-09-perspectives-systeme-electrique.pdf) | RTE | 2025-12-09 | pdf | `08_rte_perspectives-pour-le-systeme.pdf` |  |
| 09 | Bilan électrique 2025 | [Bilan du premier semestre 2025 et perspectives](https://assets.rte-france.com/analyse-et-donnees/2025-07/Bilan%20du%20premier%20semestre%202025.pdf) | RTE | 2025-07 | pdf | `09_rte_bilan-du-premier-semestre-20.pdf` |  |
| 10 | Bilan électrique 2025 | [Fiche presse : Bilan électrique 2025, Auvergne-Rhône-Alpes](https://assets.rte-france.com/prod/public/2026-06/2026-06-15-fiche-presse-bilan-electrique-aura.pdf) | RTE | 2026-06-15 | pdf | `10_rte_fiche-presse-bilan-electriqu.pdf` |  |
| 11 | Scénarios prospectifs | [Scénario négaWatt 2022 : rapport complet, partie 4 (le scénario en détail)](https://negawatt.org/IMG/pdf/scenario-negawatt-2022-rapport-complet-partie4.pdf) | Association négaWatt | 2021-10 | pdf | `11_association-negawa_scenario-negawatt-2022-rappo.pdf` | Tables des matières avec points de suite |
| 12 | Scénarios prospectifs | [Un nouveau scénario au cœur des transitions sociétales (communiqué)](https://negawatt.org/IMG/pdf/211019_cp_un-nouveau-scenario-au-coeur-des-transitions-societales.pdf) | Association négaWatt | 2021-10-19 | pdf | `12_association-negawa_un-nouveau-scenario-au-cur-d.pdf` |  |
| 13 | Scénarios prospectifs | [Scénario négaWatt 2022 : diaporama de présentation](https://negawatt.org/IMG/pdf/211026_diaporama_scenario-negawatt_2022.pdf) | Association négaWatt | 2021-10-26 | pdf | `13_association-negawa_scenario-negawatt-2022-diapo.pdf` | Diapositives : texte très fragmenté |
| 14 | Scénarios prospectifs | [Pour atteindre la neutralité carbone en 2050, l'ADEME propose quatre scénarios (compte rendu)](https://ecole.org/L/download-seance-cr/1720) | École de Paris du management |  | pdf | `14_ecole-de-paris-du_pour-atteindre-la-neutralite.pdf` |  |
| 15 | Programmation (PPE 3) | [Les ambitions du solaire (Le Journal des Entreprises, Région Sud)](https://www.syndicat-energies-renouvelables.fr/wp-content/uploads/2026/05/Journal-des-Entreprises-Region-Sud-01-04-2026-Pages-484950515253.pdf) | Le Journal des Entreprises | 2026-04-01 | pdf | `15_le-journal-des-ent_les-ambitions-du-solaire-le.pdf` | Coupure de presse en colonnes : extraction à contrôler |
| 16 | Programmation (PPE 3) | [La Tribune, pages 16-17 consacrées à la PPE](https://www.syndicat-energies-renouvelables.fr/wp-content/uploads/2026/02/La-Tribune-13-02-2026-Pages-1617.pdf) | La Tribune | 2026-02-13 | pdf | `16_la-tribune_la-tribune-pages-16-17-consa.pdf` | Coupure de presse en colonnes : extraction à contrôler |
| 17 | Programmation (PPE 3) | [Énergie : une feuille de route 2026-2035 à l'avenir incertain (Les Cahiers de la Gazette)](https://www.seban-associes.avocat.fr/wp-content/uploads/2026/06/Marianne-Hauton-Energie-une-feuille-de-route-2026-2035-a-olavenir-incertain-Les-cahiers-de-la-gazette.pdf) | Marianne Hauton | 2026-06 | pdf | `17_marianne-hauton_energie-une-feuille-de-route.pdf` |  |
| 18 | Scénarios prospectifs | [Neutralité carbone : les quatre scénarios de « transition(s) » de l'Ademe pour 2050](https://www.banquedesterritoires.fr/neutralite-carbone-les-quatre-scenarios-de-transitions-de-lademe-pour-2050) | Localtis / Banque des Territoires | 2021-11-30 | html | `18_localtis-banque-de_neutralite-carbone-les-quatr.html` | Testé : menu de navigation de plusieurs centaines de liens avant l'article |
| 19 | Scénarios prospectifs | [Futur énergétique de la France : nucléaire et renouvelables, le « en même temps » de RTE](https://www.banquedesterritoires.fr/futur-energetique-de-la-france-nucleaire-et-renouvelables-le-en-meme-temps-de-rte) | Localtis / Banque des Territoires | 2021-10-25 | html | `19_localtis-banque-de_futur-energetique-de-la-fran.html` | Même gabarit que le précédent |
| 20 | Scénarios prospectifs | [Les Futurs énergétiques 2050 de RTE en infographies](https://www.connaissancedesenergies.org/les-futurs-energetiques-2050-de-rte-en-infographies-211025) | Connaissance des énergies | 2021-10-25 | html | `20_connaissance-des-e_les-futurs-energetiques-2050.html` | Légendes d'images à filtrer |
| 21 | Scénarios prospectifs | [« Transition(s) 2050 » : ce que l'Ademe imagine pour atteindre la neutralité carbone](https://maire-info.com/transitions-2050-ce-que-lademe-imagine-pour-atteindre-la-neutralite-carbone-article-25884) | Maire-info | 2021 | html | `21_maire-info_transition-s-2050-ce-que-l-a.html` |  |
| 22 | Programmation (PPE 3) | [La feuille de route énergétique nationale 2026-2035 enfin dévoilée : publication de la PPE 3](https://www.seban-associes.avocat.fr/?p=127963) | Seban & Associés | 2026 | html | `22_seban-associes_la-feuille-de-route-energeti.html` |  |
| 23 | Programmation (PPE 3) | [Énergies : la programmation arrive enfin par décret](https://www.techniques-ingenieur.fr/actualite/articles/energies-la-programmation-arrive-enfin-par-decret-155776/amp) | Techniques de l'ingénieur | 2026-02 | html | `23_techniques-de-l-in_energies-la-programmation-ar.html` |  |
| 24 | Programmation (PPE 3) | [PPE 3 : la nouvelle feuille de route énergétique 2025-2035](https://ekwateur.fr/blog/marche-de-lenergie-pour-les-pros/ppe-3/) | Ekwateur | 2026 | html | `24_ekwateur_ppe-3-la-nouvelle-feuille-de.html` |  |
| 25 | Scénarios prospectifs | [Présentation du scénario négaWatt et de l'association](https://negawatt.org/IMG/docx/220307_presentation_intervention-association.docx) | Association négaWatt | 2022-03-07 | docx | `25_association-negawa_presentation-du-scenario-neg.docx` | Fichier Word natif : à télécharger tel quel |
| 26 | Programmation (PPE 3) | [PPE 3 : objectifs par filière 2023-2030-2035](https://www.les-energies-renouvelables.eu/?p=28280) | Les-energies-renouvelables.eu | 2026 | docx | `26_les-energies-renou_ppe-3-objectifs-par-filiere.docx` | À copier dans Word (tableaux à conserver) |
| 27 | Bilan électrique 2025 | [La France bat un record historique, mais un obstacle persiste](https://www.hellowatt.fr/blog/france-record-historique-obstacle/) | Hellowatt | 2026-02-26 | docx | `27_hellowatt_la-france-bat-un-record-hist.docx` | À copier dans Word |
| 28 | Scénarios prospectifs | [Un avenir sans nucléaire est possible, selon négaWatt](https://reporterre.net/Un-avenir-sans-nucleaire-est-possible-selon-Negawatt) | Reporterre | 2021-10 | docx | `28_reporterre_un-avenir-sans-nucleaire-est.docx` | À copier dans Word |
| 29 | Scénarios prospectifs | [Élection présidentielle : l'association négaWatt présente ses propositions](https://www.connaissancedesenergies.org/election-presidentielle-lassociation-negawatt-presente-ses-propositions-220128) | Connaissance des énergies | 2022-01 | docx | `29_connaissance-des-e_election-presidentielle-l-as.docx` | À copier dans Word |
| 30 | Programmation (PPE 3) | [Question écrite n° 07621 (H. Maurey) et réponse du ministère du 16/07/2026](https://www.senat.fr/questions/base/2026/qSEQ260207621.html) | Sénat | 2026-07-16 | txt | `30_senat_question-ecrite-n-07621-h-ma.txt` | À copier dans un .txt |
| 31 | Programmation (PPE 3) | [Question écrite n° 08724 (H. Maurey) et réponse du ministère du 16/07/2026](https://www.senat.fr/questions/base/2026/qSEQ260508724.html) | Sénat | 2026-07-16 | txt | `31_senat_question-ecrite-n-08724-h-ma.txt` | À copier dans un .txt |
| 32 | Scénarios prospectifs | [ADEME carbon neutrality scenarios (page de référence, en anglais)](https://www.enerdata.net/about-us/references/ademe-carbon-neutrality-scenarios.html) | Enerdata |  | txt | `32_enerdata_ademe-carbon-neutrality-scen.txt` | Document en anglais : teste la détection de langue |

## Audit manuel avant tout code

Avant de lancer le pipeline, ouvrir chaque fichier collecté et vérifier :

1. le texte est complet (pas de page tronquée) ;
2. le fichier est lisible (pas de PDF scanné ni de page vide) ;
3. au moins un passage précis ou un chiffre clé est repéré pour les questions de validation.

Les documents sont des publications publiques utilisées en local pour un travail pédagogique. Les fichiers eux-mêmes ne sont pas versionnés par défaut (voir `.gitignore`).
