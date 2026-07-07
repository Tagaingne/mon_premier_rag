# vector_db.py

import os
import chromadb
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL, CHROMA_PATH, COLLECTION_NAME


class VectorDB:
    def __init__(self, chunks=None):
        """
        - Si la base existe déjà sur disque → on la recharge
        - Si des chunks sont fournis → on crée la base
        - Sinon → erreur
        """
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)

        # Vérifier si la collection existe déjà
        existing = [c.name for c in self.client.list_collections()]

        if COLLECTION_NAME in existing:
            print("📂 Base vectorielle existante trouvée, rechargement...")
            self.collection = self.client.get_collection(COLLECTION_NAME)
            # Lire le modèle depuis les métadonnées
            model_name = self.collection.metadata.get("embedding_model", EMBEDDING_MODEL)
            self.model = SentenceTransformer(model_name)
            print(f"✅ Base rechargée avec le modèle : {model_name}")

        elif chunks:
            print("🆕 Création de la base vectorielle...")
            self.model = SentenceTransformer(EMBEDDING_MODEL)
            self.collection = self.client.create_collection(
                name=COLLECTION_NAME,
                metadata={"embedding_model": EMBEDDING_MODEL}
            )
            self._indexer(chunks)
            print("✅ Base vectorielle créée !")

        else:
            raise RuntimeError("❌ Aucune base existante et aucun chunk fourni !")

    def _encoder(self, textes):
        """Encode une liste de textes en vecteurs normalisés."""
        return self.model.encode(
            textes,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=True
        ).tolist()

    def _indexer(self, chunks):
        """Insère les chunks dans la collection ChromaDB."""
        print(f"📥 Indexation de {len(chunks)} chunks...")
        embeddings = self._encoder(chunks)
        ids = [f"chunk_{i}" for i in range(len(chunks))]
        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=[{"source": "corpus"} for _ in chunks]
        )

    def retrieve(self, question, n=3):
        """Retrouve les n chunks les plus proches de la question."""
        embedding = self._encoder([question])
        results = self.collection.query(
            query_embeddings=embedding,
            n_results=n
        )
        return results["documents"][0]