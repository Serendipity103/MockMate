"""知识条目数据模型"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class KnowledgeItem:
    """知识库中的一条知识条目"""

    id: str  # 唯一标识（文件路径）
    title: str
    content: str
    category: str = ""  # 分类：AI/LLM, Python, 数据库, 算法, 计算机网络, 操作系统
    tags: List[str] = field(default_factory=list)
    difficulty: str = "中"  # 难/中/易
    source: str = ""  # 来源：题库(data/questions/) / 知识库(Knowledge Base) / Quill KB
    file_path: str = ""  # 文件系统路径
    created_at: str = ""  # 创建时间
    updated_at: str = ""  # 更新时间

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "category": self.category,
            "tags": self.tags,
            "difficulty": self.difficulty,
            "source": self.source,
            "file_path": self.file_path,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class InterviewRecord:
    """面试记录"""

    question: str
    user_answer: str
    judge_result: str = ""  # 正确/不足/错误
    follow_ups: List[dict] = field(default_factory=list)  # [{question, answer, judge_result}]
    correction: str = ""  # 纠错内容
    final_result: str = ""  # 最终评判结果（考虑追问/纠错后）
    completion_weight: float = 1.0  # 完成度权重


@dataclass
class InterviewSession:
    """一场面试会话"""

    id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    direction: str = "综合"  # 面试方向
    difficulty: str = "中"
    total_questions: int = 10
    records: List[InterviewRecord] = field(default_factory=list)
    current_index: int = 0  # 当前题号（0-based）
    completed: bool = False
    saved_midway: bool = False  # 是否中途保存退出
