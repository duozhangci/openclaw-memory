"""OpenClaw Memory Engine v3 - Memory Writer"""

import json
import time
from pathlib import Path

MEMORY_JSON_PATH = Path("data/memory.json")


def write_memory(
    content: str,
    category: str = "general",
    tags: list = None,
    source: str = "manual",
    metadata: dict = None,
) -> dict:
    """
    写入新记忆
    返回记忆条目
    """
    memory = _load_memory()
    entry = {
        "id": f"mem_{int(time.time() * 1000)}",
        "content": content,
        "category": category,
        "tags": tags or [],
        "source": source,
        "timestamp": time.time(),
        "metadata": metadata or {},
    }
    memory["entries"].append(entry)
    _save_memory(memory)
    return entry


def update_memory(memory_id: str, updates: dict) -> dict:
    """更新已有记忆"""
    memory = _load_memory()
    for entry in memory["entries"]:
        if entry["id"] == memory_id:
            entry.update(updates)
            entry["updated_at"] = time.time()
            _save_memory(memory)
            return entry
    return {"error": f"Memory {memory_id} not found"}


def delete_memory(memory_id: str) -> dict:
    """删除记忆"""
    memory = _load_memory()
    original_len = len(memory["entries"])
    memory["entries"] = [e for e in memory["entries"] if e["id"] != memory_id]
    if len(memory["entries"]) < original_len:
        _save_memory(memory)
        return {"deleted": memory_id}
    return {"error": f"Memory {memory_id} not found"}


def _load_memory() -> dict:
    """加载记忆文件"""
    if MEMORY_JSON_PATH.exists():
        with open(MEMORY_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"entries": [], "config": {}, "stats": {}}


def _save_memory(memory: dict):
    """保存记忆文件"""
    MEMORY_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MEMORY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)