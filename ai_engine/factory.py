
from .llm_engine import LLMEngine

def get_ai_engine(use_llm: bool = True):
    return LLMEngine()
