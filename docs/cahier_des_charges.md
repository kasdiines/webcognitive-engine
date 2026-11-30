# Cahier des charges : WebCognitive Engine

**Projet individuel · étape 1/8 : cadrage**

## 1. Objectif

Concevoir une application web qui transforme un corpus de documents hétérogènes (PDF, HTML, Word, TXT) en assistant conversationnel capable de répondre en langage naturel, avec traçabilité des sources, entièrement en local et avec des outils libres.

## 2. Thématique du corpus

**La transition énergétique en France : scénarios 2050, programmation 2026-2035 et bilan électrique 2025** (voir `docs/corpus.md`).
Le corpus rassemble 32 documents (17 PDF, 7 HTML, 5 DOCX, 3 TXT) : rapports d'opérateurs et d'agences (RTE, ADEME, négaWatt), textes de programmation (PPE 3), presse spécialisée et réponses parlementaires. Les documents s'appuient sur des chiffres communs mais avec des définitions et des dates différentes.

## 3. Utilisateur visé

Un étudiant, un journaliste ou un citoyen qui veut retrouver rapidement un chiffre ou une position (par exemple l'objectif solaire de la PPE 3) et savoir dans quel document il figure, sans lire les 32 documents.

## 4. Fonctionnalités

| Priorité | Fonctionnalité | Étape prévue |
|---|---|---|
| Indispensable | Ingestion et nettoyage des 4 formats vers un JSON unifié | 2 |
| Indispensable | Découpage en segments (chunking) et embeddings locaux | 3 |
| Indispensable | Base vectorielle et API REST d'indexation et de recherche | 4 |
| Indispensable | Question en langage naturel avec réponse appuyée sur les sources (RAG) | 5 |
| Indispensable | Affichage des sources citées (document, passage) | 5 |
| Importante | Interface web de dialogue | 6 |
| Importante | Tableau de bord : répartition du corpus par format, groupe, longueur, thèmes | 7 |
| Souhaitable | Détection des contradictions entre sources (chiffres différents pour une même question) | 8 |

## 5. Contraintes

- **100 % local** : aucun service cloud payant ; modèle de langage servi en local.
- **Solutions libres** : Python, Hugging Face, ChromaDB ou FAISS, FastAPI, Ollama, Streamlit ou Gradio.
- **Reproductible** : environnement virtuel, `requirements.txt`, versions figées avant la soutenance.
- **Versioning** : dépôt Git, commits réguliers, un message par changement logique.
- **Droit d'auteur** : les documents sources sont utilisés localement ; la liste des sources (URL) est versionnée, pas forcément les fichiers.

## 6. Architecture cible

```
data/raw  ->  ingestion (étape 2)  ->  data/processed (JSON)
                                         |
                      chunking + embeddings (étape 3)
                                         |
                      base vectorielle + API FastAPI (étape 4)
                                         |
                      RAG + LLM local via Ollama (étape 5)
                                         |
                      interface web + dataviz (étapes 6-7)
```

## 7. Critères de réussite

1. Les 32 documents sont ingérés sans erreur et le manifeste signale ceux qui sont mal lus.
2. Les questions de validation (`docs/questions_validation.md`) trouvent leur réponse dans les bons documents.
3. Chaque réponse du RAG cite au moins une source vérifiable.
4. L'application se lance avec les commandes du `README.md`.

## 8. Risques

| Risque | Parade |
|---|---|
| Pages web avec menus lourds (ex. Banque des Territoires) | Filtrage des blocs composés de liens ; contrôle du manifeste et du texte extrait |
| PDF en colonnes, illustrés ou diapositives (ADEME, PPE illustrée, presse, négaWatt) | Contrôler le texte extrait ; garder la version la plus lisible ; remplacer le document si l'extraction est inexploitable |
| Mots collés ou césures mal reconstituées dans les PDF | Limite connue du nettoyage ; signaler les cas les plus gênants |
| Chiffres différents selon les sources (449 ou 451 TWh, 94 ou 96 %) | Conserver la source et la date de chaque passage ; tester le RAG sur ces cas |
| Machine peu puissante pour le LLM local | Choisir un petit modèle quantifié dans Ollama dès l'étape 5 |
