"""面试题生成器

基于知识库内容，使用 LLM 批量生成结构化面试题。
"""

import os
from typing import List, Dict, Optional

from .loader import load_all_knowledge
from .models import KnowledgeItem
from ..core.prompts import QUESTION_GEN_PROMPT


class QuestionGenerator:
    """面试题生成器"""

    # 默认分类和数量
    DEFAULT_CATEGORIES = [
        {"name": "AI/LLM", "count": 35, "difficulty": "中"},
        {"name": "Python", "count": 35, "difficulty": "中"},
        {"name": "数据库", "count": 18, "difficulty": "中"},
        {"name": "算法", "count": 18, "difficulty": "中"},
        {"name": "计算机网络", "count": 12, "difficulty": "中"},
        {"name": "操作系统", "count": 12, "difficulty": "中"},
    ]

    QUESTION_TYPES = ["概念理解", "实践应用", "代码实现"]

    def __init__(
        self,
        knowledge_base_path: str,
        questions_dir: str,
        llm_call: Optional[callable] = None,
    ) -> None:
        """
        Args:
            knowledge_base_path: 知识库路径
            questions_dir: 题目输出路径
            llm_call: LLM 调用函数 (messages) -> (response, usage)
        """
        self._knowledge_base_path = knowledge_base_path
        self._questions_dir = questions_dir
        self._llm_call = llm_call

    def generate_questions(
        self, categories: Optional[List[dict]] = None
    ) -> List[str]:
        """批量生成面试题

        Args:
            categories: 分类列表，默认使用 DEFAULT_CATEGORIES

        Returns:
            生成的文件路径列表
        """
        if categories is None:
            categories = self.DEFAULT_CATEGORIES

        # 加载知识库内容
        knowledge_items = load_all_knowledge(
            self._knowledge_base_path,
            self._questions_dir,
        )

        # 按分类组织知识
        knowledge_by_category = self._group_by_category(knowledge_items)

        generated_files = []
        for cat in categories:
            cat_name = cat["name"]
            count = cat["count"]
            difficulty = cat.get("difficulty", "中")

            # 获取该分类的知识内容
            cat_knowledge = knowledge_by_category.get(cat_name, [])
            knowledge_text = self._format_knowledge(cat_knowledge)

            for i in range(count):
                # 轮换题目类型
                q_type = self.QUESTION_TYPES[i % len(self.QUESTION_TYPES)]

                question_text = self._generate_single_question(
                    cat_name, difficulty, q_type, knowledge_text
                )

                if question_text:
                    filename = f"{cat_name.replace('/', '_')}_{i+1:03d}.md"
                    file_path = os.path.join(self._questions_dir, filename)
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(question_text)
                    generated_files.append(file_path)

        return generated_files

    def generate_single(
        self, category: str, difficulty: str = "中"
    ) -> Optional[str]:
        """生成单道面试题

        Args:
            category: 分类名称
            difficulty: 难度

        Returns:
            生成的题目 Markdown 文本
        """
        knowledge_items = load_all_knowledge(
            self._knowledge_base_path,
            self._questions_dir,
        )
        knowledge_by_category = self._group_by_category(knowledge_items)
        cat_knowledge = knowledge_by_category.get(category, [])
        knowledge_text = self._format_knowledge(cat_knowledge)

        return self._generate_single_question(
            category, difficulty, "概念理解", knowledge_text
        )

    def _generate_single_question(
        self,
        category: str,
        difficulty: str,
        q_type: str,
        knowledge_text: str,
    ) -> Optional[str]:
        """生成单道题目的内部方法"""
        if not self._llm_call:
            return self._fallback_question(category, difficulty, q_type)

        prompt = QUESTION_GEN_PROMPT.format(
            knowledge_content=knowledge_text
            if knowledge_text
            else f"（知识库中暂无 {category} 相关内容，请基于你的知识生成题目）",
            category=category,
            difficulty=difficulty,
            question_type=q_type,
        )

        messages = [{"role": "user", "content": prompt}]
        response, usage = self._llm_call(messages)
        return response

    def _fallback_question(
        self, category: str, difficulty: str, q_type: str
    ) -> str:
        """无 LLM 时的 fallback 题目模板"""
        return f"""---
category: {category}
tags: [{category}, 面试题]
difficulty: {difficulty}
---

## {category} 面试题

请补充具体的题目内容。

### 参考答案

请补充参考答案。

### 考查要点

- 要点1
- 要点2
"""

    def _group_by_category(
        self, items: List[KnowledgeItem]
    ) -> Dict[str, List[KnowledgeItem]]:
        """按分类分组"""
        groups: Dict[str, List[KnowledgeItem]] = {}
        for item in items:
            cat = item.category or "未分类"
            if cat not in groups:
                groups[cat] = []
            groups[cat].append(item)
        return groups

    def _format_knowledge(self, items: List[KnowledgeItem]) -> str:
        """格式化知识条目为文本"""
        if not items:
            return ""
        parts = []
        for item in items[:10]:  # 最多取前10条
            parts.append(f"## {item.title}")
            parts.append(item.content[:500])
            parts.append("")
        return "\n".join(parts)
