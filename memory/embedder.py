"""OpenClaw Memory Engine v3 - Embedder"""

import hashlib
import numpy as np


def embed_text(text: str, model: str = "default") -> list:
    """
    文本转向量
    默认使用确定性哈希向量（768维）
    生产环境应替换为真正的 embedding 模型
    """
    dim = 768
    text_hash = hashlib.sha256(f"{text}|{model}".encode()).hexdigest()

    # 用哈希生成确定性向量（占位方案）
    np.random.seed(int(text_hash[:8], 16))
    vector = np.random.randn(dim).astype(np.float32)
    vector = vector / np.linalg.norm(vector)  # 归一化

    return vector.tolist()


def embed_batch(texts: list, model: str = "default") -> list:
    """批量文本转向量"""
    return [embed_text(t, model) for t in texts]


def cosine_similarity(vec_a: list, vec_b: list) -> float:
    """计算两个向量的余弦相似度"""
    a = np.array(vec_a)
    b = np.array(vec_b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))