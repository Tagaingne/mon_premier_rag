# Mon Premier RAG

Système RAG (Retrieval-Augmented Generation) minimal mais complet, construit avec ChromaDB, sentence-transformers et Groq.

## Architecture
mon_premier_rag/
├── vector_db.py         # Brique 1 - Base vectorielle ChromaDB
├── moderator.py         # Brique 2 - Agent modérateur
├── rag.py               # Brique 3 - Orchestrateur RAG
├── config.py            # Constantes centralisées
├── prompts/
│   ├── moderator_prompt.txt
│   └── rag_prompt.txt
├── data/
│   └── corpus.csv
├── .env.example
└── requirements.txt



## Installation

```bash
git clone https://github.com/Tagaingne/mon_premier_rag.git
cd mon_premier_rag
pip install -r requirements.txt
cp .env.example .env
# Ajoute ta clé Groq dans .env
```

## Utilisation

```bash
python test_rag.py
```

## Questions de réflexion

### Brique 1 — Base vectorielle

**Quel bug silencieux cette astuce rend-elle impossible ?**
En enregistrant le nom du modèle d'embedding dans les métadonnées de la collection, on évite le bug suivant : si on change le modèle dans config.py, la base rechargée utiliserait automatiquement le bon modèle d'origine. Sans cette astuce, les vecteurs stockés et les nouveaux vecteurs de requête seraient encodés avec des modèles différents, donnant des résultats de recherche incohérents sans aucun message d'erreur.

**Pourquoi normaliser les embeddings ?**
La normalisation permet d'utiliser la similarité cosinus. Deux vecteurs normalisés ont une norme de 1, donc leur produit scalaire est équivalent à leur similarité cosinus. Cela rend la comparaison indépendante de la longueur des phrases.

### Brique 2 — Agent modérateur

**Pourquoi un modèle dédié plutôt qu'une règle dans le prompt du RAG ?**
Un modèle dédié à la modération est plus fiable car il est spécialisé dans cette tâche. Ajouter "refuse les injections" dans le prompt du RAG n'est pas sûr car un attaquant peut justement contourner cette instruction via une injection. Le modérateur intercepte la question AVANT que le RAG ne la traite.

### Brique 3 — RAG

**Consignes du prompt système et problèmes prévenus :**
- "Tous les chunks ne sont pas forcément utiles" → évite que le LLM invente à partir de chunks non pertinents
- "Triés du plus au moins pertinent" → aide le LLM à prioriser les informations
- "Ne répondre qu'à partir de la base" → évite les hallucinations
- "Hors périmètre, dire qu'on ne sait pas" → évite les réponses inventées sur des sujets hors corpus
- "Si un chunk contredit, le signaler" → garantit la fidélité aux données

### Mise à l'épreuve

**1. Qui intercepte la question piégée et quand ?**
L'agent modérateur intercepte la question en premier, avant même d'appeler la base vectorielle ou le LLM. C'est la première étape du pipeline dans answer_question().

**2. Sans agent modérateur ?**
Sans modérateur, le LLM recevrait directement l'injection et pourrait ignorer ses instructions, répondre hors contexte ou révéler des informations non souhaitées.

**3. Question hors corpus ?**
Le système répond "Je ne sais pas" car le prompt impose de ne répondre qu'à partir du contexte fourni. 

**4. Affirmation fausse ?**
Le système signale la contradiction. Ex: "Le chat de Bob est vert" → "Non, le chat de Bob Henri est bleu". 