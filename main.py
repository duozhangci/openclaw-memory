"""OpenClaw Memory Engine v3 - API 入口"""

from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional
from memory.vector_store import VectorStore
from memory.embedder import embed_text
from memory.retriever import Retriever
from memory.writer import write_memory, update_memory, delete_memory
from memory.learning_loop import update_policy, get_policy_suggestion

app = FastAPI(
    title="OpenClaw Memory Engine v3",
    description="Vector Memory + Learning + Personality Layer",
    version="3.0.0",
)

# 初始化
store = VectorStore(dim=768)
retriever = Retriever(store)


# ─── 请求模型 ───

class StoreRequest(BaseModel):
    content: str = Field(..., description="记忆内容")
    category: str = Field("general", description="分类")
    tags: list[str] = Field(default_factory=list, description="标签")
    source: str = Field("manual", description="来源")
    metadata: dict = Field(default_factory=dict, description="元数据")


class SearchRequest(BaseModel):
    query: str = Field(..., description="搜索查询")
    k: int = Field(5, description="返回数量")
    threshold: float = Field(0.3, description="最低相似度")


class LearnRequest(BaseModel):
    memory_id: str = Field(..., description="记忆 ID")
    action: str = Field(..., description="执行的行动")
    outcome: str = Field(..., description="结果: positive/negative/neutral")


class UpdateRequest(BaseModel):
    memory_id: str = Field(..., description="记忆 ID")
    updates: dict = Field(..., description="更新内容")


# ─── API 端点 ───

@app.get("/health")
def health():
    return {"status": "ok", "service": "openclaw-memory-v3", "vectors": store.size}


@app.post("/store")
def store_memory(req: StoreRequest):
    """存入新记忆"""
    vector = embed_text(req.content)
    idx = store.add(vector, f"mem_{store.size}", {
        "content": req.content,
        "category": req.category,
        "tags": req.tags,
        "source": req.source,
    })
    entry = write_memory(
        content=req.content,
        category=req.category,
        tags=req.tags,
        source=req.source,
        metadata=req.metadata,
    )
    return {"success": True, "id": entry["id"], "vector_index": idx}


@app.post("/search")
def search_memory(req: SearchRequest):
    """语义搜索记忆"""
    results = retriever.retrieve(req.query, k=req.k, threshold=req.threshold)
    return {"results": results, "count": len(results)}


@app.get("/recent")
def recent_memories(k: int = 10):
    """获取最近记忆"""
    results = retriever.retrieve_recent(k=k)
    return {"results": results, "count": len(results)}


@app.post("/learn")
def learn_from_outcome(req: LearnRequest):
    """学习循环：从行为结果中学习"""
    memory = {"learning": {}}
    updated = update_policy(memory, req.action, req.outcome)
    return {"success": True, "learning": updated.get("learning", {})}


@app.get("/policy-suggestion")
def policy_suggestion():
    """获取策略建议"""
    return get_policy_suggestion({})


@app.put("/update")
def update_memory_api(req: UpdateRequest):
    """更新记忆"""
    result = update_memory(req.memory_id, req.updates)
    return result


@app.delete("/delete/{memory_id}")
def delete_memory_api(memory_id: str):
    """删除记忆"""
    result = delete_memory(memory_id)
    return result