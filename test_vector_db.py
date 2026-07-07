# test_vector_db.py

import csv
from vector_db import VectorDB

# 1) Charger le corpus depuis le CSV
chunks = []
with open("data/corpus.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        chunks.append(row["text"])

print(f"📄 {len(chunks)} chunks chargés")

# 2) Créer la base vectorielle
db = VectorDB(chunks=chunks)

# 3) Tester la recherche
questions = [
    "Quelle est la couleur du chat de Bob ?",
    "Comment s'appelle le chien de Alice ?",
    "Quel est le sport préféré de Marc ?",
]

for question in questions:
    print(f"\n❓ Question : {question}")
    resultats = db.retrieve(question, n=2)
    for i, r in enumerate(resultats):
        print(f"  [{i+1}] {r}")