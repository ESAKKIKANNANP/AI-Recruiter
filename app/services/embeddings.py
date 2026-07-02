import numpy as np
from typing import List
from app.models.sentence_model import SentenceModelWrapper

class EmbeddingService:
    def __init__(self):
        self.model = SentenceModelWrapper()

    def generate_embedding(self, text: str) -> np.ndarray:
        return self.model.encode(text)

    def generate_batch(self, texts: List[str]) -> np.ndarray:
        vecs = np.random.rand(len(texts), self.model.dimension).astype(np.float32)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        return vecs / norms
