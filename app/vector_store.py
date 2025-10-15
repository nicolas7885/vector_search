from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np


@dataclass
class VectorStore:
    ids: List[str] = field(default_factory=list)
    vectors: Optional[np.ndarray] = None  # shape: (n, d)

    def clear(self) -> None:
        self.ids = []
        self.vectors = None

    def generate(self, num_vectors: int, dim: int, seed: Optional[int] = None) -> Tuple[int, int]:
        if num_vectors <= 0 or dim <= 0:
            raise ValueError("num_vectors and dim must be positive integers")
        rng = np.random.default_rng(seed)
        self.vectors = rng.normal(size=(num_vectors, dim)).astype(np.float32)
        self.ids = [str(i) for i in range(num_vectors)]
        return self.vectors.shape

    def load_from_npy(self, vectors_path: str) -> Tuple[int, int]:
        vectors = np.load(vectors_path)
        if vectors.ndim != 2:
            raise ValueError("vectors.npy must be a 2D array [num_vectors, dim]")
        self.vectors = vectors.astype(np.float32, copy=False)
        self.ids = [str(i) for i in range(self.vectors.shape[0])]
        return self.vectors.shape

    def search(self, query: np.ndarray, k: int) -> Tuple[List[str], List[float]]:
        """Placeholder ANN search. To be implemented later.

        Expected behavior when implemented:
        - Accepts a query vector of shape (dim,)
        - Returns top-k ids and similarity/distance scores
        """
        raise NotImplementedError("ANN search not implemented yet")


# Single module-level instance for simplicity
vector_store = VectorStore()


