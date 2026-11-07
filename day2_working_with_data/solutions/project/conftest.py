"""pytest setup for the Order Analytics project.

- Makes `import order_analytics` find the package next to this file.
- Provides a `data_dir` fixture pointing at day2_working_with_data/data.
"""

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent


def pytest_pycollect_makemodule(module_path, parent):
    """Runs just before each test file in this folder is imported.

    The practice project and the solution project both define a package called
    `order_analytics`. Forget any copy imported earlier in this pytest run and
    put this folder first on the import path, so the tests here always test
    the package next to them.
    """
    for name in [m for m in sys.modules if m.split(".")[0] == "order_analytics"]:
        del sys.modules[name]
    if sys.path[0] != str(HERE):
        sys.path.insert(0, str(HERE))


@pytest.fixture
def data_dir() -> Path:
    for parent in HERE.parents:
        if (parent / "data" / "orders_messy.csv").is_file():
            return parent / "data"
    raise FileNotFoundError("day2_working_with_data/data not found")
