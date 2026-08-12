"""AI 面试助手配置管理模块"""

import json
import os
from typing import Any, Dict, List, Optional


class Config:
    """配置管理器，读写 config.json"""

    DEFAULT_CONFIG: Dict[str, Any] = {
        "knowledge_base_path": "",
        "interviews_path": "",
        "providers": [
            {
                "id": "default",
                "name": "DeepSeek",
                "api_key": "",
                "base_url": "https://api.deepseek.com",
                "model": "deepseek-chat",
                "enabled": True,
            }
        ],
        "active_provider_id": "default",
        "rag_mode": "tfidf",  # "tfidf" 或 "embedding"
        "embedding_api": {
            "url": "",
            "api_key": "",
            "model": "",
        },
        "max_follow_ups": 2,
        "context_window": 3,
        "top_k": 5,
        "theme": "light",  # "light" / "dark" / "system"
        "all_interviews_paths": [],  # 所有使用过的面试记录文件夹（历史记录汇总用）
    }

    def __init__(self, config_path: str) -> None:
        self._config_path = config_path
        self._data: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """从文件加载配置，不存在则使用默认值"""
        if os.path.exists(self._config_path):
            with open(self._config_path, "r", encoding="utf-8") as f:
                self._data = json.load(f)
        else:
            self._data = dict(self.DEFAULT_CONFIG)

    def save(self) -> None:
        """保存配置到文件"""
        os.makedirs(os.path.dirname(self._config_path), exist_ok=True)
        with open(self._config_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self._data.get(key, self.DEFAULT_CONFIG.get(key, default))

    def set(self, key: str, value: Any) -> None:
        """设置配置项并保存"""
        self._data[key] = value
        self.save()

    def update(self, updates: Dict[str, Any]) -> None:
        """批量更新配置项并保存"""
        self._data.update(updates)
        self.save()

    @property
    def knowledge_base_path(self) -> str:
        return self.get("knowledge_base_path", "")

    @property
    def interviews_path(self) -> str:
        return self.get("interviews_path", "")

    @property
    def active_provider(self) -> Optional[Dict[str, Any]]:
        """获取当前激活的 LLM 供应商配置"""
        active_id = self.get("active_provider_id", "default")
        for provider in self.get("providers", []):
            if provider.get("id") == active_id and provider.get("enabled", False):
                return provider
        return None

    @property
    def rag_mode(self) -> str:
        return self.get("rag_mode", "tfidf")

    @property
    def embedding_config(self) -> Dict[str, str]:
        return self.get("embedding_api", {})

    @property
    def max_follow_ups(self) -> int:
        return self.get("max_follow_ups", 2)

    @property
    def context_window(self) -> int:
        return self.get("context_window", 3)

    @property
    def all_interviews_paths(self) -> List[str]:
        return self.get("all_interviews_paths", [])

    def add_interviews_path(self, path: str) -> None:
        """记录面试存档路径（用于历史记录汇总），去重后保存"""
        paths = list(self.all_interviews_paths)
        if path and os.path.isabs(path) and path not in paths:
            paths.append(path)
            self.set("all_interviews_paths", paths)

    @property
    def top_k(self) -> int:
        return self.get("top_k", 5)
