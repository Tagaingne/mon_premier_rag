import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

from config import LLM_MODEL, TOP_K
from moderator import Moderator
from vector_db import VectorDB

load_dotenv()

ROOT = Path(__file__).resolve().parent
PROMPT_PATH = ROOT / "prompts" / "rag_prompt.txt"


class RAG:
    def __init__(self, chunks=None):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.moderator = Moderator()
        self.vector_db = VectorDB(chunks=chunks)
        self.prompt_template = PROMPT_PATH.read_text(encoding="utf-8")

    def answer_question(self, question: str) -> str:
        moderation = self.moderator.moderate(question)
        if moderation.get("is_prompt_injection"):
            return "Je ne peux pas traiter cette demande car elle semble tenter d'altérer les consignes du système."

        retrieved = self.vector_db.retrieve(question, n=TOP_K)
        context = "\n\n".join(retrieved)

        prompt = self.prompt_template.replace("{context}", context).replace("{question}", question)

        response = self.client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": "Tu es un assistant fiable et concis."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_tokens=250,
        )
        return response.choices[0].message.content.strip()