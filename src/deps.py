"""Bağımlılık yönetimi – eksik paketleri otomatik yükler."""

import subprocess
import sys


def ensure_package(pkg, import_as=None):
    """Paketi import et; yoksa pip ile yükle."""
    name = import_as or pkg
    try:
        return __import__(name)
    except ImportError:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", pkg,
             "--break-system-packages", "-q"])
        return __import__(name)


openpyxl = ensure_package("openpyxl")
xlrd = ensure_package("xlrd")
