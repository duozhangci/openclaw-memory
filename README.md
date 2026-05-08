# OpenClaw Memory Engine v3

> 🧠 Vector Memory + Learning + Personality Layer

向量记忆引擎 + 行为学习循环 + 人格偏置调整，为 [OpenClaw v6](https://github.com/duobao/openclaw-v6) 提供记忆基础设施。

## 架构

```
写入 → Embedder → VectorStore (FAISS)
                 ↕
查询 → Retriever → 语义搜索
                 ↕
学习 → LearningLoop → 策略偏置调整
```

## 核心模块

| 模块 | 文件 | 功能 |
|------|------|------|
| 向量存储 | `vector_store.py` | FAISS 索引管理，增删查 |
| 嵌入器 | `embedder.py` | 文本→向量（可替换为真实模型） |
| 检索器 | `retriever.py` | 语义搜索 + 精确检索 + 最近记忆 |
| 写入器 | `writer.py` | JSON 持久化存储 |
| 学习循环 | `learning_loop.py` | 行为结果→策略偏置调整 |

## 学习循环

```
行为结果 → 评估(reward) → 调整偏置
  ├─ 负面: risk_bias ↑, msg_freq ↓, 记录失败模式
  └─ 正面: risk_bias ↓, msg_freq ↑, 记录成功模式
```

- `risk_bias`: 风险偏好（0-1），越高越保守
- `message_frequency`: 消息频率偏好（0-1）
- `successful_patterns`: 成功行动记录
- `failed_patterns`: 失败行动记录

## 快速开始

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8401
```

## API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| POST | `/store` | 存入新记忆 |
| POST | `/search` | 语义搜索 |
| GET | `/recent` | 获取最近记忆 |
| POST | `/learn` | 学习循环（行为结果→策略调整） |
| GET | `/policy-suggestion` | 获取策略建议 |
| PUT | `/update` | 更新记忆 |
| DELETE | `/delete/{id}` | 删除记忆 |

## 与 OpenClaw v6 对接

```python
# v6 的 memory.py 中设置环境变量指向 Memory Engine
MEMORY_ENGINE_URL = "http://localhost:8401"

# 存入记忆
requests.post(f"{MEMORY_ENGINE_URL}/store", json={
    "content": "与XX吵架后被冷战",
    "category": "conflict",
    "tags": ["冷战", "吵架"]
})

# 检索记忆
requests.post(f"{MEMORY_ENGINE_URL}/search", json={
    "query": "最近关系状况",
    "k": 5
})

# 学习
requests.post(f"{MEMORY_ENGINE_URL}/learn", json={
    "memory_id": "mem_123",
    "action": "MESSAGE",
    "outcome": "negative"
})
```

## License

MIT