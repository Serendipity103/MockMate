"""QWebChannel 桥接层

将 Python 后端功能暴露给 Vue 前端，支持：
- 短操作：同步 @pyqtSlot 直接返回
- 长操作：QThread + pyqtSignal 异步推送进度
"""

import json
import logging
import os
import sys
import subprocess
import traceback
from typing import Any, Dict, List, Optional

from PyQt6.QtCore import QObject, QThread, pyqtSignal, pyqtSlot
from PyQt6.QtWidgets import QApplication

log = logging.getLogger(__name__)


# ── frozen 路径工具 ───────────────────────────────────────────
def _is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def _get_project_dir() -> str:
    """返回项目根目录（writable）：开发模式=src/..，打包模式=exe 所在目录"""
    if _is_frozen():
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class LLMWorker(QThread):
    """LLM 调用工作线程"""

    finished = pyqtSignal(str)  # 结果 JSON
    error = pyqtSignal(str)  # 错误信息

    def __init__(
        self,
        messages: list,
        api_key: str,
        base_url: str,
        model: str,
    ) -> None:
        super().__init__()
        self._messages = messages
        self._api_key = api_key
        self._base_url = base_url
        self._model = model

    def run(self) -> None:
        try:
            import requests

            headers = {
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": self._model,
                "messages": self._messages,
                "temperature": 0.7,
                "max_tokens": 2000,
            }

            resp = requests.post(
                f"{self._base_url}/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60,
            )
            resp.raise_for_status()
            data = resp.json()

            response_text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})

            self.finished.emit(
                json.dumps(
                    {
                        "response": response_text,
                        "usage": {
                            "prompt_tokens": usage.get("prompt_tokens", 0),
                            "completion_tokens": usage.get(
                                "completion_tokens", 0
                            ),
                            "total_tokens": usage.get("total_tokens", 0),
                        },
                    },
                    ensure_ascii=False,
                )
            )
        except Exception as e:
            self.error.emit(str(e))


class InterviewWorker(QThread):
    """面试 Agent 工作线程

    所有 Agent 操作都在此线程中执行，LLM 调用通过 BridgeBackend 的
    _call_llm 方法进行（HTTP 请求是线程安全的）。
    """

    progress = pyqtSignal(str, str)  # (状态类型, 数据JSON)
    error = pyqtSignal(str)

    def __init__(
        self,
        action: str,  # "start" / "answer" / "save_midway"
        config: dict,
        user_answer: str = "",
        llm_call: Optional[callable] = None,
        cost_tracker: Any = None,
        agent_ref: Any = None,
    ) -> None:
        super().__init__()
        self._action = action
        self._config = config
        self._user_answer = user_answer
        self._llm_call = llm_call
        self._cost_tracker = cost_tracker
        self._agent_ref = agent_ref  # 从 BridgeBackend._agent 传入的引用

    def run(self) -> None:
        try:
            from core.agent import InterviewAgent, InterviewConfig, AgentState

            if self._action == "start":
                agent_config = InterviewConfig(
                    direction=self._config.get("direction", "综合"),
                    difficulty=self._config.get("difficulty", "中"),
                    total_questions=self._config.get("total_questions", 10),
                    max_follow_ups=self._config.get("max_follow_ups", 2),
                    context_window=self._config.get("context_window", 3),
                    skip_intro=self._config.get("skip_intro", False),
                )
                self._agent_ref = InterviewAgent(
                    config=agent_config,
                    llm_call=self._llm_call,
                    cost_tracker=self._cost_tracker,
                )
                response = self._agent_ref.start()

                self.progress.emit(
                    "agent_state",
                    json.dumps(
                        {
                            "state": self._agent_ref.state.name,
                            "current_index": self._agent_ref.current_index,
                            "response": response,
                        },
                        ensure_ascii=False,
                    ),
                )

            elif self._action == "answer" and self._agent_ref:
                response = self._agent_ref.answer(self._user_answer)
                state_data = {
                    "state": self._agent_ref.state.name,
                    "current_index": self._agent_ref.current_index,
                    "response": response,
                }

                if self._agent_ref.state == AgentState.FINISHED:
                    state_data["score"] = self._agent_ref.score
                    state_data["completion_rate"] = self._agent_ref.completion_rate

                self.progress.emit(
                    "agent_state",
                    json.dumps(state_data, ensure_ascii=False),
                )

                # 面试正常结束 → 自动归档
                if self._agent_ref.state == AgentState.FINISHED:
                    archive_data = self._agent_ref.get_archive_data()
                    self.progress.emit(
                        "archive_data",
                        json.dumps(archive_data, ensure_ascii=False, default=str),
                    )

            elif self._action == "save_midway" and self._agent_ref:
                result = self._agent_ref.save_midway()
                # 中途退出 → 自动归档
                partial_score = result.get("partial_score", 0)
                archive_data = self._agent_ref.get_archive_data(
                    saved_midway=True, partial_score=partial_score
                )
                self._agent_ref = None  # 清空 agent
                self.progress.emit(
                    "midway_saved",
                    json.dumps(result, ensure_ascii=False),
                )
                self.progress.emit(
                    "archive_data",
                    json.dumps(archive_data, ensure_ascii=False, default=str),
                )

            elif self._action == "discard" and self._agent_ref:
                # 不保存直接退出：仅清空 agent 引用，不产生任何归档
                self._agent_ref = None
                self.progress.emit(
                    "midway_saved",
                    json.dumps({"discarded": True}, ensure_ascii=False),
                )

        except Exception as e:
            traceback.print_exc()
            self.error.emit(str(e))


class BridgeBackend(QObject):
    """暴露给前端的 QWebChannel 桥接对象"""

    # ========================
    # 信号（Python → JS）
    # ========================

    # RAG 查询结果
    rag_result = pyqtSignal(str)  # JSON
    rag_error = pyqtSignal(str)

    # 面试进度
    interview_progress = pyqtSignal(str, str)  # (状态类型, 数据JSON)
    interview_error = pyqtSignal(str)

    # 知识库索引进度
    index_progress = pyqtSignal(str, int)  # (状态, 进度%)

    # LLM 调用结果（通用）
    llm_result = pyqtSignal(str)
    llm_error = pyqtSignal(str)

    # 检查更新结果
    update_check_result = pyqtSignal(str)  # JSON

    def __init__(self, config_path: str = "config.json", parent_window=None) -> None:
        super().__init__()

        self._config_path = config_path
        self._project_dir = _get_project_dir()
        self._parent_window = parent_window  # MainWindow 引用，用于窗口控制

        # 初始化各模块（延迟加载）
        from config import Config

        self._config = Config(config_path)
        self._knowledge_items: List[Any] = []
        self._vector_store: Any = None
        self._rag_pipeline: Any = None
        self._cost_tracker: Any = None
        self._update_worker = None
        self._indexer: Any = None
        self._agent: Any = None  # 当前面试 Agent 实例

        # 初始化
        self._init_modules()

    def _init_modules(self) -> None:
        """初始化核心模块"""
        try:
            from core.vector_store import VectorStore
            from core.cost_tracker import CostTracker
            from core.rag import RAGPipeline
            from knowledge.loader import load_all_knowledge
            from knowledge.indexer import Indexer

            # 成本追踪
            data_dir = os.path.join(self._project_dir, "data")
            os.makedirs(data_dir, exist_ok=True)
            self._cost_tracker = CostTracker(data_dir)

            # 向量存储
            rag_mode = self._config.rag_mode
            embedding_config = self._config.embedding_config
            cache_path = os.path.join(data_dir, "embeddings.json")
            self._vector_store = VectorStore(
                mode=rag_mode,
                embedding_config=embedding_config,
                cache_path=cache_path,
            )

            # RAG 管线
            self._rag_pipeline = RAGPipeline(
                vector_store=self._vector_store,
                cost_tracker=self._cost_tracker,
                llm_call=self._call_llm,
            )

            # 加载知识库
            kb_path = self._config.knowledge_base_path
            questions_dir = os.path.join(self._project_dir, "data", "questions")
            self._knowledge_items = load_all_knowledge(kb_path, questions_dir)

            # 构建向量索引
            self._build_index()

            # 文件索引监听
            self._indexer = Indexer()
            if kb_path and os.path.exists(kb_path):
                self._indexer.watch(kb_path)
            if os.path.exists(questions_dir):
                self._indexer.watch(questions_dir)
            self._indexer.set_callback(self._rebuild_index)

        except Exception as e:
            traceback.print_exc()

    def _build_index(self) -> None:
        """构建向量索引"""
        if not self._vector_store:
            return
        documents = [item.content for item in self._knowledge_items]
        doc_ids = [item.id for item in self._knowledge_items]
        self._vector_store.build_index(documents, doc_ids)

    def _rebuild_index(self) -> None:
        """重建索引（文件变化时）"""
        from knowledge.loader import load_all_knowledge

        kb_path = self._config.knowledge_base_path
        questions_dir = os.path.join(self._project_dir, "data", "questions")
        self._knowledge_items = load_all_knowledge(kb_path, questions_dir)
        self._build_index()

    def _call_llm(self, messages: list) -> tuple:
        """LLM 调用的内部实现（同步，由 Worker 在线程中调用）

        Returns:
            (response_text, usage_dict)
        """
        provider = self._config.active_provider
        if not provider or not provider.get("api_key"):
            return "请先在设置中配置 DeepSeek API Key。", {}

        import requests

        headers = {
            "Authorization": f"Bearer {provider['api_key']}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": provider.get("model", "deepseek-chat"),
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000,
        }

        resp = requests.post(
            f"{provider['base_url']}/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        return (
            data["choices"][0]["message"]["content"],
            data.get("usage", {}),
        )

    # ========================
    # 同步槽方法（短操作）
    # ========================

    @pyqtSlot(result=str)
    def get_config(self) -> str:
        """获取完整配置"""
        from config import Config

        cfg = Config(self._config_path)
        return json.dumps(cfg._data, ensure_ascii=False)

    @pyqtSlot(result=str)
    def get_version(self) -> str:
        """获取版本号"""
        from version import __version__

        return __version__

    @pyqtSlot(result=str)
    def get_knowledge_stats(self) -> str:
        """获取知识库统计信息"""
        items = self._knowledge_items
        categories = {}
        for item in items:
            cat = item.category or "未分类"
            categories[cat] = categories.get(cat, 0) + 1

        return json.dumps(
            {
                "total": len(items),
                "categories": categories,
                "last_updated": (
                    max(item.updated_at for item in items)
                    if items
                    else ""
                ),
            },
            ensure_ascii=False,
        )

    @pyqtSlot(str, result=str)
    def search_knowledge(self, query: str) -> str:
        """搜索知识条目"""
        if not self._rag_pipeline:
            return json.dumps([])

        results = self._rag_pipeline.get_relevant_questions(query)
        return json.dumps(results, ensure_ascii=False)

    @pyqtSlot(result=str)
    def get_knowledge_list(self) -> str:
        """获取所有知识条目列表"""
        items = [
            {
                "id": item.id,
                "title": item.title,
                "category": item.category,
                "tags": item.tags,
                "difficulty": item.difficulty,
                "source": item.source,
            }
            for item in self._knowledge_items
        ]
        return json.dumps(items, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def get_knowledge_detail(self, item_id: str) -> str:
        """获取知识条目详情"""
        for item in self._knowledge_items:
            if item.id == item_id:
                return json.dumps(item.to_dict(), ensure_ascii=False)
        return json.dumps({"error": "未找到该条目"})

    @pyqtSlot(result=str)
    def get_cost_stats(self) -> str:
        """获取成本统计"""
        if not self._cost_tracker:
            return json.dumps({})

        return json.dumps(
            {
                "today": self._cost_tracker.get_today_stats(),
                "week": self._cost_tracker.get_week_stats(),
                "all": self._cost_tracker.get_all_stats(),
                "daily": self._cost_tracker.get_daily_breakdown(30),
            },
            ensure_ascii=False,
        )

    @pyqtSlot(result=str)
    def get_interview_history(self) -> str:
        """获取面试历史记录列表（汇总所有使用过的路径）"""
        from obsidian.archive import InterviewArchiver

        # 确保默认路径存在
        default_path = os.path.join(self._project_dir, "data", "interviews")
        os.makedirs(default_path, exist_ok=True)

        # 汇总所有路径的记录
        all_paths = self._get_all_interviews_paths()
        records = InterviewArchiver.scan_multiple_paths(all_paths)
        return json.dumps(records, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def get_interview_detail(self, filename: str) -> str:
        """读取单条面试记录的完整内容（markdown），在所有路径中查找"""
        try:
            # 先找到文件所在的路径
            file_dir = self._find_file_in_paths(filename)
            if not file_dir:
                return json.dumps({"ok": False, "error": "记录不存在或文件非法"}, ensure_ascii=False)

            from obsidian.archive import InterviewArchiver
            archiver = InterviewArchiver(file_dir)
            content = archiver.read_content(filename)
            if content is None:
                return json.dumps({"ok": False, "error": "记录不存在或文件非法"}, ensure_ascii=False)
            return json.dumps({"ok": True, "content": content, "filename": filename}, ensure_ascii=False)
        except Exception as e:
            log.exception("读取面试详情失败")
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def delete_interview(self, filename: str) -> str:
        """删除一条面试记录（含同名导出文件），在所有路径中查找"""
        try:
            # 先找到文件所在的路径
            file_dir = self._find_file_in_paths(filename)
            if not file_dir:
                return json.dumps({"ok": False, "error": "记录不存在"}, ensure_ascii=False)

            from obsidian.archive import InterviewArchiver
            archiver = InterviewArchiver(file_dir)
            deleted = []
            # 删除 md 源文件
            if archiver.delete_interview(filename):
                deleted.append(filename)
            # 同时清理同名导出的 html/pdf/docx
            stem = os.path.splitext(filename)[0]
            for ext in (".html", ".pdf", ".docx"):
                artifact = stem + ext
                if os.path.exists(os.path.join(file_dir, artifact)):
                    try:
                        os.remove(os.path.join(file_dir, artifact))
                        deleted.append(artifact)
                    except OSError:
                        pass
            return json.dumps({"ok": True, "deleted": deleted}, ensure_ascii=False)
        except Exception as e:
            log.exception("删除面试记录失败")
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @pyqtSlot(str, str, result=str)
    def export_interview(self, filename: str, fmt: str) -> str:
        """将面试记录导出为指定格式（md/html/pdf/docx）

        Args:
            filename: 源 .md 文件名
            fmt: 目标格式（支持 md / html / pdf / docx）

        Returns:
            JSON：{"ok": bool, "path"?: str, "filename"?: str, "error"?: str}
        """
        try:
            archiver = self._get_archiver()

            # MD 直接复制
            if fmt == "md":
                src = archiver.read_content(filename)
                if src is None:
                    return json.dumps({"ok": False, "error": "源文件不存在"}, ensure_ascii=False)
                # md 用原文件
                return json.dumps({
                    "ok": True,
                    "path": os.path.join(archiver._interviews_path, filename),
                    "filename": filename,
                }, ensure_ascii=False)

            # HTML / PDF / DOCX 都调用专门方法
            method = {
                "html": archiver.export_as_html,
                "pdf": archiver.export_as_pdf,
                "docx": archiver.export_as_docx,
            }.get(fmt)
            if method is None:
                return json.dumps({"ok": False, "error": f"不支持的格式：{fmt}"}, ensure_ascii=False)

            out_path = method(filename)
            if not out_path or not os.path.exists(out_path):
                return json.dumps({"ok": False, "error": f"{fmt.upper()} 导出失败"}, ensure_ascii=False)
            return json.dumps({
                "ok": True,
                "path": out_path,
                "filename": os.path.basename(out_path),
            }, ensure_ascii=False)
        except Exception as e:
            log.exception("导出失败")
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @pyqtSlot(str, str, result=str)
    def save_file_dialog(self, source_path: str, suggested_name: str) -> str:
        """弹出系统文件另存为对话框，将临时导出文件复制到用户指定位置

        Args:
            source_path: 临时导出文件的完整路径
            suggested_name: 建议的文件名

        Returns:
            JSON：{"ok": true, "saved_path": str} 或 {"ok": false, "cancelled": true}
        """
        try:
            from PyQt6.QtWidgets import QFileDialog

            ext = os.path.splitext(suggested_name)[1].lower()
            filter_map = {
                ".md": "Markdown 文件 (*.md)",
                ".html": "HTML 文件 (*.html)",
                ".pdf": "PDF 文件 (*.pdf)",
                ".docx": "Word 文档 (*.docx)",
            }
            file_filter = filter_map.get(ext, "所有文件 (*.*)")

            parent = self._parent_window if self._parent_window else None
            saved_path, _ = QFileDialog.getSaveFileName(
                parent, "另存为", suggested_name, file_filter
            )

            if not saved_path:
                return json.dumps({"ok": False, "cancelled": True}, ensure_ascii=False)

            import shutil

            shutil.copy2(source_path, saved_path)

            return json.dumps({
                "ok": True,
                "saved_path": saved_path,
            }, ensure_ascii=False)
        except Exception as e:
            log.exception("另存为对话框失败")
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def select_directory(self, current_path: str) -> str:
        """弹出系统目录选择对话框，让用户选择/确认存档目录

        Args:
            current_path: 当前已配置的目录（用作对话框初始位置，可为空）

        Returns:
            JSON：{"ok": true, "path": str} 或 {"ok": false, "cancelled": true} 或 {"ok": false, "error": "..."}
        """
        try:
            from PyQt6.QtWidgets import QFileDialog

            initial = current_path or self._project_dir or os.path.expanduser("~")
            # 若当前路径不存在，则回退到 home
            if not initial or not os.path.isdir(initial):
                initial = os.path.expanduser("~")

            parent = self._parent_window if self._parent_window else None
            chosen = QFileDialog.getExistingDirectory(
                parent,
                "选择面试结果保存目录",
                initial,
            )

            if not chosen:
                return json.dumps({"ok": False, "cancelled": True}, ensure_ascii=False)

            return json.dumps({"ok": True, "path": os.path.abspath(chosen)}, ensure_ascii=False)
        except Exception as e:
            log.exception("目录选择对话框失败")
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def open_path(self, path: str) -> str:
        """用系统默认应用打开文件或文件夹（Windows: os.startfile / explorer /选中文件）

        Args:
            path: 文件路径或目录路径

        Returns:
            JSON：{"ok": bool, "error"?: str}
        """
        try:
            if not path:
                return json.dumps({"ok": False, "error": "路径为空"}, ensure_ascii=False)
            if not os.path.exists(path):
                return json.dumps({"ok": False, "error": "路径不存在"}, ensure_ascii=False)

            if sys.platform == "win32":
                # Windows: 用 /select 高亮显示文件 (相当于"在文件管理器中显示")
                if os.path.isfile(path):
                    subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
                else:
                    os.startfile(os.path.normpath(path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
            return json.dumps({"ok": True}, ensure_ascii=False)
        except Exception as e:
            log.exception("打开路径失败")
            return json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False)

    def _get_archiver(self):
        """获取当前生效的 InterviewArchiver 实例（含 fallback 路径）。"""
        from obsidian.archive import InterviewArchiver

        interviews_path = self._config.interviews_path or os.path.join(
            self._project_dir, "data", "interviews",
        )
        os.makedirs(interviews_path, exist_ok=True)
        return InterviewArchiver(interviews_path)

    # ----------------- 多路径支持 -----------------

    def _get_all_interviews_paths(self) -> List[str]:
        """获取所有需要汇总扫描的面试记录文件夹路径（去重且保持顺序）"""
        from obsidian.archive import InterviewArchiver

        default_path = os.path.join(self._project_dir, "data", "interviews")
        current_path = self._config.interviews_path or default_path
        historical = self._config.all_interviews_paths

        paths: List[str] = []
        # 当前路径优先
        if current_path and os.path.isabs(current_path):
            paths.append(current_path)
        # 历史路径
        for p in historical:
            if p and os.path.isabs(p) and p not in paths:
                paths.append(p)
        # 默认路径兜底
        if default_path not in paths:
            paths.append(default_path)
        return paths

    def _find_file_in_paths(self, filename: str) -> Optional[str]:
        """在所有记录中查找文件所在的目录路径"""
        for p in self._get_all_interviews_paths():
            full = os.path.join(p, filename)
            if os.path.exists(full):
                return p
        return None

    @pyqtSlot(result=str)
    def get_directions(self) -> str:
        """获取可用的面试方向"""
        directions = ["综合", "AI/LLM", "Python", "数据库", "算法", "计算机网络", "操作系统"]
        return json.dumps(directions, ensure_ascii=False)

    # ========================
    # 异步槽方法（长操作，通过信号返回结果）
    # ========================

    @pyqtSlot(str)
    def rag_query(self, query: str) -> None:
        """执行 RAG 查询（异步）"""
        if not self._rag_pipeline:
            self.rag_error.emit("知识库未初始化")
            return

        try:
            result = self._rag_pipeline.query(
                query, top_k=self._config.top_k
            )
            self.rag_result.emit(json.dumps(result, ensure_ascii=False))
        except Exception as e:
            self.rag_error.emit(str(e))

    @pyqtSlot(str)
    def start_interview(self, config_json: str) -> None:
        """启动面试（异步）"""
        try:
            config = json.loads(config_json)
            self._agent = None  # 清除旧 agent

            self._interview_worker = InterviewWorker(
                action="start",
                config=config,
                llm_call=self._call_llm,
                cost_tracker=self._cost_tracker,
            )
            self._interview_worker.progress.connect(self._on_interview_progress)
            self._interview_worker.error.connect(self.interview_error)
            self._interview_worker.finished.connect(self._on_interview_finished)
            self._interview_worker.start()
        except Exception as e:
            self.interview_error.emit(str(e))

    @pyqtSlot(str)
    def submit_answer(self, answer: str) -> None:
        """提交面试回答（异步）"""
        if not self._agent:
            self.interview_error.emit("没有活跃的面试")
            return

        try:
            self._interview_worker = InterviewWorker(
                action="answer",
                config={},
                user_answer=answer,
                llm_call=self._call_llm,
                cost_tracker=self._cost_tracker,
                agent_ref=self._agent,
            )
            self._interview_worker.progress.connect(self._on_interview_progress)
            self._interview_worker.error.connect(self.interview_error)
            self._interview_worker.finished.connect(self._on_interview_finished)
            self._interview_worker.start()
        except Exception as e:
            self.interview_error.emit(str(e))

    @pyqtSlot()
    def save_midway(self) -> None:
        """中途保存并退出"""
        if not self._agent:
            self.interview_progress.emit(
                "midway_saved", json.dumps({"error": "没有活跃的面试"})
            )
            return

        try:
            self._interview_worker = InterviewWorker(
                action="save_midway",
                config={},
                agent_ref=self._agent,
            )
            self._interview_worker.progress.connect(self._on_interview_progress)
            self._interview_worker.error.connect(self.interview_error)
            self._interview_worker.finished.connect(self._on_interview_finished)
            self._interview_worker.start()
        except Exception as e:
            self.interview_error.emit(str(e))

    @pyqtSlot()
    def discard_interview(self) -> None:
        """不保存直接退出（丢弃当前面试进度）"""
        if self._agent is None:
            return
        try:
            self._interview_worker = InterviewWorker(
                action="discard",
                config={},
                agent_ref=self._agent,
            )
            self._interview_worker.progress.connect(self._on_interview_progress)
            self._interview_worker.error.connect(self.interview_error)
            self._interview_worker.finished.connect(self._on_interview_finished)
            self._interview_worker.start()
        except Exception as e:
            self.interview_error.emit(str(e))

    def _on_interview_progress(self, event_type: str, data_json: str) -> None:
        """面试进度回调（在主线程中执行）"""
        # archive_data 事件：后端自动归档到文件，并向前端回传存档结果（含路径）
        if event_type == "archive_data":
            try:
                data = json.loads(data_json)
                from obsidian.archive import InterviewArchiver

                interviews_path = self._config.interviews_path or os.path.join(
                    self._project_dir, "data", "interviews",
                )
                os.makedirs(interviews_path, exist_ok=True)
                archiver = InterviewArchiver(interviews_path)
                archive_result = archiver.archive(
                    session_data=data.get("session", {}),
                    score=data.get("score", 0),
                    completion_rate=data.get("completion_rate", 0),
                    interview_transcript=data.get("transcript", ""),
                )
                # archive() 返回归一化的字典（含 'path' / 'filename'），兼容旧版本字符串返回
                if isinstance(archive_result, dict):
                    saved_path = archive_result.get("path") or archive_result.get("filename")
                else:
                    saved_path = str(archive_result) if archive_result else None

                log.info(
                    "自动归档成功: score=%s, rate=%s%%, midway=%s, path=%s",
                    data.get("score"), data.get("completion_rate"),
                    data.get("saved_midway"), saved_path,
                )
                # 将当前保存路径加入「所有路径」列表，供历史记录汇总
                self._config.add_interviews_path(interviews_path)
                # 通知前端：归档已完成 + 保存路径
                self.interview_progress.emit(
                    "archive_done",
                    json.dumps(
                        {
                            "ok": True,
                            "path": saved_path,
                            "interviews_path": interviews_path,
                            "filename": os.path.basename(saved_path) if saved_path else None,
                        },
                        ensure_ascii=False,
                    ),
                )
            except Exception as e:
                log.warning("自动归档失败: %s", e)
                self.interview_progress.emit(
                    "archive_done",
                    json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False),
                )
            return

        self.interview_progress.emit(event_type, data_json)

    def _on_interview_finished(self) -> None:
        """面试 Worker 线程结束后的回调"""
        # 保存 agent 引用（start 后用于后续 answer 调用）
        if (
            self._interview_worker
            and self._interview_worker._agent_ref is not None
        ):
            if self._agent is None:
                self._agent = self._interview_worker._agent_ref
            elif self._interview_worker._action in ("save_midway", "discard"):
                # 退出 / 丢弃 后清空引用
                if self._interview_worker._agent_ref is None:
                    self._agent = None
        self._interview_worker = None

    @pyqtSlot(str)
    def archive_interview(self, result_json: str) -> None:
        """归档面试结果（同步，快速操作）"""
        try:
            data = json.loads(result_json)

            from obsidian.archive import InterviewArchiver

            interviews_path = self._config.interviews_path or os.path.join(
                self._project_dir, "data", "interviews",
            )
            os.makedirs(interviews_path, exist_ok=True)

            archiver = InterviewArchiver(interviews_path)
            file_path = archiver.archive(
                session_data=data.get("session", {}),
                score=data.get("score", 0),
                completion_rate=data.get("completion_rate", 0),
                interview_transcript=data.get("transcript", ""),
            )

            self.rag_result.emit(
                json.dumps(
                    {"archived": True, "path": file_path},
                    ensure_ascii=False,
                )
            )
        except Exception as e:
            self.rag_error.emit(str(e))

    @pyqtSlot(str)
    def update_config(self, updates_json: str) -> None:
        """更新配置"""
        try:
            updates = json.loads(updates_json)

            # 如果 interviews_path 变更了，记录到「所有路径」列表
            if "interviews_path" in updates and updates["interviews_path"]:
                new_path = updates["interviews_path"]
                self._config.add_interviews_path(new_path)

            self._config.update(updates)

            # 如果知识库路径变了，重新加载
            if "knowledge_base_path" in updates:
                self._rebuild_index()

            if "rag_mode" in updates:
                self._vector_store._mode = updates["rag_mode"]
                self._rebuild_index()

        except Exception as e:
            self.rag_error.emit(str(e))

    @pyqtSlot()
    def check_update(self) -> None:
        """检查更新（异步，请求 GitHub API）"""
        # 复用已有引用，防止 worker 被 GC
        if self._update_worker is not None and self._update_worker.isRunning():
            return
        worker = UpdateCheckWorker(
            repo_owner=os.environ.get("GITHUB_REPO_OWNER", ""),
            repo_name=os.environ.get("GITHUB_REPO_NAME", "interview-assistant"),
        )
        worker.finished.connect(self.update_check_result)
        worker.error.connect(
            lambda e: self.update_check_result.emit(
                json.dumps({"error": str(e)})
            )
        )
        worker.finished.connect(worker.deleteLater)
        self._update_worker = worker
        worker.start()

    @pyqtSlot(str)
    def open_url(self, url: str) -> None:
        """在系统浏览器中打开 URL"""
        from PyQt6.QtGui import QDesktopServices
        from PyQt6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl(url))

    # ── 窗口控制 ──────────────────────────────────────────────────

    @pyqtSlot()
    def window_minimize(self) -> None:
        """最小化窗口"""
        if self._parent_window:
            self._parent_window.showMinimized()

    @pyqtSlot()
    def window_maximize(self) -> None:
        """最大化 / 还原窗口"""
        if self._parent_window:
            self._parent_window.toggle_maximize()

    @pyqtSlot()
    def window_close(self) -> None:
        """关闭窗口 — 由前端 Element Plus 全局弹窗确认后调用，直接退出"""
        QApplication.quit()

    @pyqtSlot()
    def window_start_drag(self) -> None:
        """开始窗口拖拽（响应标题栏鼠标按下）"""
        if sys.platform != "win32" or not self._parent_window:
            return
        import ctypes
        WM_SYSCOMMAND = 0x0112
        SC_MOVE = 0xF012
        ctypes.windll.user32.ReleaseCapture()
        ctypes.windll.user32.SendMessageW(
            int(self._parent_window.winId()), WM_SYSCOMMAND, SC_MOVE, 0
        )

    @pyqtSlot(str)
    def generate_questions(self, config_json: str) -> None:
        """生成面试题（异步 LLM 调用）"""
        # TODO: 实现基于知识库的题目生成
        self.rag_result.emit(
            json.dumps(
                {"status": "需要配置 LLM API Key 后使用"}, ensure_ascii=False
            )
        )


class UpdateCheckWorker(QThread):
    """检查更新工作线程"""

    finished = pyqtSignal(str)  # JSON 结果
    error = pyqtSignal(str)

    def __init__(self, repo_owner: str, repo_name: str) -> None:
        super().__init__()
        self._repo_owner = repo_owner
        self._repo_name = repo_name

    def run(self) -> None:
        try:
            import requests
            from version import __version__

            url = (
                f"https://api.github.com/repos/"
                f"{self._repo_owner}/{self._repo_name}/releases/latest"
            )
            resp = requests.get(url, timeout=10)
            if resp.status_code == 404:
                self.finished.emit(
                    json.dumps(
                        {"has_update": False, "current": __version__}
                    )
                )
                return

            resp.raise_for_status()
            data = resp.json()
            latest_tag = data.get("tag_name", "").lstrip("v")

            has_update = self._compare_versions(__version__, latest_tag)

            self.finished.emit(
                json.dumps(
                    {
                        "has_update": has_update,
                        "current": __version__,
                        "latest": latest_tag,
                        "release_url": data.get("html_url", ""),
                        "release_name": data.get("name", ""),
                        "body": data.get("body", ""),
                    },
                    ensure_ascii=False,
                )
            )
        except requests.RequestException as e:
            self.error.emit(f"网络请求失败: {e}")
        except Exception as e:
            self.error.emit(str(e))

    def _compare_versions(self, current: str, latest: str) -> bool:
        """比较版本号"""

        def parse(v: str) -> tuple:
            try:
                return tuple(int(x) for x in v.split("."))
            except ValueError:
                return (0, 0, 0)

        return parse(latest) > parse(current)
