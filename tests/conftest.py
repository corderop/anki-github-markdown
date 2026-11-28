import runpy
from pathlib import Path


def pytest_configure(config):
    # The addon's dependencies aren't installed in the virtual environment: make
    # sure the vendored copy the code imports exists and matches uv.lock.
    vendor_script = Path(__file__).resolve().parent.parent / "scripts" / "vendor.py"
    runpy.run_path(str(vendor_script))["vendor"]()
