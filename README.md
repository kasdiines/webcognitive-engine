# WebCognitive Engine

Assistant documentaire **100 % local** fondé sur la recherche sémantique et la génération augmentée par récupération (**RAG**). L'utilisateur pose une question en langage naturel ; le moteur retrouve les passages les plus pertinents dans un corpus de documents, génère une réponse avec un modèle de langage local et affiche les **sources** utilisées. Un **tableau de bord** permet d'explorer le contenu du corpus.

> Aucune donnée ne quitte la machine : l'indexation, la recherche et la génération s'exécutent en local.

## Sommaire

1. [Thématique du corpus](#1-thématique-du-corpus)
2. [Fonctionnalités](#2-fonctionnalités)
3. [Architecture](#3-architecture)
4. [Structure du dépôt](#4-structure-du-dépôt)
5. [Installation](#5-installation)
6. [Lancement](#6-lancement)
7. [Utilisation](#7-utilisation)
8. [API REST](#8-api-rest)
9. [Analyse exploratoire et tableau de bord](#9-analyse-exploratoire-et-tableau-de-bord)
10. [Tests et recette](#10-tests-et-recette)
11. [Limites connues et pistes d'amélioration](#11-limites-connues-et-pistes-damélioration)
12. [Auteur](#12-auteur)

---

## 1. Thématique du corpus

Le corpus porte sur la **transition énergétique en France** : bilans électriques, scénarios prospectifs, programmation pluriannuelle de l'énergie, énergies renouvelables, nucléaire, hydrogène, consommation et production d'électricité.

| Indicateur | Valeur |
|---|---|
| Documents | 30 |
| Formats | 17 PDF, 7 pages HTML, 4 documents Word, 2 fichiers texte |
| Segments indexés | 6 532 |
| Longueur moyenne d'un segment | environ 435 caractères |
| Découpage | segments de 500 caractères maximum, chevauchement de 100 |

Les sources sont des publications institutionnelles et associatives (RTE, ADEME, négaWatt, ministère, presse spécialisée).

**Sources prévues et corpus indexé.** Le manifeste (`data/corpus_manifest.csv`) liste 32 sources. Deux ont été écartées après contrôle qualité (n° 26 et 32 : texte extrait trop court, page bloquée) ; la source 21, bloquée au téléchargement (erreur 403), a été remplacée par une autre page sur la PPE 3. Le corpus indexé compte donc 30 documents. Le détail du téléchargement est dans `data/download_report.csv`.

## 2. Fonctionnalités

- **Ingestion** des documents (PDF, HTML, Word, texte), nettoyage et découpage en segments.
- **Indexation vectorielle** dans ChromaDB, déclenchée par l'API.
- **Chat documentaire** : réponse générée par un modèle local (Ollama) à partir des passages retrouvés.
- **Sources documentaires** : jusqu'à 5 extraits nettoyés, avec nom du fichier, pertinence en % et mots de la question surlignés.
- **Tableau de bord** : chiffres clés, formats, thèmes, distribution des segments, carte de chaleur des thèmes par document, points d'attention sur la qualité du corpus.
- **Recette automatisée** de toute la chaîne.

## 3. Architecture

```mermaid
flowchart LR
    D[Documents<br/>PDF · HTML · DOCX · TXT] --> I[Ingestion<br/>nettoyage + découpage]
    I --> C[(chunks_500_100.jsonl)]
    C --> E[Embeddings]
    E --> V[(ChromaDB<br/>base vectorielle)]

    U[Utilisateur] --> F[Interface web<br/>chat + tableau de bord]
    F -->|POST /chat| A[API FastAPI]
    A --> R[Pipeline RAG]
    R -->|recherche des k passages| V
    R -->|prompt + passages| O[Ollama<br/>modèle local]
    O --> R
    R -->|réponse + sources| A
    A --> F

    C --> S[analyze_corpus.py]
    S --> J[(analytics_data.json)]
    J -->|GET /analytics/data| A
```

**Déroulement d'une question :** la question est transformée en vecteur, les 5 segments les plus proches sont récupérés dans ChromaDB, puis transmis avec la question au modèle de langage qui rédige la réponse. L'API renvoie la réponse et la liste des sources.

## 4. Structure du dépôt

```text
.
├── data/
│   ├── raw/                  # documents sources
│   ├── chunks/               # chunks_500_100.jsonl
│   ├── embeddings/           # vecteurs (.npz, all-MiniLM-L6-v2)
│   ├── chroma_db/            # base vectorielle (générée, non versionnée)
│   └── analytics/            # statistiques et figures générées
├── frontend/
│   ├── index.html            # chat
│   ├── app.js
│   ├── style.css
│   ├── analytics.html        # tableau de bord
│   ├── analytics.js
│   └── analytics.css
├── src/
│   ├── ingestion/            # collecte, nettoyage, découpage
│   ├── embedding/            # calcul des vecteurs
│   ├── vectorstore/store.py  # indexation ChromaDB
│   ├── retrieval/            # recherche sémantique
│   ├── rag/pipeline.py       # pipeline RAG
│   └── api/                  # application FastAPI
├── tests/
│   ├── recette.py            # recette de bout en bout
│   └── validation_questions.json
├── reports/                  # rapports générés (recette)
├── analyze_corpus.py         # analyse exploratoire (étape 7)
├── requirements.txt
└── README.md
```

## 5. Installation

### Prérequis

- **Python 3.10 ou supérieur**
- **[Ollama](https://ollama.com/download)** installé
- Environ **8 Go de RAM** disponibles pour le modèle de langage
- Git

### Étapes (Windows, PowerShell)

```powershell
# 1. Récupérer le projet
git clone <URL-DU-DEPOT>
cd <NOM-DU-DOSSIER>

# 2. Créer et activer l'environnement virtuel
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Installer les dépendances
pip install -r requirements.txt
```

> Si PowerShell refuse d'exécuter `Activate.ps1` (« l'exécution de scripts est désactivée »), tapez une fois `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, ou utilisez directement `.venv\Scripts\python.exe` à la place de `python`.

<details>
<summary>macOS / Linux</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
</details>

### Modèle Ollama (génération des réponses)

```bash
ollama pull qwen2.5:3b
```

Les embeddings ne passent pas par Ollama : ils sont calculés avec le modèle `all-MiniLM-L6-v2` (sentence-transformers, 384 dimensions, distance cosinus), installé avec les dépendances Python.

## 6. Lancement

Ouvrez **deux terminaux** à la racine du projet (environnement virtuel activé dans le second).

**Terminal 1 : Ollama**

```bash
ollama serve
```

(Si Ollama tourne déjà en arrière-plan, cette commande peut afficher que le port est utilisé : c'est normal.)

**Terminal 2 : API et interface**

```bash
uvicorn src.api.main:app --reload
```

**Première utilisation : indexer les documents**

Une seule fois, ou après tout changement du corpus. Les segments (`data/chunks/chunks_500_100.jsonl`) et leurs embeddings (`data/embeddings/*.npz`) doivent exister avant l'indexation : celle-ci les charge dans ChromaDB sans recalculer les vecteurs.

```bash
curl -X POST http://127.0.0.1:8000/index
```

ou depuis la documentation interactive : <http://127.0.0.1:8000/docs> → `POST /index` → *Try it out* → *Execute*.

**Vérification :** la réponse doit indiquer `success: true` et un nombre de segments indexés égal à celui du chunking (6 532 ici), avec des vecteurs de dimension 384. Après un changement du corpus, supprimer d'abord `data/chroma_db` pour ne pas conserver d'anciens segments.

**Ouvrir l'application :** <http://127.0.0.1:8000> (redirige vers le chat).

## 7. Utilisation

1. **Poser une question** dans la zone de saisie, par exemple : *« Quelle était la production éolienne en mer en France en 2025 ? »*. Entrée envoie la question, Maj + Entrée ajoute un retour à la ligne.
2. **Lire la réponse**, qu'un bouton permet de copier.
3. **Vérifier les sources** dans le bloc « Sources documentaires » : chaque carte indique le document, la pertinence (en %) et l'extrait retrouvé, avec « Voir plus » pour le lire en entier.
4. **Explorer le corpus** avec le bouton **Tableau de bord** (en haut à droite ou dans la barre latérale).
5. **Nouvelle conversation** efface l'échange en cours.

> Une réponse générée par IA peut contenir des erreurs : vérifiez toujours les sources.

## 8. API REST

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/` | Redirige vers l'interface |
| GET | `/health` | État de ChromaDB et nombre de segments indexés |
| POST | `/index` | Lance l'indexation des documents |
| POST | `/chat` | Pose une question (`question`, `top_k` de 1 à 10) |
| GET | `/analytics` | Page du tableau de bord |
| GET | `/analytics/data` | Statistiques du corpus (JSON) |
| GET | `/docs` | Documentation interactive (Swagger) |
| GET | `/app/` | Interface de chat |

**Exemple :**

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Quelle était la production éolienne en mer en 2025 ?", "top_k": 5}'
```

La réponse contient `answer` (texte généré) et `sources` (liste d'extraits avec le nom du fichier d'origine).

## 9. Analyse exploratoire et tableau de bord

Le script `analyze_corpus.py` calcule les statistiques du corpus à partir des chunks :

```bash
python analyze_corpus.py --figures
```

Il écrit dans `data/analytics/` :

- `analytics_data.json` : données du tableau de bord ;
- `corpus_statistics.json` : mêmes indicateurs, format simplifié ;
- `figures/*.png` : graphiques Matplotlib pour les rapports.

Pour comparer la base vectorielle aux chunks (nombre de vecteurs, dimension) :

```bash
python analyze_corpus.py --chroma-path data/chroma_db --collection webcognitive_documents
```

À relancer après chaque modification du corpus.

## 10. Tests et recette

La recette vérifie toute la chaîne : base vectorielle, interface, tableau de bord et **15 questions de validation** : les 10 de l'étape 1 (dont 3 « pièges » à valeurs contradictoires) et 5 pièges ajoutés (prémisse fausse, question hors corpus). Pour chaque question, elle contrôle que la réponse est non vide, qu'elle contient les éléments attendus et que l'un des documents attendus figure dans les sources.

1. Démarrer Ollama et l'API (section 6), puis indexer les documents.
2. Les questions sont dans `tests/validation_questions.json` :

```json
{
  "question": "Quel objectif de puissance photovoltaïque installée la PPE 3 fixe-t-elle pour 2030 et pour 2035 ?",
  "expected_keywords": ["48", "55"],
  "expected_sources_any": ["04_", "22_", "23_", "30_"],
  "note": "48 GW en 2030 ; 55 à 80 GW en 2035"
}
```

`expected_sources_any` : au moins un de ces documents doit apparaître dans les sources. `expected_sources` (facultatif) : tous doivent apparaître.

3. Lancer :

```bash
python tests/recette.py
```

Option `--top-k N` pour changer le nombre de passages récupérés. Le rapport est écrit dans `reports/recette.md`. Le script retourne le code 0 si tout est validé, 1 sinon.

### Résultats de la recette

Recette exécutée le 10/11/2026 après régénération du corpus (30 documents, 6 532 segments), modèle `qwen2.5:3b`, `top_k = 5`, CPU.

- **Infrastructure et interface :** 4/4 contrôles validés.
- **Questions de validation :** 4/15 validées par la vérification automatique, temps moyen 24,4 s par réponse.

| Résultat | Questions | Observation |
|---|---|---|
| Validées | Q1, Q11, Q12, Q15 | Q1 : objectifs photovoltaïques exacts. Q11 : fausse prémisse (60 GW) rejetée. Q12 et Q15 : questions hors corpus, le système ne répond pas de mémoire |
| Échecs | Q2 à Q10 | Mots attendus absents de la réponse ; pour Q7 et Q8, le document attendu n'est pas non plus dans les sources |
| Échecs (pièges) | Q13, Q14 | Le système ne corrige pas la prémisse fausse (« trois scénarios », « publiée en 2025 ») |

**Effet du nettoyage des césures.** Les mots coupés par les PDF (« trajec▯ toire ») sont maintenant recollés à l'ingestion (0 césure cassée dans les segments). Le résultat de la recette sur les 10 questions de l'étape 1 est inchangé (1/10 avant et après) : les échecs ne viennent pas de ces caractères mais de la recherche vectorielle et du modèle de génération.

**Analyse.** Le moteur ne retrouve pas toujours le bon passage : le modèle d'embeddings `all-MiniLM-L6-v2` est peu adapté au français et un document volumineux (45 % des segments) occupe des places dans les sources. Le modèle de génération de petite taille (3 milliards de paramètres) n'extrait pas toujours un chiffre présent et ne corrige pas les prémisses fausses des questions Q13 et Q14. Les échecs de la recette sont conservés tels quels : les questions n'ont pas été modifiées pour les faire passer.

## 11. Limites connues et pistes d'amélioration

L'analyse exploratoire du corpus et la recette ont mis en évidence plusieurs points :

- **Déséquilibre du corpus :** un seul document (programmation pluriannuelle) représente environ 45 % des segments et occupe des places dans les sources de nombreuses questions. *Piste : limiter le nombre de segments par document dans les résultats, ou rééquilibrer le corpus.*
- **Recherche approximative sur les noms et chiffres exacts :** plusieurs passages utiles ne sont pas retrouvés (Q6 à Q10). Le modèle d'embeddings `all-MiniLM-L6-v2` est surtout entraîné sur de l'anglais. *Pistes : modèle d'embeddings multilingue, recherche par mots-clés en complément de la recherche vectorielle, augmentation de `top_k`.*
- **Modèle de génération de petite taille :** `qwen2.5:3b` peut inventer une réponse (Q5) ou ne pas extraire un chiffre présent dans les sources. *Piste : modèle plus grand si la machine le permet, consigne plus stricte de citation.*
- **Valeurs contradictoires entre documents :** les questions pièges échouent, le système ne signale pas l'écart entre deux chiffres. *Piste : consigne demandant de citer chaque source avec sa valeur.*
- **Bruit à l'extraction :** les PDF produisent des fragments hachés (légendes, axes de graphiques). Les césures mal décodées sont corrigées à l'ingestion (`cleaning.py`). Il reste des lettres isolées en début de mot dans certains PDF (« l a transition »), non corrigées.
- **Sources affichées même hors sujet :** l'interface montre toujours les passages les plus proches, y compris quand le modèle répond « Je ne sais pas ». Ils sont alors présentés comme non concluants.
- **Scores peu discriminants :** les pourcentages de pertinence varient peu entre un passage hors sujet (environ 74 %) et un bon passage (environ 77 %), ce qui empêche de définir un seuil de rejet fiable.
- **Page d'erreur écartée :** un ancien document ne contenait qu'une page d'erreur (« Activité anormale détectée ») ; il a été retiré du corpus. *Piste : filtrer automatiquement les pages trop courtes à l'ingestion.*
- **Doublons de titres :** deux documents du Sénat portent le même titre.
- **Couverture inégale des thèmes :** l'hydrogène est peu présent dans le corpus.
- **Temps de réponse :** environ 24 s par question avec le modèle local sur CPU.
- **Pertinence en % :** c'est une mesure de proximité vectorielle, pas une probabilité que la réponse soit exacte.

## 12. Auteur

**KASDI Inès**, Master 2 THYP (Techniques informatique et Web), 2026/2027.
Encadrant : Nasreddine BOUHAÏ.

Projet réalisé dans le cadre du Master Techniques informatique et Web, Université Paris 8.
