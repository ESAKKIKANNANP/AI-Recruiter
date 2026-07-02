import numpy as np
from typing import List, Tuple
from app.services.faiss_index import FaissIndexManager

class RetrievalService:
    def __init__(self):
        self.index_manager = FaissIndexManager()

    def search(self, query_vector: np.ndarray, top_k: int = 100) -> List[Tuple[str, float]]:
        if self.index_manager.index.ntotal == 0:
            return []
            
        query_vector = query_vector.astype(np.float32).reshape(1, -1)
        distances, indices = self.index_manager.index.search(query_vector, top_k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1:
                cid = self.index_manager.id_map.get(idx)
                if cid:
                    results.append((cid, float(dist)))
                    
        return results
