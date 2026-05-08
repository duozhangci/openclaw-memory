"""OpenClaw Memory Engine v3 - Retriever"""

from memory.vector_store import VectorStore
from memory.embedder import embed_text


class Retriever:
    """记忆检索器"""

    def __init__(self, store: VectorStore):
        self.store = store

    def retrieve(self, query: str, k: int = 5, threshold: float = 0.3) -> list:
        """
        语义检索记忆
        query: 查询文本
        k: 返回数量
        threshold: 最低相似度阈值
        """
        query_vec = embed_text(query)
        results = self.store.search(query_vec, k=k)

        # 过滤低分结果
        filtered = [r for r in results if r["score"] >= threshold]
        return filtered

    def retrieve_by_id(self, memory_id: str) -> dict:
        """按 ID 精确检索"""
        for idx, entry in self.store.id_map.items():
            if entry.get("id") == memory_id:
                return {
                    "id": memory_id,
                    "metadata": entry.get("metadata", {}),
                    "index": int(idx),
                }
        return {}

    def retrieve_recent(self, k: int = 10) -> list:
        """检索最近的 k 条记忆"""
        results = []
        for idx, entry in sorted(self.store.id_map.items(), key=lambda x: int(x[0]), reverse=True):
            results.append({
                "id": entry.get("id", idx),
                "metadata": entry.get("metadata", {}),
                "index": int(idx),
            })
            if len(results) >= k:
                break
        return results