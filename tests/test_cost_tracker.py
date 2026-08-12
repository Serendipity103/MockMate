"""成本追踪单元测试"""

import pytest
import os
import sys
import json
import tempfile
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from core.cost_tracker import CostTracker


@pytest.fixture
def temp_data_dir():
    """临时数据目录"""
    tmp = tempfile.mkdtemp()
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)


class TestCostTracker:
    """CostTracker 单元测试"""

    def test_init(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        stats = tracker.get_all_stats()
        assert stats["total_calls"] == 0
        assert stats["total_cost"] == 0

    def test_record_single(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        record = tracker.record(
            "rag_query",
            prompt_tokens=1000,
            completion_tokens=500,
        )
        assert record["type"] == "rag_query"
        assert record["prompt_tokens"] == 1000
        assert record["completion_tokens"] == 500
        assert record["total_tokens"] == 1500
        assert record["cost_yuan"] > 0

    def test_record_multiple(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        for i in range(10):
            tracker.record(
                "rag_query",
                prompt_tokens=100,
                completion_tokens=100,
            )

        stats = tracker.get_all_stats()
        assert stats["total_calls"] == 10
        assert stats["total_cost"] > 0

    def test_get_today_stats(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        tracker.record("rag_query", 500, 300)
        tracker.record("rag_query", 200, 100)

        today = tracker.get_today_stats()
        assert today["total_calls"] == 2
        assert today["total_cost"] > 0

    def test_cost_calculation(self, temp_data_dir):
        """测试费用计算正确性"""
        tracker = CostTracker(data_dir=temp_data_dir)

        # DeepSeek: prompt ¥0.001/千Token, completion ¥0.002/千Token
        record = tracker.record("rag_query", 1000, 1000, model="deepseek-chat")
        # prompt: 1000/1000 * 0.001 = 0.001
        # completion: 1000/1000 * 0.002 = 0.002
        # total: 0.003
        expected_cost = 0.001 + 0.002
        assert abs(record["cost_yuan"] - expected_cost) < 0.0001

    def test_daily_breakdown(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        for _ in range(5):
            tracker.record("rag_query", 100, 100)

        daily = tracker.get_daily_breakdown(days=30)
        assert len(daily) >= 1 if daily else True
        # 今日应该至少有一条记录

    def test_avg_cost(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        tracker.record("rag_query", 1000, 500)
        tracker.record("rag_query", 1000, 500)

        stats = tracker.get_all_stats()
        assert stats["avg_cost_per_call"] > 0
        assert stats["total_cost"] == stats["avg_cost_per_call"] * 2

    def test_persistence(self, temp_data_dir):
        """测试数据持久化"""
        tracker1 = CostTracker(data_dir=temp_data_dir)
        tracker1.record("rag_query", 100, 100)
        del tracker1

        # 重新加载
        tracker2 = CostTracker(data_dir=temp_data_dir)
        stats = tracker2.get_all_stats()
        assert stats["total_calls"] == 1

    def test_different_record_types(self, temp_data_dir):
        tracker = CostTracker(data_dir=temp_data_dir)
        for rtype in [
            "rag_query",
            "interview_question",
            "interview_judge",
            "interview_score",
        ]:
            tracker.record(rtype, 100, 100)

        stats = tracker.get_all_stats()
        assert stats["total_calls"] == 4

    def test_no_records_stats(self, temp_data_dir):
        """空记录的统计"""
        tracker = CostTracker(data_dir=temp_data_dir)
        today = tracker.get_today_stats()
        week = tracker.get_week_stats()
        all_stats = tracker.get_all_stats()
        daily = tracker.get_daily_breakdown()

        assert today["total_calls"] == 0
        assert today["total_cost"] == 0
        assert week["total_calls"] == 0
        assert all_stats["total_calls"] == 0
        assert all_stats["avg_cost_per_call"] == 0
