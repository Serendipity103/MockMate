# -*- mode: python ; coding: utf-8 -*-
"""AI 面试助手 — PyInstaller 打包配置

使用方法:
    pip install pyinstaller
    pyinstaller interview-assistant.spec

输出: dist/AI面试助手/AI面试助手.exe
"""

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# spec 自身所在目录 = 项目根目录
PROJECT_ROOT = os.path.abspath(SPECPATH)  # noqa: F821 (SPECPATH 由 PyInstaller 注入)
SRC_DIR = os.path.join(PROJECT_ROOT, "src")

# ── 隐藏导入 ──────────────────────────────────────────────────────────
# 注意: src/__init__.py 存在 -> src/ 是一个 package,模块名是 src.xxx
hiddenimports = [
    # scikit-learn / numpy 全部子模块
    "sklearn",
    "sklearn.feature_extraction.text",
    "sklearn.metrics.pairwise",
    "sklearn.utils._typedefs",
    "sklearn.utils._weight_vector",
    "sklearn.neighbors._typedefs",
    "sklearn.neighbors._quad_tree",
    "numpy",
    "numpy._core",
    "numpy._core._multiarray_umath",
    # 项目内部模块(以 src. 为前缀,因为 src/__init__.py 存在)
    "src",
    "src.app",
    "src.bridge",
    "src.config",
    "src.version",
    "src.core",
    "src.core.cost_tracker",
    "src.core.vector_store",
    "src.core.rag",
    "src.core.agent",
    "src.knowledge",
    "src.knowledge.loader",
    "src.knowledge.models",
    "src.knowledge.indexer",
    "src.knowledge.question_gen",
    "src.obsidian",
    "src.obsidian.archive",
]
hiddenimports += collect_submodules("sklearn")
hiddenimports += collect_submodules("numpy")
hiddenimports += collect_submodules("PyQt6")
hiddenimports += collect_submodules("PyQt6.QtCore")
hiddenimports += collect_submodules("PyQt6.QtGui")
hiddenimports += collect_submodules("PyQt6.QtWidgets")
hiddenimports += collect_submodules("PyQt6.QtWebEngineCore")
hiddenimports += collect_submodules("PyQt6.QtWebEngineWidgets")
hiddenimports += collect_submodules("PyQt6.QtWebChannel")
hiddenimports += collect_submodules("PyQt6.QtNetwork")
hiddenimports += collect_submodules("PyQt6.QtQml")
hiddenimports += collect_submodules("PyQt6.QtQuick")
# 去重
hiddenimports = sorted(set(hiddenimports))

# ── 数据文件 ──────────────────────────────────────────────────────────
datas = [
    (os.path.join(PROJECT_ROOT, "frontend", "dist"), "frontend/dist"),
    (os.path.join(PROJECT_ROOT, "config.example.json"), "."),
    (os.path.join(PROJECT_ROOT, "data", "questions"), "data/questions"),
]

# PyQt6 自身的 translation/qml/qrc 文件(避免 WebEngine 运行时找不到 Qt 资源)
for pkg in ("PyQt6", "PyQt6.QtCore", "PyQt6.QtNetwork", "PyQt6.QtWebEngineCore"):
    datas += collect_data_files(
        pkg,
        includes=["*.qm", "*.qrc", "*.qml"],
    )
datas = list(set(datas))

# ── Analysis ──────────────────────────────────────────────────────────
a = Analysis(
    ["run.py"],
    # pathex 加入 src/ 根目录与项目根目录,让 PyInstaller 能解析 src.xxx 形式导入
    pathex=[PROJECT_ROOT, SRC_DIR],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 注意:pytest 与 unittest 不可排除 — numpy.testing / scipy / sklearn 链路依赖 unittest
        "matplotlib",
        "PIL",
        "cv2",
        "PySide6",
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        "shiboken6",
    ],
    noarchive=False,
)

# ── PYZ ───────────────────────────────────────────────────────────────
pyz = PYZ(a.pure)

# ── EXE ───────────────────────────────────────────────────────────────
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="AI面试助手",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=True,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# ── COLLECT ───────────────────────────────────────────────────────────
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="AI面试助手",
)
