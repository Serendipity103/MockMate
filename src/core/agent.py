"""Agent 多轮对话引擎（模拟面试状态机）

状态机：出题(QUESTION) → 评判(JUDGE) → 正确(下一题) / 不足(FOLLOW_UP) / 错误(CORRECT)
"""

from enum import Enum, auto
from dataclasses import dataclass, field
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from .prompts import (
    SYSTEM_ROLE_INTERVIEWER,
    QUESTION_PROMPT,
    JUDGE_PROMPT,
    FOLLOW_UP_PROMPT,
    CORRECT_PROMPT,
    SCORING_PROMPT,
)
from .cost_tracker import CostTracker

log = logging.getLogger(__name__)


class AgentState(Enum):
    """Agent 状态枚举"""

    IDLE = auto()  # 空闲
    QUESTION = auto()  # 出题
    JUDGE = auto()  # 评判
    FOLLOW_UP = auto()  # 追问
    CORRECT = auto()  # 纠错
    SCORING = auto()  # 评分
    FINISHED = auto()  # 结束


@dataclass
class InterviewRecord:
    """单题面试记录"""

    question_number: int
    question: str
    answer: str = ""
    judge_result: str = ""  # 正确 / 不足 / 错误
    judge_reason: str = ""
    follow_ups: List[Dict[str, str]] = field(default_factory=list)
    correction: str = ""
    final_result: str = ""  # 最终评判结果
    completion_weight: float = 1.0  # 完成度权重


@dataclass
class InterviewConfig:
    """面试配置"""

    direction: str = "综合"
    difficulty: str = "中"
    total_questions: int = 10
    max_follow_ups: int = 2
    context_window: int = 3
    skip_intro: bool = False  # 是否跳过自我介绍题目
    questions: List[str] = field(default_factory=list)  # 可选：预设题目列表


class InterviewAgent:
    """AI 面试官 Agent"""

    def __init__(
        self,
        config: InterviewConfig,
        llm_call: callable,
        cost_tracker: CostTracker,
        question_source: Optional[callable] = None,
    ) -> None:
        """
        Args:
            config: 面试配置
            llm_call: LLM 调用函数 (messages) -> (response, usage_dict)
            cost_tracker: 成本追踪器
            question_source: 题目来源函数 (direction, count) -> List[str]
        """
        self.config = config
        self._llm_call = llm_call
        self._cost_tracker = cost_tracker
        self._question_source = question_source

        # 状态
        self.state = AgentState.IDLE
        self.records: List[InterviewRecord] = []
        self.current_record: Optional[InterviewRecord] = None
        self.current_index: int = 0
        self.follow_up_count: int = 0
        self.session_id: str = datetime.now().strftime("%Y%m%d%H%M%S")

        # 对话上下文（3 轮滑动窗口，仅用于面试进行中）
        self._context: List[Dict[str, str]] = []

    def start(self) -> str:
        """启动面试，生成第一道题

        Returns:
            AI 面试官开场白 + 第一道题
        """
        self.state = AgentState.QUESTION
        # 获取预置题目或生成
        if self.config.questions:
            self._cached_questions = list(self.config.questions)
        elif self._question_source:
            self._cached_questions = self._question_source(
                self.config.direction, self.config.total_questions
            )
        else:
            self._cached_questions = self._generate_default_questions()

        # 跳过自我介绍：从题目列表中移除，减少总题数
        if self.config.skip_intro and self._cached_questions:
            filtered = [q for q in self._cached_questions if "自我介绍" not in q]
            if len(filtered) < len(self._cached_questions):
                self._cached_questions = filtered
                self.config.total_questions = max(1, len(filtered))
                log.info("已跳过自我介绍，实际题目数: %d", self.config.total_questions)

        greeting = f"你好！我是AI面试官，接下来对你进行{self.config.direction}方向的模拟面试。共{self.config.total_questions}道题，难度{self.config.difficulty}。准备好了吗？我们开始吧！"
        question = self._get_next_question()

        self._add_context("assistant", greeting)
        return f"{greeting}\n\n{question}"

    def answer(self, user_answer: str) -> str:
        """用户回答后 Agent 的响应

        Args:
            user_answer: 用户的回答内容

        Returns:
            AI 面试官的响应
        """
        if self.state == AgentState.FINISHED:
            return "面试已经结束了。"

        self._add_context("user", user_answer)

        if self.current_record is None:
            return self._handle_question_phase(user_answer)

        # 记录用户回答
        self.current_record.answer = user_answer

        if self.state == AgentState.FOLLOW_UP:
            # 追问后的回答，重新评判
            self.follow_up_count += 1
            self.current_record.follow_ups.append(
                {
                    "question": self._last_follow_up_question,
                    "answer": user_answer,
                }
            )
            return self._judge_answer()
        else:
            # 正常出题后的回答
            return self._judge_answer()

    def _handle_question_phase(self, user_answer: str) -> str:
        """处理特殊状态下的回答（如开场后的首次回答）"""
        return self._get_next_question()

    def _judge_answer(self) -> str:
        """评判用户回答"""
        self.state = AgentState.JUDGE

        messages = self._build_judge_messages()
        response, usage = self._llm_call(messages)
        self._record_cost("interview_judge", usage)

        # 解析评判结果
        judge_result, judge_reason = self._parse_judge_result(response)
        self.current_record.judge_result = judge_result
        self.current_record.judge_reason = judge_reason
        self._add_context("assistant", response)

        if judge_result == "正确":
            return self._handle_correct()
        elif judge_result == "不足":
            return self._handle_insufficient(judge_reason)
        else:
            return self._handle_wrong(judge_reason)

    def _handle_correct(self) -> str:
        """处理回答正确 → 进入下一题"""
        self.current_record.final_result = "正确"
        self.current_record.completion_weight = 1.0

        self.current_index += 1
        if self.current_index >= self.config.total_questions:
            return self._finish_interview()

        reward = f"很好！回答正确。"
        self._add_context("assistant", reward)
        next_q = self._get_next_question()
        return f"{reward}\n\n{next_q}"

    def _handle_insufficient(self, reason: str) -> str:
        """处理回答不足 → 进入追问（或转为纠错）"""
        if self.follow_up_count >= self.config.max_follow_ups:
            # 追问达上限，转为纠错
            self.current_record.final_result = "回答不足且未纠正"
            self.current_record.completion_weight = 0.5
            return self._correct_answer(reason, is_insufficient=True)

        # 进入追问
        self.state = AgentState.FOLLOW_UP
        self.follow_up_count += 1

        messages = self._build_follow_up_messages(reason)
        response, usage = self._llm_call(messages)
        self._record_cost("interview_question", usage)
        self._last_follow_up_question = response
        self._add_context("assistant", response)

        return response

    def _handle_wrong(self, reason: str) -> str:
        """处理回答错误 → 纠错"""
        self.current_record.final_result = "错误"
        self.current_record.completion_weight = 1.0
        return self._correct_answer(reason, is_insufficient=False)

    def _correct_answer(
        self, reason: str, is_insufficient: bool = False
    ) -> str:
        """纠错 → 进入下一题"""
        self.state = AgentState.CORRECT

        messages = self._build_correct_messages(reason)
        response, usage = self._llm_call(messages)
        self._record_cost("interview_question", usage)
        self.current_record.correction = response
        self._add_context("assistant", response)

        self.follow_up_count = 0  # 重置追问计数
        self.current_index += 1

        if self.current_index >= self.config.total_questions:
            result = self._finish_interview()
            return f"{response}\n\n{result}"

        next_q = self._get_next_question()
        return f"{response}\n\n{next_q}"

    def _get_next_question(self) -> str:
        """获取下一道面试题"""
        self.state = AgentState.QUESTION
        self.follow_up_count = 0

        idx = self.current_index
        if idx < len(self._cached_questions):
            question = self._cached_questions[idx]
        else:
            question = f"请简述你对{self.config.direction}方向的理解。"
            # 使用 LLM 生成题目
            messages = self._build_question_messages()
            response, usage = self._llm_call(messages)
            self._record_cost("interview_question", usage)
            question = response

        self.current_record = InterviewRecord(
            question_number=idx + 1, question=question
        )
        self.records.append(self.current_record)

        self._add_context("assistant", question)
        formatted = f"第{idx + 1}题：{question}"
        return formatted

    def _finish_interview(self) -> str:
        """结束面试并评分"""
        self.state = AgentState.SCORING

        # 使用完整面试记录评分（不受滑动窗口限制）
        messages = self._build_scoring_messages()
        response, usage = self._llm_call(messages)
        self._record_cost("interview_score", usage)

        self.state = AgentState.FINISHED

        # 解析评分
        score_data = self._parse_scoring_result(response)
        score_data["completion_rate"] = self._calculate_completion_rate()
        score_data["raw_response"] = response

        self._score_result = score_data
        return response

    def save_midway(self) -> dict:
        """保存当前进度（中途退出）

        Returns:
            包含当前评分、完成率和记录的字典
        """
        # 处理当前进行中的题目
        if self.current_record and not self.current_record.final_result:
            if self.current_record.answer:
                # 已回答但未完成追问/评判
                self.current_record.final_result = "回答不足且未纠正"
                self.current_record.completion_weight = 0.5
            else:
                # 尚未回答
                self.current_record.final_result = "未作答"
                self.current_record.completion_weight = 0

        self.state = AgentState.FINISHED

        completion_rate = self._calculate_completion_rate()
        partial_score = self._calculate_partial_score()
        return {
            "session_id": self.session_id,
            "direction": self.config.direction,
            "difficulty": self.config.difficulty,
            "total_questions": self.config.total_questions,
            "records": [
                {
                    "question_number": r.question_number,
                    "question": r.question,
                    "answer": r.answer,
                    "judge_result": r.judge_result,
                    "final_result": r.final_result,
                    "completion_weight": r.completion_weight,
                }
                for r in self.records
            ],
            "completion_rate": completion_rate,
            "partial_score": partial_score,
            "saved_midway": True,
        }

    def _calculate_completion_rate(self) -> float:
        """计算完成率"""
        if self.config.total_questions == 0:
            return 100.0
        total_weight = sum(r.completion_weight for r in self.records)
        # 未出的题计为 0
        return round(total_weight / self.config.total_questions * 100, 1)

    # ========================
    # Prompt 构建方法
    # ========================

    def _build_role_text(self) -> str:
        return SYSTEM_ROLE_INTERVIEWER.format(
            direction=self.config.direction,
            difficulty=self.config.difficulty,
            total_questions=self.config.total_questions,
            current_index=self.current_index + 1,
            max_follow_ups=self.config.max_follow_ups,
        )

    def _build_question_messages(self) -> list:
        asked = [r.question for r in self.records]
        prompt = QUESTION_PROMPT.format(
            role=self._build_role_text(),
            context=self._get_context_text(),
            asked_questions="\n".join(f"- {q}" for q in asked),
        )
        return [{"role": "user", "content": prompt}]

    def _build_judge_messages(self) -> list:
        prompt = JUDGE_PROMPT.format(
            role=self._build_role_text(),
            question=self.current_record.question,
            answer=self.current_record.answer,
            follow_up_count=self.follow_up_count,
            max_follow_ups=self.config.max_follow_ups,
        )
        return [{"role": "user", "content": prompt}]

    def _build_follow_up_messages(self, reason: str) -> list:
        prompt = FOLLOW_UP_PROMPT.format(
            role=self._build_role_text(),
            question=self.current_record.question,
            answer=self.current_record.answer,
            judge_reason=reason,
            follow_up_count=self.follow_up_count,
            max_follow_ups=self.config.max_follow_ups,
        )
        return [{"role": "user", "content": prompt}]

    def _build_correct_messages(self, reason: str) -> list:
        prompt = CORRECT_PROMPT.format(
            role=self._build_role_text(),
            question=self.current_record.question,
            answer=self.current_record.answer,
            judge_reason=reason,
        )
        return [{"role": "user", "content": prompt}]

    def _build_scoring_messages(self) -> list:
        """构建评分 Prompt（传入完整面试记录）"""
        transcript_parts = []
        for r in self.records:
            transcript_parts.append(f"--- 第{r.question_number}题 ---")
            transcript_parts.append(f"题目：{r.question}")
            transcript_parts.append(f"回答：{r.answer}")
            if r.judge_result:
                transcript_parts.append(f"评判：{r.judge_result} - {r.judge_reason}")
            for fu in r.follow_ups:
                transcript_parts.append(f"追问：{fu['question']}")
                transcript_parts.append(f"追问回答：{fu['answer']}")
            if r.correction:
                transcript_parts.append(f"纠错：{r.correction}")
            transcript_parts.append("")

        prompt = SCORING_PROMPT.format(
            direction=self.config.direction,
            difficulty=self.config.difficulty,
            total_questions=self.config.total_questions,
            interview_transcript="\n".join(transcript_parts),
        )
        return [{"role": "user", "content": prompt}]

    # ========================
    # 辅助方法
    # ========================

    def _add_context(self, role: str, content: str) -> None:
        """添加上下文消息（维护滑动窗口）"""
        self._context.append({"role": role, "content": content})
        # 保持滑动窗口（每个 Q&A 回合 = user + assistant 两条消息）
        max_messages = self.config.context_window * 2
        if len(self._context) > max_messages:
            self._context = self._context[-max_messages:]

    def _get_context_text(self) -> str:
        """获取上下文文本"""
        if not self._context:
            return "（这是面试的开始，没有历史上下文）"
        return "\n".join(
            f"[{m['role']}] {m['content'][:200]}" for m in self._context[-6:]
        )

    def _parse_judge_result(self, response: str) -> tuple:
        """解析评判结果（严格正则 + 多策略降级）"""
        import re

        text = response or ""
        result = "不足"  # 默认保守为"不足"，避免对模糊回答判"正确"
        reason = ""

        # 策略 1：精确匹配 `评判：[正确|不足|错误]` 或 `评判: ...` 这一行（允许 ** 加粗、可含括号说明）
        m = re.search(r"评判\s*[：:]\s*\**\s*(正确|不足|错误)\**", text)
        if m:
            label = m.group(1).strip()
            if label in ("正确", "不足", "错误"):
                result = label
            # 抽取该行的剩余文字作为理由
            line_end = text.find("\n", m.end())
            tail = text[m.end():line_end if line_end != -1 else len(text)].strip("：: **\n ")
            # 去掉可能的 `理由：xxx` 子段
            sub = re.search(r"理由\s*[：:]\s*(.+)$", tail)
            if sub:
                reason = sub.group(1).strip(" **")
            elif tail and tail not in ("正确", "不足", "错误"):
                reason = tail

        # 策略 2：未匹配到标准行 —— 扫描全文字段提取标签（带括号避免误伤）
        if result == "不足":
            for kw in ("错误", "不正确", "答错", "错误❌"):
                if re.search(rf"[(\[【]\s*{kw}\s*[)\]】]", text) or kw in text[:200]:
                    result = "错误"
                    break
            else:
                if re.search(r"[(\[【]\s*不足\s*[)\]】]", text) or re.search(r"回答不足|回答不够|部分正确", text):
                    result = "不足"

        # 策略 3：抽取"理由"段
        if not reason:
            m2 = re.search(r"理由\s*[：:]\s*(.+?)(?:\n|$)", text)
            if m2:
                reason = m2.group(1).strip(" **")

        # 兜底：以评判后第一段非空内容做理由
        if not reason:
            for line in text.split("\n"):
                line = line.strip(" **\n")
                if line and not line.startswith("评判") and len(line) > 4:
                    reason = line
                    break

        return result, reason or text[:100] or "评判已完成"

    def _parse_scoring_result(self, response: str) -> dict:
        """解析评分结果"""
        score = {"total": 0}
        for line in response.split("\n"):
            line = line.strip()
            if "总分" in line:
                try:
                    # 提取数字
                    import re
                    nums = re.findall(r"\d+", line)
                    if nums:
                        score["total"] = int(nums[0])
                except ValueError:
                    pass
        return score

    def _record_cost(self, record_type: str, usage: dict) -> None:
        """记录成本"""
        if self._cost_tracker is not None and usage.get("prompt_tokens", 0) > 0:
            self._cost_tracker.record(
                record_type,
                usage.get("prompt_tokens", 0),
                usage.get("completion_tokens", 0),
            )

    def _generate_default_questions(self) -> List[str]:
        """生成默认题目列表"""
        return [
            "请做一下自我介绍",
            "请解释一下什么是RAG（检索增强生成）？",
            "Python中的装饰器是什么？有什么作用？",
            "请解释TCP三次握手的过程",
            "什么是索引？为什么索引能提高查询速度？",
            "请解释进程和线程的区别",
            "请用Python写一个快速排序算法",
            "什么是API Rate Limiting？如何实现？",
            "请谈谈你对AIGC的理解",
            "你在项目中遇到的最大挑战是什么？如何解决的？",
        ][: self.config.total_questions]

    def _calculate_partial_score(self) -> int:
        """基于已完成题目计算部分得分（中途退出用）

        规则：
        - 正确 → 100% 分值
        - 回答不足 → 50% 分值  
        - 错误/未作答 → 0% 分值
        每题分值 = 100 / total_questions
        """
        if self.config.total_questions == 0:
            return 0
        per_question = 100 / self.config.total_questions
        total = 0.0
        for r in self.records:
            if r.final_result == "正确":
                total += per_question
            elif r.final_result and "不足" in r.final_result:
                total += per_question * 0.5
            # 错误、未作答 → 0
        return round(total)

    def get_archive_data(self, saved_midway: bool = False, partial_score: int = 0) -> dict:
        """获取用于归档的完整会话数据

        Args:
            saved_midway: 是否为中途保存
            partial_score: 中途保存时的部分得分

        Returns:
            archive_data 字典，包含 session、score、completion_rate、transcript
        """
        records_data = [
            {
                "question_number": r.question_number,
                "question": r.question,
                "answer": r.answer,
                "judge_result": r.judge_result,
                "judge_reason": r.judge_reason,
                "final_result": r.final_result,
                "completion_weight": r.completion_weight,
            }
            for r in self.records
        ]

        session = {
            "direction": self.config.direction,
            "difficulty": self.config.difficulty,
            "total_questions": self.config.total_questions,
            "records": records_data,
            "saved_midway": saved_midway,
        }

        transcript = ""
        if hasattr(self, "_score_result") and self._score_result:
            transcript = self._score_result.get("raw_response", "")

        score_val = partial_score if saved_midway else self.score or 0
        return {
            "session": session,
            "score": score_val,
            "completion_rate": self.completion_rate,
            "transcript": transcript,
            "saved_midway": saved_midway,
        }

    @property
    def score(self) -> Optional[int]:
        """获取评分（面试结束后可用）"""
        if hasattr(self, "_score_result"):
            return self._score_result.get("total")
        return None

    @property
    def completion_rate(self) -> float:
        """获取完成率"""
        return self._calculate_completion_rate()
