

from .base import AIEngine

class MockAIEngine(AIEngine):
    def respond(self, query: str, data: str):
        return "Mock response"
