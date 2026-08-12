"""AI 面试助手 — 应用入口

PyQt6 + QWebEngine + Vue 3 前端混合架构。
加载 Vue 前端构建产物，通过 QWebChannel 与 Python 后端通信。

通过 run.py 启动，不要直接运行此文件。
"""

import ctypes
import os
import sys
import logging
from ctypes import wintypes

from PyQt6.QtCore import QUrl, Qt, QSize
from PyQt6.QtGui import QIcon, QAction, QFont, QColor
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QLabel,
    QPushButton,
    QDialog,
    QGraphicsDropShadowEffect,
    QSystemTrayIcon,
    QMenu,
    QMessageBox,
    QFrame,
)


# ── frozen 路径工具 ───────────────────────────────────────────
def _is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def _get_app_dir() -> str:
    """返回应用根目录：开发模式=项目根目录，打包模式=exe 所在目录"""
    if _is_frozen():
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _get_resource_dir() -> str:
    """返回只读资源目录：打包模式=sys._MEIPASS，开发模式=项目根目录"""
    if _is_frozen():
        return sys._MEIPASS  # type: ignore[attr-defined]
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebChannel import QWebChannel

from src.bridge import BridgeBackend

log = logging.getLogger("app")

# 窗口样式（启用可调整大小边框 + Aero Snap）
GWL_STYLE = -16
WS_THICKFRAME = 0x00040000

# SetWindowPos 标志
SWP_FRAMECHANGED = 0x0020
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_NOZORDER = 0x0004

# Windows 11 DWM 圆角属性
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWCP_ROUND = 2


class MainWindow(QMainWindow):
    """AI 面试助手主窗口 — 无边框 + 自绘标题栏"""

    def __init__(self) -> None:
        super().__init__(None, Qt.WindowType.FramelessWindowHint)
        self._backend = None
        self._tray_icon = None
        self._maximized = False

        self.setWindowTitle("AI 面试助手")
        self.setMinimumSize(1100, 720)
        self.resize(1280, 800)

        # 窗口图标
        icon_path = self._find_icon()
        if icon_path and os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # 中央布局
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # QWebEngineView
        self._webview = QWebEngineView()
        self._webview.setObjectName("webview")
        layout.addWidget(self._webview)

        # 配置 QWebChannel
        log.info("正在初始化 BridgeBackend...")
        self._setup_channel()

        # 加载前端
        self._load_frontend()

        # 系统托盘
        self._setup_tray()

        log.info("MainWindow 初始化完成")

    # ── 外观 ──────────────────────────────────────────────────────

    def _apply_rounded_corners(self) -> None:
        """在 Windows 11 上启用原生圆角窗口"""
        if sys.platform != "win32":
            return
        try:
            preference = ctypes.c_int(DWMWCP_ROUND)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                wintypes.HWND(int(self.winId())),
                ctypes.c_uint(DWMWA_WINDOW_CORNER_PREFERENCE),
                ctypes.byref(preference),
                ctypes.sizeof(preference),
            )
        except Exception:
            pass  # 非 Win11 或 DWM 不可用

    def _enable_window_snap(self) -> None:
        """启用 Aero Snap 吸附（拖动到顶部最大化、左右半屏、四角分屏）"""
        if sys.platform != "win32":
            return
        try:
            hwnd = int(self.winId())
            user32 = ctypes.windll.user32

            # 显式声明 64 位参数类型，避免 OverflowError
            user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
            user32.GetWindowLongPtrW.restype = ctypes.c_longlong
            user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_longlong]

            # 获取当前窗口样式
            style = user32.GetWindowLongPtrW(wintypes.HWND(hwnd), GWL_STYLE)
            # 添加 WS_THICKFRAME（可调整大小边框 + Aero Snap 吸附）
            style |= WS_THICKFRAME
            user32.SetWindowLongPtrW(wintypes.HWND(hwnd), GWL_STYLE, style)

            # 刷新窗口框架
            user32.SetWindowPos(
                wintypes.HWND(hwnd), None,
                0, 0, 0, 0,
                SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER,
            )
        except Exception as exc:
            log.warning("启用 Aero Snap 失败: %s", exc)

    def _find_icon(self) -> str:
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", "frontend", "public", "favicon.ico"),
            os.path.join(os.path.dirname(__file__), "..", "frontend", "src", "assets", "logo.png"),
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        return ""

    # ── QWebChannel / 前端 ─────────────────────────────────────────

    def _setup_channel(self) -> None:
        config_path = os.path.join(os.getcwd(), "config.json")
        self._channel = QWebChannel()
        self._backend = BridgeBackend(config_path, parent_window=self)
        self._channel.registerObject("backend", self._backend)
        self._webview.page().setWebChannel(self._channel)
        log.info("QWebChannel 配置完成")

    def _load_frontend(self) -> None:
        dist_path = self._find_dist()
        if dist_path:
            index_path = os.path.join(dist_path, "index.html")
            self._webview.load(QUrl.fromLocalFile(os.path.abspath(index_path)))
            log.info("加载前端: %s", index_path)
        else:
            log.warning("未找到前端构建产物")
            self._webview.setHtml(
                """<html><body style="font-family:sans-serif;display:flex;
                align-items:center;justify-content:center;height:100vh;
                background:#f5f5f5;">
                <div style="text-align:center">
                <h1>AI 面试助手</h1>
                <p>前端文件未找到，请先构建：</p>
                <pre style="background:#eee;padding:10px;border-radius:8px;">
cd frontend && npm run build</pre></div></body></html>"""
            )

    def _find_dist(self) -> str:
        resource_root = _get_resource_dir()
        candidates = [
            os.path.join(resource_root, "frontend", "dist"),
            os.path.join(resource_root, "..", "frontend", "dist"),
        ]
        for path in candidates:
            if os.path.exists(os.path.join(path, "index.html")):
                return path
        return ""

    # ── 系统托盘 ───────────────────────────────────────────────────

    def _setup_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self._tray_icon = QSystemTrayIcon(self)
        self._tray_icon.setToolTip("AI 面试助手")

        tray_menu = QMenu()
        show_action = QAction("显示窗口", self)
        show_action.triggered.connect(self._show_from_tray)
        tray_menu.addAction(show_action)
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(QApplication.quit)
        tray_menu.addAction(quit_action)
        self._tray_icon.setContextMenu(tray_menu)
        self._tray_icon.show()

    def _show_from_tray(self) -> None:
        self.showNormal()
        self.activateWindow()
        self.raise_()

    # ── 窗口控制（供 BridgeBackend 调用）────────────────────────────

    def toggle_maximize(self) -> None:
        """切换最大化 / 还原"""
        if self._maximized:
            self.showNormal()
            self._maximized = False
        else:
            self.showMaximized()
            self._maximized = True

    def changeEvent(self, event) -> None:
        """监听窗口状态变化（非标题栏按钮触发时也同步状态）"""
        super().changeEvent(event)

    def closeEvent(self, event) -> None:
        # 确认弹窗已由 BridgeBackend.window_close() 独立处理，
        # closeEvent 直接放行即可。
        event.accept()

    def mouseDoubleClickEvent(self, event) -> None:
        """双击标题栏区域切换最大化"""
        if event.button() == Qt.MouseButton.LeftButton:
            # 仅当双击在顶部 40px 区域时触发
            if event.position().y() <= 40:
                self.toggle_maximize()
                return
        super().mouseDoubleClickEvent(event)


# ============================================================
# 自定义确认对话框（与前端风格统一：圆角、白底、Element Plus 配色）
# ============================================================

# 退出对话框样式
DIALOG_QSS = """
QDialog#ModernConfirmDialog {
    background: #ffffff;
    border-radius: 12px;
}
QLabel#DialogTitle {
    color: #303133;
    font-size: 16px;
    font-weight: 600;
    padding: 0;
    background: transparent;
}
QLabel#DialogMessage {
    color: #606266;
    font-size: 14px;
    line-height: 1.6;
    padding: 0;
    background: transparent;
}
QLabel#DialogIcon {
    background: transparent;
    color: #409eff;
}
QPushButton#PrimaryBtn {
    background: #409eff;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 500;
    min-width: 88px;
}
QPushButton#PrimaryBtn:hover { background: #66b1ff; }
QPushButton#PrimaryBtn:pressed { background: #3a8ee6; }

QPushButton#DangerBtn {
    background: #ffffff;
    color: #f56c6c;
    border: 1px solid #f56c6c;
    border-radius: 6px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 500;
    min-width: 88px;
}
QPushButton#DangerBtn:hover { background: #fef0f0; color: #f78989; border-color: #f78989; }
QPushButton#DangerBtn:pressed { background: #fbc4c4; }

QPushButton#PlainBtn {
    background: #ffffff;
    color: #606266;
    border: 1px solid #dcdfe6;
    border-radius: 6px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 500;
    min-width: 88px;
}
QPushButton#PlainBtn:hover { color: #409eff; border-color: #c6e2ff; background: #ecf5ff; }
QPushButton#PlainBtn:pressed { color: #3a8ee6; border-color: #3a8ee6; }

QFrame#Divider {
    background: #ebeef5;
    border: none;
    max-height: 1px;
}
"""


class ModernConfirmDialog(QDialog):
    """与前端 Element Plus 风格一致的模态确认对话框。

    支持三种按钮（cancel / discard / confirm）以适配「保存 / 不保存 / 取消」三选择。

    返回值（exec）:
        10 = 已确认 / 保存并退出（RESULT_CONFIRM）
        11 = 取消（RESULT_CANCEL）
        12 = 丢弃 / 不保存并退出（RESULT_DISCARD）
    """

    # 自定义返回值（避开 QDialog.Accepted=1 / Rejected=0，以免按钮判断混乱）
    RESULT_CONFIRM = 10
    RESULT_CANCEL = 11
    RESULT_DISCARD = 12

    def __init__(
        self,
        parent,
        title: str = "退出确认",
        message: str = "",
        confirm_text: str = "确定",
        cancel_text: str = "取消",
        discard_text: str = None,
        icon_text: str = "?",
        icon_color: str = "#409eff",
    ) -> None:
        super().__init__(parent)
        self.setObjectName("ModernConfirmDialog")
        self.setWindowTitle(title)
        # 无边框 + 自定内容（保持窗口圆角）
        self.setWindowFlags(
            Qt.WindowType.Dialog
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setModal(True)
        self.setFixedSize(440, 220)
        self.setStyleSheet(DIALOG_QSS)

        # 阴影
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        # 主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 18)
        layout.setSpacing(0)

        # ── 标题行（图标 + 标题）──
        title_row = QHBoxLayout()
        title_row.setSpacing(12)
        title_row.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(icon_text)
        icon_label.setObjectName("DialogIcon")
        icon_font = QFont()
        icon_font.setPointSize(22)
        icon_font.setBold(True)
        icon_label.setFont(icon_font)
        icon_label.setStyleSheet(
            f"color: {icon_color}; background: rgba(64,158,255,0.10); "
            "border-radius: 50%; padding: 0px; min-width: 36px; max-width: 36px; "
            "min-height: 36px; max-height: 36px;"
        )
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_row.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignTop)

        title_label = QLabel(title)
        title_label.setObjectName("DialogTitle")
        title_row.addWidget(title_label, 1, Qt.AlignmentFlag.AlignVCenter)

        layout.addLayout(title_row)
        layout.addSpacing(14)

        # ── 提示文案 ──
        msg_label = QLabel(message)
        msg_label.setObjectName("DialogMessage")
        msg_label.setWordWrap(True)
        msg_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addWidget(msg_label)
        layout.addSpacing(18)

        # ── 分隔线 ──
        divider = QFrame()
        divider.setObjectName("Divider")
        divider.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(divider)
        layout.addSpacing(14)

        # ── 按钮行 ──
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch(1)

        cancel_btn = QPushButton(cancel_text)
        cancel_btn.setObjectName("PlainBtn")
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(lambda: self.done(self.RESULT_CANCEL))
        self._cancel_btn = cancel_btn

        confirm_btn = QPushButton(confirm_text)
        confirm_btn.setObjectName("PrimaryBtn")
        confirm_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        confirm_btn.setDefault(True)
        confirm_btn.clicked.connect(lambda: self.done(self.RESULT_CONFIRM))
        self._confirm_btn = confirm_btn

        if discard_text:
            discard_btn = QPushButton(discard_text)
            discard_btn.setObjectName("DangerBtn")
            discard_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            discard_btn.clicked.connect(self._on_discard_clicked)
            self._discard_btn = discard_btn

        # 从右往左布局：确认 → 不保存 → 取消（取消放最右边）
        # 注意：按钮顺序按用户截图（保存、不保存、取消）。但更合理的顺序是「次要→主要→取消」
        # 这里采用 主→危险→取消 的左侧对齐排列
        btn_row.addWidget(confirm_btn)
        if discard_text:
            btn_row.addWidget(discard_btn)
        btn_row.addWidget(cancel_btn)

        layout.addLayout(btn_row)
        self.setResult = self._set_result_internal  # type: ignore[assignment]

    def _on_discard_clicked(self) -> None:
        """点击「不保存」按钮的回调"""
        self.done(self.RESULT_DISCARD)

    def done(self, result: int) -> None:
        super().done(result)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self.done(self.RESULT_CANCEL)
            return
        super().keyPressEvent(event)


def main() -> int:
    """应用入口函数。返回 exit code。"""
    project_root = _get_app_dir()
    os.chdir(project_root)

    os.makedirs("data", exist_ok=True)
    os.makedirs("data/questions", exist_ok=True)
    os.makedirs("data/interviews", exist_ok=True)

    existing = QApplication.instance()
    if existing:
        app = existing
        log.info("复用已有 QApplication")
    else:
        app = QApplication(sys.argv)
        app.setApplicationName("AI 面试助手")
        app.setOrganizationName("AI-Interview-Assistant")
        app.setStyle("Fusion")

    try:
        window = MainWindow()
    except Exception:
        log.exception("MainWindow 初始化失败")
        QMessageBox.critical(
            None,
            "启动失败",
            f"窗口初始化失败，请查看日志:\n{os.path.join(project_root, 'run.log')}",
        )
        return 1

    window.show()
    window._apply_rounded_corners()  # 必须在窗口显示后调用
    window._enable_window_snap()     # 启用 Aero Snap 和边缘调整大小
    log.info("主窗口已显示")
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
