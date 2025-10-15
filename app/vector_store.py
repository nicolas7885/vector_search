from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import os
import tempfile

import numpy as np
from annoy import AnnoyIndex


@dataclass
class VectorStore:
    ids: List[str] = field(default_factory=list)
    vectors: Optional[np.ndarray] = None  # shape: (n, d)
    # Annoy placeholders/config
    index_path: Optional[str] = None
    metric: str = "angular"
    n_trees: int = 10
    index: Optional[AnnoyIndex] = None

    def clear(self) -> None:
        self.ids = []
        self.vectors = None
        # Remove any existing temp index file
        if self.index_path and os.path.exists(self.index_path):
            try:
                os.remove(self.index_path)
            except OSError:
                pass
        self.index_path = None
        self.index = None

    def generate(self, num_vectors: int, dim: int, seed: Optional[int] = None) -> Tuple[int, int]:
        if num_vectors <= 0 or dim <= 0:
            raise ValueError("num_vectors and dim must be positive integers")
        rng = np.random.default_rng(seed)
        self.vectors = rng.normal(size=(num_vectors, dim)).astype(np.float32)
        self.ids = [str(i) for i in range(num_vectors)]
        return self.vectors.shape

    def load_from_npy(self, vectors_path: str, ids_path: Optional[str] = None) -> Tuple[int, int]:
        vectors = np.load(vectors_path)
        if vectors.ndim != 2:
            raise ValueError("vectors.npy must be a 2D array [num_vectors, dim]")
        self.vectors = vectors.astype(np.float32, copy=False)
        # Separate ids, useful for testing
        if ids_path is not None:
            loaded_ids = np.load(ids_path)
            if loaded_ids.shape[0] != self.vectors.shape[0]:
                raise ValueError("ids count must match number of vectors")
            self.ids = [str(x) for x in loaded_ids.tolist()]
        else:
            self.ids = [str(i) for i in range(self.vectors.shape[0])]
        # Build or rebuild index
        self.build_index()
        return self.vectors.shape

    def search(self, query: np.ndarray, k: int) -> Tuple[List[str], List[float]]:
        if self.vectors is None or self.vectors.size == 0:
            raise ValueError("no vectors loaded")
        if query.ndim != 1:
            raise ValueError("query must be a 1D vector")
        dim = self.vectors.shape[1]
        if query.shape[0] != dim:
            raise ValueError("query dimension mismatch")
        if k <= 0:
            raise ValueError("k must be positive")
        # Ensure index exists
        if self.index is None:
            self.build_index()
        assert self.index is not None
        search_k = max(self.n_trees * k * 10, k) # heuristic to balance speed and accuracy
        idxs, dists = self.index.get_nns_by_vector(
            query.tolist(), k, search_k=search_k, include_distances=True
        )
        return [self.ids[i] for i in idxs], [float(d) for d in dists]

    def build_index(self, n_trees: Optional[int] = None, metric: Optional[str] = None) -> Optional[str]:
        if self.vectors is None or self.vectors.size == 0:
            return None
        if n_trees is not None:
            self.n_trees = int(n_trees)
        if metric is not None:
            self.metric = str(metric)
        # Remove previous index file, if any
        if self.index_path and os.path.exists(self.index_path):
            try:
                os.remove(self.index_path)
            except OSError:
                pass
        # Reserve a new temp path for the index file
        fd, path = tempfile.mkstemp(prefix="ann_", suffix=".ann")
        os.close(fd)
        self.index_path = path
        # Build Annoy index in memory and persist
        num_vectors, dim = self.vectors.shape
        self.index = AnnoyIndex(dim, self.metric)
        for i in range(num_vectors):
            self.index.add_item(i, self.vectors[i].tolist())
        self.index.build(self.n_trees)
        self.index.save(self.index_path)
        return self.index_path

# Single module-level instance for simplicity
vector_store = VectorStore()


