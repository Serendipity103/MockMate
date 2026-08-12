"""RAG 管线单元测试

测试双源检索流程：向量化 → 相似度 → Top-K → 合并
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from core.vector_store import VectorStore
from core.rag import RAGPipeline
from core.cost_tracker import CostTracker


class TestVectorStore:
    """VectorStore 单元测试"""

    def test_build_index_with_empty_docs(self):
        store = VectorStore(mode="tfidf")
        store.build_index([], [])
        results = store.search("test query")
        assert results == []

    def test_build_index_and_search(self):
        store = VectorStore(mode="tfidf")
        docs = [
            "Python中的装饰器是一种高阶函数，用于在不修改原函数的情况下添加功能。",
            "RAG（检索增强生成）是一种结合检索和生成的技术架构。",
            "TCP三次握手是建立可靠连接的过程，包含SYN、SYN-ACK和ACK。",
            "快速排序是一种分治算法，平均时间复杂度为O(nlogn)。",
            "Redis是一个内存数据库，支持多种数据结构如string、hash、list等。",
        ]
        ids = ["doc1", "doc2", "doc3", "doc4", "doc5"]
        store.build_index(docs, ids)

        # 搜索 Python 相关内容
        results = store.search("Python装饰器", top_k=3)
        assert len(results) > 0
        # 最匹配的应该是 doc1
        assert results[0][0] == "doc1"
        assert results[0][1] > 0  # 相似度 > 0

    def test_search_with_no_results(self):
        store = VectorStore(mode="tfidf")
        docs = ["单一文档"]
        ids = ["doc1"]
        store.build_index(docs, ids)
        results = store.search("完全不相关查询XYZABC")
        assert len(results) >= 0  # 应该不会报错

    def test_top_k_limit(self):
        store = VectorStore(mode="tfidf")
        docs = [f"文档 {i} 的内容测试" for i in range(10)]
        ids = [f"doc{i}" for i in range(10)]
        store.build_index(docs, ids)
        results = store.search("测试", top_k=5)
        assert len(results) <= 5


class TestRAGPipeline:
    """RAGPipeline 单元测试"""

    def test_search_without_llm(self):
        store = VectorStore(mode="tfidf")
        cost_tracker = CostTracker(data_dir="data")
        pipeline = RAGPipeline(store, cost_tracker, llm_call=None)

        docs = ["RAG技术文档", "Python编程", "网络协议"]
        ids = ["rag.md", "python.md", "network.md"]
        store.build_index(docs, ids)

        # 无 LLM 时的查询
        result = pipeline.query("RAG相关", top_k=2)
        assert "answer" in result
        assert "sources" in result
        assert "cost" in result
        assert "API Key" in result["answer"] or len(result["sources"]) > 0

    def test_relevant_questions(self):
        store = VectorStore(mode="tfidf")
        cost_tracker = CostTracker(data_dir="data")
        pipeline = RAGPipeline(store, cost_tracker)

        docs = [
            "Python面向对象编程",
            "Java Spring框架",
            "Python异步编程asyncio",
        ]
        ids = ["python_oop", "java_spring", "python_async"]
        store.build_index(docs, ids)

        results = pipeline.get_relevant_questions("Python", top_k=3)
        assert len(results) > 0
        # 检查和 Python 相关的结果
        python_results = [r for r in results if "python" in r["doc_id"]]
        assert len(python_results) > 0

    def test_search_empty_index(self):
        store = VectorStore(mode="tfidf")
        cost_tracker = CostTracker(data_dir="data")
        pipeline = RAGPipeline(store, cost_tracker)

        assert pipeline.search("query") == []
        assert len(pipeline.get_relevant_questions("query")) == 0
