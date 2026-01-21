
from abc import ABC, abstractmethod

class AIEngine(ABC):
    @abstractmethod
    def respond(self, query: str, data: str):
        pass
