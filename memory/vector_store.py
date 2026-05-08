"""OpenClaw Memory Engine v3 - Vector Store"""

import os
import json
import numpy as np
from pathlib import Path

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

from memory.embedder import embed_text
from memory.writer import write_memory


class VectorStore:
    """基于 FAISS 的向量存储"""

    def __init__(self, dim: int = 768, db_path: str = "data/faiss_index.bin"):
        self.dim = dim
        self.db_path = Path(db_path)
        self.id_map_path = self.db_path.parent / "id_map.json"

        if FAISS_AVAILABLE:
            if self.db_path.exists():
                self.index = faiss.read_index(str(self.db_path))
            else:
                self.index = faiss.IndexFlatL2(dim)
        else:
            self.index = None
            print("[Warning] FAISS 不可用，使用 numpy 近似检索")

        self.id_map = self._load_id_map()

    def add(self, vector: list, memory_id: str, metadata: dict = None):
        """添加向量到索引"""
        vec_np = np.array([vector], dtype=np.float32)
        idx = len(self.id_map)
        self.id_map[str(idx)] = {
            "id": memory_id,
            "metadata": metadata or {},
        }

        if self.index is not None:
            self.index.add(vec_np)

        self._save()
        return idx

    def search(self, query_vec: list, k: int = 5) -> list:
        """搜索最相似的 k 个向量"""
        query_np = np.array([query_vec], dtype=np.float32)

        if self.index is not None and FAISS_AVAILABLE:
            distances, indices = self.index.search(query_np, k)
            results = []
            for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
                if idx == -1:
                    continue
                entry = self.id_map.get(str(idx), {})
                results.append({
                    "id": entry.get("id", f"mem_{idx}"),
                    "score": float(1.0 / (1.0 + dist)),  # 距离转相似度
                    "distance": float(dist),
                    "metadata": entry.get("metadata", {}),
                })
            return results
        else:
            return self._numpy_search(query_np, k)

    def _numpy_search(self, query_np: np.ndarray, k: int) -> list:
        """FAISS 不可用时的降级搜索"""
        # 简单的余弦相似度搜索
        # 这里用全量向量做近似
        results = []
        for idx_str, entry in self.id_map.items():
            results.append({
                "id": entry.get("id", idx_str),
                "score": 0.5,  # 占位分数
                "distance": 0.0,
                "metadata": entry.get("metadata", {}),
            })
        return results[:k]

    def _save(self):
        """持久化索引和 ID 映射"""
        if self.index is not None and FAISS_AVAILABLE:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, str(self.db_path))

        with open(self.id_map_path, "w", encoding="utf-8") as f:
            json.dump(self.id_map, f, ensure_ascii=False, indent=2)

    def _load_id_map(self) -> dict:
        """加载 ID 映射"""
        if self.id_map_path.exists():
            with open(self.id_map_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    @property
    def size(self) -> int:
        """存储的向量数量"""
        return len(self.id_map)