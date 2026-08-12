"""知识库加载器

从 Knowledge Base 目录和 data/questions/ 目录加载知识条目。
"""

import os
import re
import yaml
from typing import List, Optional

from .models import KnowledgeItem


def _parse_frontmatter(text: str) -> tuple:
    """解析 Markdown 的 YAML frontmatter

    Returns:
        (frontmatter_dict, content_without_frontmatter)
    """
    fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not fm_match:
        return {}, text

    try:
        fm = yaml.safe_load(fm_match.group(1)) or {}
    except yaml.YAMLError:
        fm = {}

    content = text[fm_match.end():]
    return fm, content


def _extract_title(content: str) -> str:
    """从 content 中提取标题（第一个 ## 标题）"""
    match = re.search(r"^##\s+(.+)", content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    # 取第一行非空文字作为标题
    for line in content.strip().split("\n"):
        line = line.strip()
        if line and not line.startswith("#"):
            return line[:50]
    return "无标题"


def load_knowledge_base(
    knowledge_base_path: str,
) -> List[KnowledgeItem]:
    """加载知识库目录中的所有 .md 文件（含子目录）

    Args:
        knowledge_base_path: 知识库根路径

    Returns:
        知识条目列表
    """
    if not knowledge_base_path or not os.path.exists(knowledge_base_path):
        return []

    items = []
    for root, dirs, files in os.walk(knowledge_base_path):
        for filename in files:
            if not filename.endswith(".md"):
                continue
            file_path = os.path.join(root, filename)
            try:
                item = _parse_markdown_file(file_path, knowledge_base_path)
                if item:
                    items.append(item)
            except Exception:
                continue

    return items


def load_question_bank(questions_dir: str) -> List[KnowledgeItem]:
    """加载题库目录中的预制面试题

    Args:
        questions_dir: 题库目录路径

    Returns:
        知识条目列表
    """
    if not questions_dir or not os.path.exists(questions_dir):
        return []

    items = []
    for filename in sorted(os.listdir(questions_dir)):
        if not filename.endswith(".md"):
            continue
        file_path = os.path.join(questions_dir, filename)
        try:
            item = _parse_markdown_file(file_path, questions_dir)
            if item:
                item.source = "题库"
                items.append(item)
        except Exception:
            continue

    return items


def _parse_markdown_file(
    file_path: str, base_path: str
) -> Optional[KnowledgeItem]:
    """解析单个 Markdown 文件为知识条目"""
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    fm, content = _parse_frontmatter(text)
    title = _extract_title(content)

    # 确定来源
    rel_path = os.path.relpath(file_path, base_path)
    source = "知识库"
    if "quill" in rel_path.lower():
        source = "Quill KB"

    item = KnowledgeItem(
        id=rel_path.replace("\\", "/"),
        title=title,
        content=content.strip(),
        category=fm.get("category", ""),
        tags=fm.get("tags", []),
        difficulty=fm.get("difficulty", "中"),
        source=source,
        file_path=file_path,
        created_at=_get_file_time(file_path, "created"),
        updated_at=_get_file_time(file_path, "modified"),
    )
    return item


def _get_file_time(file_path: str, mode: str = "modified") -> str:
    """获取文件时间"""
    try:
        import time

        if mode == "created":
            timestamp = os.path.getctime(file_path)
        else:
            timestamp = os.path.getmtime(file_path)
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(timestamp))
    except Exception:
        return ""


def load_all_knowledge(
    knowledge_base_path: str, questions_dir: str
) -> List[KnowledgeItem]:
    """加载所有知识源（知识库 + 题库）

    Args:
        knowledge_base_path: 知识库根路径
        questions_dir: 题库目录路径

    Returns:
        合并去重后的知识条目列表
    """
    kb_items = load_knowledge_base(knowledge_base_path)
    qb_items = load_question_bank(questions_dir)

    # 以字面去重为主，保留同知识点去重（保留相似度更高的条目）
    all_items = []
    seen_titles = set()
    for item in kb_items + qb_items:
        if item.title not in seen_titles:
            seen_titles.add(item.title)
            all_items.append(item)
        # 如果标题重复，保留已有内容更长的
        else:
            for existing in all_items:
                if existing.title == item.title:
                    if len(item.content) > len(existing.content):
                        all_items.remove(existing)
                        all_items.append(item)
                    break

    return all_items
