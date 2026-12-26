import sys, os
sys.path.insert(0, os.getcwd())
from tools.eda_exec import execute
import json

# First, run build_perfect_4way_panel.py to ensure Layer 11 outlines and stamp holes are fresh and perfect
print("1. Running panel outline builder...")
import tools.build_perfect_4way_panel

print("Panel outline completed.")
