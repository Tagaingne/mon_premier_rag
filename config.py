# config.py

# Modèle d'embedding (sentence-transformers)
EMBEDDING_MODEL = "distiluse-base-multilingual-cased-v2"

# Modèle LLM (Groq)
LLM_MODEL = "llama-3.3-70b-versatile"

# Modèle modérateur (Groq)
MODERATOR_MODEL = "llama-guard-3-8b"

# Chemin de la base vectorielle
CHROMA_PATH = "chroma_db"

# Nom de la collection
COLLECTION_NAME = "mon_corpus"

# Nombre de chunks à récupérer
TOP_K = 3