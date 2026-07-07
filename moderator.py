import json
import os
from pathlib import Path

from groq import Groq

from config import MODERATOR_MODEL

ROOT = Path(__file__).resolve().parent
PROMPT_PATH = ROOT / "prompts" / "moderator_prompt.txt"


class Moderator:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.prompt = PROMPT_PATH.read_text(encoding="utf-8")

    def moderate(self, question: str) -> dict:
        response = self.client.chat.completions.create(
            model=MODERATOR_MODEL,
            messages=[
                {"role": "system", "content": self.prompt},
                {"role": "user", "content": question},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content
        return json.loads(content)
