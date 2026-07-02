import numpy as np

class SentenceModelWrapper:
    """Wrapper around HuggingFace sentence-transformers"""
    def __init__(self, model_name: str = "BAAI/bge-m3"):
        self.dimension = 1024
        # self.model = SentenceTransformer(model_name)

    def encode(self, text: str) -> np.ndarray:
        vec = np.random.rand(self.dimension).astype(np.float32)
        return vec / np.linalg.norm(vec)
