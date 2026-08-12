"""AI 面试助手 — 启动器

负责环境检查、异常捕获、日志记录，确保任何错误都能以 GUI 弹窗形式反馈给用户。
"""

import os
import sys
import traceback
import logging
from datetime import datetime

# ── 项目根目录 ──────────────────────────────────────────
if getattr(sys, "frozen", False):
    PROJECT_ROOT = os.path.dirname(sys.executable)
else:
    PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(PROJECT_ROOT, "run.log")

# ── 日志 ────────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8", mode="w"),
        logging.StreamHandler(sys.stderr),
    ],
)
log = logging.getLogger("launcher")


def show_error(title: str, message: str) -> None:
    """用 GUI 弹窗显示错误。优先用 PyQt6，失败则用 tkinter。"""
    try:
        from PyQt6.QtWidgets import QApplication, QMessageBox

        app = QApplication.instance() or QApplication(sys.argv)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.exec()
    except Exception:
        try:
            import tkinter.messagebox as mb  # type: ignore[import-untyped]

            mb.showerror(title, message)
        except Exception:
            log.critical("无法显示 GUI 错误弹窗，错误信息如下：\n%s", message)


def check_environment() -> bool:
    """检查运行环境是否就绪。返回 True 表示通过。"""
    log.info("===== 环境检查 =====")
    log.info("项目路径: %s", PROJECT_ROOT)
    log.info("Python: %s", sys.executable)
    log.info("CWD: %s", os.getcwd())

    # 1. 检查 Python 版本
    vi = sys.version_info
    if vi < (3, 10):
        msg = f"Python 版本过低：需要 >= 3.10，当前 {vi.major}.{vi.minor}"
        log.error(msg)
        show_error("环境错误", msg)
        return False
    log.info("Python 版本: %d.%d.%d (OK)", vi.major, vi.minor, vi.micro)

    # 2. 检查关键依赖
    deps = [
        ("PyQt6", "PyQt6.QtWidgets"),
        ("PyQt6-WebEngine", "PyQt6.QtWebEngineWidgets"),
        ("PyQt6-QWebChannel", "PyQt6.QtWebChannel"),
        ("requests", "requests"),
    ]
    for name, module in deps:
        try:
            __import__(module)
            log.info("依赖 %s (OK)", name)
        except ImportError:
            msg = f"缺少依赖：{name}\n\n请运行：pip install {name}"
            log.error(msg)
            show_error("依赖缺失", msg)
            return False

    # 3. 检查前端构建产物（开发模式），打包模式跳过
    if getattr(sys, "frozen", False):
        log.info("打包模式，跳过前端产物检查")
    else:
        dist_index = os.path.join(PROJECT_ROOT, "frontend", "dist", "index.html")
        if not os.path.exists(dist_index):
            msg = (
                "未找到前端构建产物。\n\n"
                "请先构建前端：\n"
                "  cd frontend\n"
                "  npm run build\n\n"
                f"期望路径：{dist_index}"
            )
            log.error(msg)
            show_error("前端缺失", msg)
            return False
        log.info("前端构建产物 (OK)")

    log.info("===== 环境检查通过 =====")
    return True


def main() -> int:
    """启动器主函数。返回 exit code。"""
    try:
        # 切换到项目根目录
        os.chdir(PROJECT_ROOT)
        # 确保 src 包可以被 import(frozen 模式下源码已在内存里,
        # 此处插入主要是兼容开发模式)
        sys.path.insert(0, PROJECT_ROOT)

        # 环境检查
        if not check_environment():
            return 1

        # 确保数据目录存在
        os.makedirs("data", exist_ok=True)
        os.makedirs("data/questions", exist_ok=True)
        os.makedirs("data/interviews", exist_ok=True)

        log.info("===== 启动应用 =====")
        from src.app import main as app_main

        return app_main()

    except SystemExit as e:
        log.info("应用正常退出 (code=%s)", e.code)
        return e.code if isinstance(e.code, int) else 0
    except Exception:
        log.critical("未捕获的异常:\n%s", traceback.format_exc())
        msg = (
            "AI 面试助手启动失败，请检查:\n\n"
            f"1. 日志文件：{LOG_PATH}\n"
            "2. Python 环境和依赖是否完整\n"
            "3. 前端是否已构建\n\n"
            f"错误详情：\n{traceback.format_exc()[-500:]}"
        )
        show_error("启动失败", msg)
        return 1


if __name__ == "__main__":
    sys.exit(main())
