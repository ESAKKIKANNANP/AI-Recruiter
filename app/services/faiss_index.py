import numpy as np
import faiss
import pickle
import os
from typing import List

class FaissIndexManager:
    def __init__(self, dimension: int = 1024, index_path: str = "indexes/faiss.index", meta_path: str = "indexes/metadata.pkl"):
        self.dimension = dimension
        self.index_path = index_path
        self.meta_path = meta_path
        
        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, "rb") as f:
                self.id_map, self._current_id = pickle.load(f)
        else:
            self.index = faiss.IndexFlatIP(self.dimension)
            self.id_map = {}
            self._current_id = 0

    def add_vectors(self, candidate_ids: List[str], vectors: np.ndarray):
        vectors = vectors.astype(np.float32)
        self.index.add(vectors)
        for cid in candidate_ids:
            self.id_map[self._current_id] = cid
            self._current_id += 1
            
    def save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "wb") as f:
            pickle.dump((self.id_map, self._current_id), f)
