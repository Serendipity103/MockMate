"""RAG 管线模块

双源检索：同时从题库和知识库检索，合并去重后调用 LLM 生成增强回答。
"""

from typing import List, Tuple, Optional

from .vector_store import VectorStore
from .prompts import RAG_QUERY_PROMPT
from .cost_tracker import CostTracker


class RAGPipeline:
    """RAG 检索增强生成管线"""

    def __init__(
        self,
        vector_store: VectorStore,
        cost_tracker: CostTracker,
        llm_call: Optional[callable] = None,
    ) -> None:
        """
        Args:
            vector_store: 向量存储和检索引擎
            cost_tracker: 成本追踪器
            llm_call: LLM 调用函数，签名为 (messages: list) -> (response_text, usage_dict)
        """
        self._vector_store = vector_store
        self._cost_tracker = cost_tracker
        self._llm_call = llm_call

    def search(self, query: str, top_k: int = 5) -> list:
        """检索相关知识

        Args:
            query: 查询文本
            top_k: 返回结果数

        Returns:
            [(doc_id, score, content_preview, source), ...]
        """
        return self._vector_store.search(query, top_k)

    def query(self, query: str, top_k: int = 5) -> dict:
        """执行 RAG 问答

        Args:
            query: 用户问题
            top_k: 检索结果数

        Returns:
            {
                "answer": str,
                "sources": [(doc_id, score, source), ...],
                "cost": {"tokens": int, "yuan": float}
            }
        """
        # 1. 检索
        results = self._vector_store.search(query, top_k)

        # 2. 构建上下文
        context_parts = []
        sources = []
        for doc_id, score, preview in results:
            context_parts.append(f"[来源: {doc_id}] (相似度: {score:.2f})\n{preview}")
            sources.append(
                {
                    "doc_id": doc_id,
                    "score": round(score, 3),
                    "preview": preview,
                }
            )

        context = "\n\n---\n\n".join(context_parts) if context_parts else "暂无相关知识。"

        # 3. 组装 Prompt
        prompt = RAG_QUERY_PROMPT.format(context=context, query=query)
        messages = [{"role": "user", "content": prompt}]

        # 4. 调用 LLM
        if self._llm_call:
            response, usage = self._llm_call(messages)
            answer = response
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)
        else:
            # 无 LLM 时返回检索结果作为"答案"
            answer = f"找到 {len(results)} 条相关知识，请配置 LLM API Key 以获取智能回答。\n\n" + context
            prompt_tokens = 0
            completion_tokens = 0

        # 5. 记录成本
        cost_record = None
        if prompt_tokens > 0 or completion_tokens > 0:
            cost_record = self._cost_tracker.record(
                "rag_query", prompt_tokens, completion_tokens
            )

        return {
            "answer": answer,
            "sources": sources,
            "cost": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "yuan": (
                    cost_record["cost_yuan"] if cost_record else 0
                ),
            },
        }

    def get_relevant_questions(
        self, query: str, top_k: int = 5
    ) -> list:
        """获取相关面试题（仅检索，不生成回答）"""
        results = self._vector_store.search(query, top_k)
        return [
            {
                "doc_id": doc_id,
                "score": round(score, 3),
                "preview": preview,
            }
            for doc_id, score, preview in results
        ]
