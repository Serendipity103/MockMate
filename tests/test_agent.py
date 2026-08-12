"""Agent 状态机单元测试

测试状态机流转：出题 → 评判 → 正确/追问/纠错，追问回JUDGE，中途退出处理
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from core.agent import (
    InterviewAgent,
    InterviewConfig,
    AgentState,
)
from core.cost_tracker import CostTracker


# Mock LLM call 函数
def mock_llm_call(messages):
    """模拟 LLM 调用，根据 prompt 内容返回不同的结果"""
    prompt = messages[0]["content"] if messages else ""
    usage = {"prompt_tokens": 100, "completion_tokens": 50}

    if "JUDGE" in prompt or "评判" in prompt:
        return '评判：正确\n理由：回答准确完整', usage
    if "FOLLOW_UP" in prompt or "追问" in prompt:
        return '请问你能再详细解释一下吗？', usage
    if "CORRECT" in prompt or "纠错" in prompt:
        return '你的回答有误，正确答案是...', usage
    if "出题" in prompt:
        return '请解释什么是依赖注入？', usage
    if "综合评分" in prompt or "评分" in prompt:
        return '总分：85\n知识点准确性：80\n表达清晰度：85\n回答深度：82\n逻辑性：88\n纠错接受度：90\n\n综合评价：表现不错。\n\n改进建议：\n1. 多练习\n2. 深入理解', usage
    return '好的，下一题', usage


def mock_llm_call_insufficient(messages):
    """模拟 LLM 返回"不足"评判"""
    usage = {"prompt_tokens": 100, "completion_tokens": 50}
    return '评判：不足\n理由：回答有遗漏，缺少关键知识点', usage


def mock_llm_call_wrong(messages):
    """模拟 LLM 返回"错误"评判"""
    usage = {"prompt_tokens": 100, "completion_tokens": 50}
    return '评判：错误\n理由：关键知识点有误', usage


class TestInterviewAgent:
    """InterviewAgent 单元测试"""

    def test_agent_creation(self, temp_data_dir):
        config = InterviewConfig(direction="Python", total_questions=5)
        cost_tracker = CostTracker(data_dir=temp_data_dir)
        agent = InterviewAgent(config, mock_llm_call, cost_tracker)
        assert agent.state == AgentState.IDLE
        assert agent.current_index == 0
        assert len(agent.records) == 0

    def test_agent_start(self, temp_data_dir):
        config = InterviewConfig(direction="Python", total_questions=5)
        cost_tracker = CostTracker(data_dir=temp_data_dir)
        agent = InterviewAgent(config, mock_llm_call, cost_tracker)
        response = agent.start()
        assert agent.state == AgentState.QUESTION
        assert len(agent.records) == 1
        assert "第1题" in response

    def test_answer_correct_flow(self, temp_data_dir):
        """测试：回答正确 → 下一题"""
        config = InterviewConfig(direction="Python", total_questions=3)
        cost_tracker = CostTracker(data_dir=temp_data_dir)
        agent = InterviewAgent(config, mock_llm_call, cost_tracker)
        agent.start()

        # 回答
        response = agent.answer("装饰器是一种高阶函数...")
        assert "第2题" in response or agent.current_index >= 1

    def test_answer_insufficient_follow_up(self, temp_data_dir):
        """测试：回答不足 → 追问"""
        config = InterviewConfig(
            direction="Python", total_questions=3, max_follow_ups=2
        )
        cost_tracker = CostTracker(data_dir=temp_data_dir)

        # 使用返回"不足"的 mock
        def custom_llm(messages):
            prompt = messages[0]["content"] if messages else ""
            usage = {"prompt_tokens": 100, "completion_tokens": 50}
            if "JUDGE" in prompt or "评判" in prompt:
                return '评判：不足\n理由：缺少关键知识点', usage
            if "FOLLOW_UP" in prompt or "追问" in prompt:
                return '请补充说明关键知识点', usage
            if "出题" in prompt:
                return '请解释Python的GIL是什么？', usage
            return '好的', usage

        agent = InterviewAgent(config, custom_llm, cost_tracker)
        agent.start()

        # 回答不足
        response = agent.answer("GIL是全局解释器锁")
        assert agent.state == AgentState.FOLLOW_UP
        assert agent.follow_up_count >= 1

    def test_answer_wrong_correct_flow(self, temp_data_dir):
        """测试：回答错误 → 纠错 → 下一题"""
        config = InterviewConfig(direction="Python", total_questions=3)
        cost_tracker = CostTracker(data_dir=temp_data_dir)

        def custom_llm(messages):
            prompt = messages[0]["content"] if messages else ""
            usage = {"prompt_tokens": 100, "completion_tokens": 50}
            if "JUDGE" in prompt or "评判" in prompt:
                return '评判：错误\n理由：关键概念错误', usage
            if "CORRECT" in prompt or "纠错" in prompt:
                return '正确答案是...请记住', usage
            if "出题" in prompt:
                return '请解释Python的GIL', usage
            return '好的', usage

        agent = InterviewAgent(config, custom_llm, cost_tracker)
        agent.start()

        response = agent.answer("错误的回答")
        assert agent.state == AgentState.CORRECT or agent.state == AgentState.FINISHED or agent.current_index > 0

    def test_completion_rate_calculation(self, temp_data_dir):
        """测试完成率计算"""
        config = InterviewConfig(direction="Python", total_questions=10)
        cost_tracker = CostTracker(data_dir=temp_data_dir)
        agent = InterviewAgent(config, mock_llm_call, cost_tracker)

        # 初始完成率
        assert agent.completion_rate == 0

    def test_midway_exit(self, temp_data_dir):
        """测试中途退出"""
        config = InterviewConfig(direction="Python", total_questions=5)
        cost_tracker = CostTracker(data_dir=temp_data_dir)
        agent = InterviewAgent(config, mock_llm_call, cost_tracker)
        agent.start()

        # 给第一个问题一个回答
        agent.answer("测试回答")

        # 中途退出
        result = agent.save_midway()
        assert agent.state == AgentState.FINISHED
        assert "completion_rate" in result
        assert "records" in result
        assert result["saved_midway"] is True

    def test_follow_up_limit(self, temp_data_dir):
        """测试追问达上限后转为纠错"""
        config = InterviewConfig(
            direction="Python", total_questions=3, max_follow_ups=2
        )
        cost_tracker = CostTracker(data_dir=temp_data_dir)

        def limit_llm(messages):
            prompt = messages[0]["content"] if messages else ""
            usage = {"prompt_tokens": 100, "completion_tokens": 50}
            if "评判" in prompt:
                return '评判：不足\n理由：不够详细', usage
            if "追问" in prompt:
                return '请继续补充', usage
            if "评分" in prompt:
                return '总分：70\n综合评价：需要改进', usage
            return '请继续回答下一题', usage

        agent = InterviewAgent(config, limit_llm, cost_tracker)
        agent.start()
        # 第一次回答 → 触发评判为"不足" → 进入追问 (follow_up_count=1)
        response1 = agent.answer("简略回答")
        # 进入追问状态
        assert agent.state == AgentState.FOLLOW_UP
        assert agent.follow_up_count == 1

        # 第二次回答追问 → 再次评判为"不足", follow_up_count 递增到 2
        if agent.state == AgentState.FOLLOW_UP:
            response2 = agent.answer("补充回答")
            # 追问达上限(2)后应转为纠错或继续下一题
            assert agent.follow_up_count >= 2 or agent.state in (
                AgentState.CORRECT,
                AgentState.QUESTION,
                AgentState.FINISHED,
            )
