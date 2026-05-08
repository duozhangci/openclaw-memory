"""OpenClaw Memory Engine v3 - Learning Loop（学习循环）"""

import time
from memory.writer import update_memory


def update_policy(memory: dict, action: str, outcome: str) -> dict:
    """
    学习循环：根据行为结果调整策略偏好

    memory: 当前记忆状态
    action: 执行的行动（MESSAGE/WAIT/BACK_OFF 等）
    outcome: 结果（positive/negative/neutral）
    """
    reward = _evaluate_outcome(outcome)

    # 初始化学习参数
    if "learning" not in memory:
        memory["learning"] = {
            "risk_bias": 0.0,
            "message_frequency": 0.5,
            "successful_patterns": [],
            "failed_patterns": [],
            "total_interactions": 0,
            "total_positive": 0,
        }

    learning = memory["learning"]
    learning["total_interactions"] += 1

    if reward < 0:
        # 负面结果 → 增加风险偏好、降低消息频率
        learning["risk_bias"] = min(learning["risk_bias"] + 0.1, 1.0)
        learning["message_frequency"] = max(learning["message_frequency"] - 0.1, 0.1)
        learning["failed_patterns"].append({
            "action": action,
            "outcome": outcome,
            "timestamp": time.time(),
        })
        # 只保留最近 50 条
        learning["failed_patterns"] = learning["failed_patterns"][-50:]

    elif reward > 0:
        # 正面结果 → 降低风险偏好、增加消息频率
        learning["risk_bias"] = max(learning["risk_bias"] - 0.05, 0.0)
        learning["message_frequency"] = min(learning["message_frequency"] + 0.05, 1.0)
        learning["successful_patterns"].append({
            "action": action,
            "outcome": outcome,
            "timestamp": time.time(),
        })
        learning["total_positive"] += 1
        learning["successful_patterns"] = learning["successful_patterns"][-50:]

    else:
        # 中性结果 → 微调
        pass

    memory["learning"] = learning
    return memory


def get_policy_suggestion(memory: dict) -> dict:
    """基于学习历史给出策略建议"""
    learning = memory.get("learning", {})

    risk_bias = learning.get("risk_bias", 0.0)
    msg_freq = learning.get("message_frequency", 0.5)
    total = learning.get("total_interactions", 0)
    positive = learning.get("total_positive", 0)

    success_rate = positive / total if total > 0 else 0.5

    # 根据学习结果推荐策略
    if risk_bias > 0.6:
        recommended = "BACK_OFF"
        confidence = risk_bias
    elif risk_bias > 0.3:
        recommended = "WAIT"
        confidence = 0.6
    elif msg_freq > 0.7 and success_rate > 0.6:
        recommended = "MESSAGE"
        confidence = msg_freq * success_rate
    else:
        recommended = "STABLE"
        confidence = 0.5

    return {
        "recommended_action": recommended,
        "confidence": round(confidence, 2),
        "risk_bias": round(risk_bias, 2),
        "message_frequency": round(msg_freq, 2),
        "success_rate": round(success_rate, 2),
        "total_interactions": total,
    }


def _evaluate_outcome(outcome: str) -> float:
    """评估结果分值"""
    scores = {
        "positive": 1.0,
        "good": 0.8,
        "neutral": 0.0,
        "negative": -0.5,
        "bad": -1.0,
    }
    return scores.get(outcome.lower(), 0.0)