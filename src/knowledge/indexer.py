"""自动索引更新模块

监听知识库目录和题库目录的文件变化，自动更新索引。
"""

import os
import time
from typing import Callable, Optional


class Indexer:
    """文件系统监听器，检测目录变化并触发索引重建"""

    def __init__(self) -> None:
        self._watch_paths: list[str] = []
        self._file_states: dict[str, float] = {}  # {file_path: mtime}
        self._on_change: Optional[Callable] = None
        self._running = False

    def watch(self, path: str) -> None:
        """添加监听路径

        Args:
            path: 要监听的目录或文件路径
        """
        if os.path.exists(path):
            self._watch_paths.append(path)
            self._scan_path(path)

    def _scan_path(self, path: str) -> None:
        """扫描路径下所有文件，记录时间戳"""
        if os.path.isfile(path):
            self._file_states[path] = os.path.getmtime(path)
        elif os.path.isdir(path):
            for root, _, files in os.walk(path):
                for f in files:
                    fp = os.path.join(root, f)
                    self._file_states[fp] = os.path.getmtime(fp)

    def set_callback(self, callback: Callable) -> None:
        """设置文件变化回调

        Args:
            callback: 索引重建回调函数
        """
        self._on_change = callback

    def check_and_rebuild(self) -> bool:
        """检查文件变化，如有变化则触发重建

        Returns:
            是否有变化需要重建
        """
        changed = False
        for path in self._watch_paths:
            if self._check_path_changed(path):
                changed = True

        if changed and self._on_change:
            self._on_change()
            # 重新扫描记录最新状态
            for path in self._watch_paths:
                self._scan_path(path)

        return changed

    def _check_path_changed(self, path: str) -> bool:
        """检查路径是否有文件变化"""
        if not os.path.exists(path):
            return False

        if os.path.isfile(path):
            current_mtime = os.path.getmtime(path)
            if path not in self._file_states:
                return True
            return current_mtime != self._file_states[path]

        current_files = set()
        for root, _, files in os.walk(path):
            for f in files:
                current_files.add(os.path.join(root, f))

        # 检查新增/修改
        for fp in current_files:
            current_mtime = os.path.getmtime(fp)
            if fp not in self._file_states:
                return True
            if current_mtime != self._file_states[fp]:
                return True

        # 检查删除
        for fp in self._file_states:
            if fp not in current_files and os.path.dirname(fp).startswith(path):
                return True

        return False
