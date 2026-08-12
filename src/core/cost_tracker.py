"""Token 成本追踪模块"""

import json
import os
from datetime import datetime, date
from typing import Dict, List, Optional


class CostTracker:
    """追踪 API 调用的 Token 消耗和费用"""

    # DeepSeek 价格（单位：元/千Token），以实际价格为准
    PRICING = {
        "deepseek-chat": {"prompt": 0.001, "completion": 0.002},
        "deepseek-reasoner": {"prompt": 0.001, "completion": 0.002},
        "default": {"prompt": 0.001, "completion": 0.002},
    }

    def __init__(self, data_dir: str = "data") -> None:
        self._data_dir = data_dir
        self._records_file = os.path.join(data_dir, "cost_records.json")
        self._records: List[dict] = []
        self._load()

    def _load(self) -> None:
        """加载历史记录"""
        if os.path.exists(self._records_file):
            with open(self._records_file, "r", encoding="utf-8") as f:
                self._records = json.load(f)

    def _save(self) -> None:
        """保存记录到文件"""
        os.makedirs(self._data_dir, exist_ok=True)
        with open(self._records_file, "w", encoding="utf-8") as f:
            json.dump(self._records, f, ensure_ascii=False, indent=2)

    def record(
        self,
        record_type: str,
        prompt_tokens: int,
        completion_tokens: int,
        model: str = "deepseek-chat",
    ) -> dict:
        """记录一次 API 调用

        Args:
            record_type: 调用类型（rag_query / interview_question / interview_judge / interview_score）
            prompt_tokens: 输入 Token 数
            completion_tokens: 输出 Token 数
            model: 模型名称

        Returns:
            记录条目
        """
        pricing = self.PRICING.get(model, self.PRICING["default"])
        cost = (
            prompt_tokens / 1000 * pricing["prompt"]
            + completion_tokens / 1000 * pricing["completion"]
        )

        record = {
            "timestamp": datetime.now().isoformat(),
            "type": record_type,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
            "cost_yuan": round(cost, 6),
            "model": model,
        }
        self._records.append(record)
        self._save()
        return record

    def get_today_stats(self) -> dict:
        """获取今日统计"""
        today = date.today().isoformat()
        today_records = [
            r for r in self._records if r["timestamp"].startswith(today)
        ]
        return self._aggregate(today_records)

    def get_week_stats(self) -> dict:
        """获取本周统计"""
        from datetime import timedelta

        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        week_records = [
            r
            for r in self._records
            if r["timestamp"][:10] >= week_start.isoformat()
        ]
        return self._aggregate(week_records)

    def get_all_stats(self) -> dict:
        """获取全部统计"""
        return self._aggregate(self._records)

    def get_daily_breakdown(self, days: int = 30) -> List[dict]:
        """获取每日费用明细"""
        from collections import defaultdict

        daily: Dict[str, defaultdict] = {}
        for r in self._records:
            day = r["timestamp"][:10]
            if day not in daily:
                daily[day] = defaultdict(float)
            daily[day]["cost"] += r["cost_yuan"]
            daily[day]["tokens"] += r["total_tokens"]
            daily[day]["count"] += 1

        result = sorted(
            [{"date": d, **stats} for d, stats in daily.items()],
            key=lambda x: x["date"],
        )
        return result[-days:]

    def _aggregate(self, records: List[dict]) -> dict:
        """汇总统计"""
        total_cost = sum(r["cost_yuan"] for r in records)
        total_tokens = sum(r["total_tokens"] for r in records)
        return {
            "total_cost": round(total_cost, 6),
            "total_tokens": total_tokens,
            "total_calls": len(records),
            "avg_cost_per_call": (
                round(total_cost / len(records), 6) if records else 0
            ),
        }
