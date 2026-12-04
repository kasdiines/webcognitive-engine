# WebCognitive Engine : déroulé du projet, étape par étape

**Auteure :** KASDI Inès, M2 THYP, Université Paris 8 · **Encadrant :** Nasreddine BOUHAÏ
**Dépôt :** https://github.com/kasdiines/webcognitive-engine

WebCognitive Engine est un assistant documentaire local, en français, sur la transition énergétique en France. Il retrouve les passages pertinents d'un corpus de 30 documents, puis un modèle de langage rédige la réponse à partir d'eux et cite ses sources (principe du RAG).

## Vue d'ensemble

| Étape | Ce qui a été fait | Résultat |
|---|---|---|
| 1 | Cadrage, corpus, questions de validation | 30 documents, 10 questions |
| 2 | Ingestion et nettoyage | 1 JSON propre par document |
| 3 | Découpage en segments | 6 532 segments |
| 4 | Embeddings | vecteurs de 384 dimensions |
| 5 | Base vectorielle et recherche | ChromaDB, top 5 |
| 6 | Génération, API, interface de chat | chat fonctionnel |
| 7 | Analyse du corpus, tableau de bord | page `/analytics` |
| 8 | Recette, README, Git | 4/15 validées, dépôt GitHub |
| Après | Corrections finales | voir la dernière section |

## Étape 1. Cadrage

- Choix de la thématique : la transition énergétique en France.
- Constitution d'un corpus de 30 documents (17 PDF, 7 pages web, 4 Word, 2 texte) : RTE, ADEME, négaWatt, ministère, PPE 3, presse spécialisée. La liste est dans `data/corpus_manifest.csv`.
- Définition de 10 questions de validation, dont 3 pièges (valeurs contradictoires entre documents). Elles servent de référence pour juger le système.

## Étape 2. Ingestion et nettoyage (`src/ingestion`)

Le script lit chaque document selon son format et produit un fichier JSON propre par document (texte et métadonnées).

- `download.py` : télécharge les documents du manifeste.
- `parsers.py` : extrait le texte (trois lecteurs PDF en repli, nettoyage des pages web, lecture des Word).
- `cleaning.py` : normalise le texte (encodage, numéros de page, espaces, césures, paragraphes).
- `pipeline.py` : enchaîne le tout et écrit un rapport.

## Étape 3. Découpage (`src/chunking/chunker.py`)

Un document entier est trop long pour être retrouvé précisément. Il est découpé en segments d'environ 500 caractères avec un chevauchement de 100. La coupure se fait de préférence en fin de paragraphe, puis de ligne, puis de phrase, jamais au milieu d'un mot. Résultat : **6 532 segments** de 435 caractères en moyenne.

## Étape 4. Embeddings (`src/embedding/embedder.py`)

Chaque segment est transformé en vecteur de 384 nombres avec `all-MiniLM-L6-v2`, exécuté en local. Deux textes de sens proche donnent des vecteurs proches, ce qui permet la recherche par le sens. Les vecteurs sont sauvegardés dans un fichier `.npz`.

**Limite :** ce modèle est surtout entraîné sur l'anglais. Il retrouve moins bien les noms propres et les chiffres exacts en français.

## Étape 5. Base vectorielle et recherche

- Les 6 532 vecteurs sont stockés dans ChromaDB (collection `webcognitive_documents`, similarité cosinus).
- L'indexation se lance une fois avec `POST /index` et est vérifiée : 6 532 vecteurs, comme le nombre de segments.
- Pour une question, la recherche renvoie les 5 segments les plus proches.
- La proximité affichée est (1 − distance) × 100. C'est une ressemblance vectorielle, pas une probabilité que la réponse soit exacte.

## Étape 6. Génération, API et interface

- **Génération :** les 5 segments et la question sont envoyés à `qwen2.5:3b` (via Ollama). La consigne demande de répondre uniquement d'après ces passages, et de répondre « Je ne sais pas » sinon.
- **API (FastAPI, `src/api/main.py`) :** `/health`, `/index`, `/chat`, `/analytics`, `/analytics/data`, et l'interface sous `/app`.
- **Interface de chat (dossier `frontend`) :** réponse mise en forme, sources regroupées par document, passages dépliables avec les mots de la question surlignés, chronomètre, boutons Annuler et Réessayer.

## Étape 7. Analyse du corpus et tableau de bord

`analyze_corpus.py` lit les segments et la base vectorielle et produit `analytics_data.json`. Le tableau de bord (`/analytics`) affiche : chiffres clés, répartition par format, mots-clés, distribution des longueurs de segments, carte de chaleur des thèmes, tableau des documents triable, et points d'attention sur la qualité (un document pèse 45 % des segments, 5 documents ont moins de 10 segments). Il a servi à repérer une page d'erreur indexée à la place d'un document, retirée ensuite.

## Étape 8. Recette, documentation, Git

- **Recette (`tests/recette.py`) :** elle vérifie l'API, la base, la page de chat, le tableau de bord, puis 15 questions. Une question est validée si la réponse contient les éléments attendus **et** si le bon document figure dans les sources. Rapport : `reports/recette.md`.
- **Les 15 questions :** les 10 de l'étape 1, plus 5 pièges (fausse prémisse à 60 GW, deux questions hors corpus, deux questions à corriger).
- **README :** thématique, architecture, installation, lancement, API, recette, limites.
- **Git :** projet publié sur GitHub. La base vectorielle, l'environnement virtuel et les sauvegardes sont exclus par `.gitignore`.

## Après l'étape 8 : corrections finales

1. **Césures PDF :** des mots étaient coupés par un caractère illisible (« trajec▯ toire »). Deux règles ajoutées à `cleaning.py` les recollent. Toute la chaîne a été relancée : 0 césure cassée dans les segments.
2. **Corpus nettoyé :** un document qui n'était qu'une page d'erreur a été retiré. Le corpus compte 30 documents et 6 532 segments, réindexés et vérifiés.
3. **Tableau de bord :** régénéré avec les nouvelles données, et une alerte de titres en double masquée.
4. **Interface de chat refaite :** voir l'étape 6. Quand le modèle répond « Je ne sais pas », la carte l'indique clairement.
5. **Affichage des sources :** sous 60 % de proximité, les passages sont présentés comme « les plus proches de la question » et non comme des sources utilisées.
6. **README mis à jour :** 30 documents, 6 532 segments, recette à 4/15, limites actualisées.
7. **GitHub :** deux commits publiés (premier dépôt, puis « Corrections finales »). Les documents sources ne sont pas versionnés (droit d'auteur) ; le manifeste, le code, les segments et les embeddings le sont.

## Résultats et limites

La recette valide **4 questions sur 15** (Q1, Q11, Q12, Q15), avec un temps moyen d'environ 24 s par réponse. Les questions n'ont pas été modifiées pour les faire passer : les échecs sont conservés tels quels. Le nettoyage des césures n'a pas changé le score des 10 premières questions (1/10 avant et après), donc les échecs viennent de la recherche et du modèle, pas de la qualité du texte.

| Limite | Piste d'amélioration |
|---|---|
| Embeddings surtout anglophones, faibles sur les noms et chiffres en français | Modèle d'embeddings multilingue |
| Un document pèse 45 % des segments | Limiter les segments par document, rééquilibrer le corpus |
| Le petit modèle (3 milliards de paramètres) invente parfois ou répond de mémoire | Modèle plus grand, consigne de citation plus stricte |
| Les scores de proximité varient peu entre bon et mauvais passage | Recherche par mots-clés en complément, plus de passages transmis |
| Lettres isolées en début de mot dans certains PDF (« l a transition ») | Correction à l'extraction |

## Lancer le projet

1. Ouvrir le dossier du projet dans VS Code et lancer Ollama.
2. Dans le terminal : `.venv\Scripts\python.exe -m uvicorn src.api.main:app --port 8000`
3. Ouvrir http://127.0.0.1:8000/app/ dans le navigateur (en navigation privée pour éviter le cache).
4. Ne pas fermer VS Code : cela arrête le serveur.
