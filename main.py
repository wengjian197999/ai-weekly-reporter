#!/usr/bin/env python
"""AI Weekly Reporter — 独立入口"""

import sys
import os

# Handle PyInstaller one-file bundle (sys._MEIPASS)
if getattr(sys, "frozen", False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, base_path)

from src.gui.app import run

if __name__ == "__main__":
    run()
