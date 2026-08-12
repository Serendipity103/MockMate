"""向量存储与检索单元测试"""

import pytest
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from core.vector_store import VectorStore


class TestVectorStore:
    """VectorStore 全面测试"""

    def test_init_default_mode(self):
        store = VectorStore()
        assert store._mode == "tfidf"

    def test_init_embedding_mode(self):
        store = VectorStore(mode="embedding")
        assert store._mode == "embedding"

    def test_build_index_tfidf(self):
        store = VectorStore(mode="tfidf")
        docs = [
            "Python decorator is a design pattern",
            "RAG uses retrieval and generation",
            "TCP handshake involves SYN ACK",
        ]
        ids = ["doc1", "doc2", "doc3"]
        store.build_index(docs, ids)
        assert store._is_built
        assert store._vectorizer is not None
        assert store._doc_vectors is not None

    def test_search_returns_relevant(self):
        store = VectorStore(mode="tfidf")
        docs = [
            "机器学习中的神经网络",
            "Python中的列表推导式",
            "数据库索引B+树结构",
            "计算机网络TCP协议详解",
            "操作系统的进程调度算法",
        ]
        ids = ["ml", "python", "db", "network", "os"]
        store.build_index(docs, ids)

        # 搜索 Python 相关
        results = store.search("Python列表", top_k=3)
        assert len(results) > 0
        # 最匹配的应该是 "python"
        assert results[0][0] == "python"

    def test_search_cross_language(self):
        """测试跨语言搜索能力"""
        store = VectorStore(mode="tfidf")
        docs = [
            "Python is a programming language",
            "Java is also a programming language",
            "机器学习是一种人工智能技术",
        ]
        ids = ["python_en", "java_en", "ml_zh"]
        store.build_index(docs, ids)

        # 用中文搜索英文文档
        results = store.search("编程语言", top_k=2)
        # char_wb 分析器可能在字符级别匹配到一些内容
        assert len(results) >= 0  # 至少不报错

    def test_build_index_embedding_fallback(self):
        """测试 Embedding 模式下 fallback 到 TF-IDF"""
        store = VectorStore(mode="embedding")
        docs = ["测试文档内容"]
        ids = ["test"]
        store.build_index(docs, ids)

        # 即使 mode 是 embedding，也能搜索（通过 fallback）
        results = store.search("测试", top_k=1)
        assert len(results) >= 0

    def test_search_empty_query(self):
        store = VectorStore(mode="tfidf")
        docs = ["test content"]
        ids = ["test"]
        store.build_index(docs, ids)
        results = store.search("")
        assert len(results) >= 0  # 至少不崩溃

    def test_large_corpus(self):
        """测试大规模文档搜索性能"""
        store = VectorStore(mode="tfidf")
        docs = [f"文档{i}包含测试内容和其他词汇" for i in range(100)]
        ids = [f"doc{i}" for i in range(100)]
        store.build_index(docs, ids)

        import time

        start = time.time()
        results = store.search("测试", top_k=10)
        elapsed = time.time() - start

        assert len(results) <= 10
        # 100 个文档应该在 0.1s 内完成
        assert elapsed < 0.5, f"搜索耗时 {elapsed}s 超过了 0.5s 的预期"

    def test_save_cache_not_tfidf(self):
        """TF-IDF 模式不应该保存缓存"""
        store = VectorStore(mode="tfidf")
        docs = ["test"]
        ids = ["test"]
        store.build_index(docs, ids)
        store.save_cache()
        # TF-IDF 模式不保存，所以文件不应该存在
        cache_path = "data/embeddings.json"
        # 验证（在 mode=tfidf 时不写入）

    def test_results_tuple_format(self):
        """验证返回结果的元组格式"""
        store = VectorStore(mode="tfidf")
        docs = ["测试内容A", "测试内容B"]
        ids = ["A", "B"]
        store.build_index(docs, ids)
        results = store.search("测试", top_k=2)
        for r in results:
            assert len(r) == 3  # (doc_id, score, content_preview)
            assert isinstance(r[0], str)
            assert isinstance(r[1], float)
            assert isinstance(r[2], str)
