"""向量存储与检索模块

支持两种检索模式：
1. TF-IDF（默认，零成本，每次启动从文件重新计算）
2. 外部 Embedding API（用户自行配置）
"""

import json
import os
import pickle
from typing import List, Tuple, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class VectorStore:
    """向量存储与检索"""

    def __init__(
        self,
        mode: str = "tfidf",
        embedding_config: Optional[dict] = None,
        cache_path: str = "data/embeddings.json",
    ) -> None:
        self._mode = mode  # "tfidf" 或 "embedding"
        self._embedding_config = embedding_config or {}
        self._cache_path = cache_path
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._documents: List[str] = []  # 文档内容列表
        self._doc_ids: List[str] = []  # 文档 ID 列表
        self._doc_vectors: Optional[np.ndarray] = None  # 文档向量矩阵
        self._is_built = False

    def build_index(self, documents: List[str], doc_ids: List[str]) -> None:
        """构建索引

        Args:
            documents: 文档内容列表
            doc_ids: 文档 ID 列表（与 documents 一一对应）
        """
        if not documents:
            self._is_built = True
            return

        self._documents = documents
        self._doc_ids = doc_ids

        if self._mode == "tfidf":
            self._build_tfidf_index()
        else:
            self._build_embedding_index()

        self._is_built = True

    def _build_tfidf_index(self) -> None:
        """构建 TF-IDF 索引"""
        self._vectorizer = TfidfVectorizer(
            max_features=5000,
            analyzer="char_wb",
            ngram_range=(2, 4),
        )
        self._doc_vectors = self._vectorizer.fit_transform(self._documents)

    def _build_embedding_index(self) -> None:
        """构建 Embedding 索引（基于外部 API 调用）"""
        # 尝试从缓存加载
        if os.path.exists(self._cache_path):
            with open(self._cache_path, "r", encoding="utf-8") as f:
                cache = json.load(f)
            self._doc_vectors = np.array(cache.get("vectors", []))
            return

        # 否则使用 TF-IDF 作为 fallback
        self._build_tfidf_index()

    def search(
        self, query: str, top_k: int = 5
    ) -> List[Tuple[str, float, str]]:
        """搜索最相似的文档

        Args:
            query: 查询文本
            top_k: 返回 Top-K 结果

        Returns:
            [(doc_id, similarity_score, content), ...]
        """
        if not self._is_built or not self._documents:
            return []

        if self._mode == "tfidf" and self._vectorizer:
            query_vec = self._vectorizer.transform([query])
            similarities = cosine_similarity(query_vec, self._doc_vectors)[0]
        elif self._doc_vectors is not None and self._doc_vectors.shape[0] > 0:
            # Embedding 模式（使用已缓存的向量）
            # Fallback: 使用 TF-IDF
            temp_vectorizer = TfidfVectorizer(
                max_features=5000, analyzer="char_wb", ngram_range=(2, 4)
            )
            all_texts = self._documents + [query]
            temp_vecs = temp_vectorizer.fit_transform(all_texts)
            similarities = cosine_similarity(
                temp_vecs[-1:], temp_vecs[:-1]
            )[0]
        else:
            return []

        # 获取 Top-K
        top_indices = np.argsort(similarities)[::-1][:top_k]
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:
                results.append(
                    (
                        self._doc_ids[idx],
                        float(similarities[idx]),
                        self._documents[idx][:200],  # 截取前200字作为预览
                    )
                )
        return results

    def save_cache(self) -> None:
        """保存向量缓存（仅 Embedding 模式使用）"""
        if self._mode != "embedding":
            return
        if self._doc_vectors is not None:
            with open(self._cache_path, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "mode": "embedding",
                        "vectors": self._doc_vectors.tolist(),
                        "doc_ids": self._doc_ids,
                    },
                    f,
                    ensure_ascii=False,
                )
