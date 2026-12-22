"""pytest setup for the Research & Report Agent project.

Makes `import report_agent` find the package next to this file.
"""

import sys
from pathlib import Path

HERE = Path(__file__).parent


def pytest_pycollect_makemodule(module_path, parent):
    """Runs just before each test file in this folder is imported.

    The practice project and the solution project both define a package called
    `report_agent`. Forget any copy imported earlier in this pytest run and put this
    folder first on the import path, so the tests here test the package next
    to them.
    """
    for name in [m for m in sys.modules if m.split(".")[0] == "report_agent"]:
        del sys.modules[name]
    if sys.path[0] != str(HERE):
        sys.path.insert(0, str(HERE))
