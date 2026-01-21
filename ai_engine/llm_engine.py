import requests
from .base import AIEngine

class LLMEngine(AIEngine):
    def respond(self, query: str, data: str):
        prompt = f"{query}\n\nText:\n{data}"

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=600
        )

        response.raise_for_status()
        return response.json()["response"]
