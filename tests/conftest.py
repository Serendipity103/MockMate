"""pytest fixtures 共享配置"""

import pytest
import tempfile
import shutil


@pytest.fixture
def temp_data_dir():
    """临时数据目录，测试结束后自动清理"""
    tmp = tempfile.mkdtemp()
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)
