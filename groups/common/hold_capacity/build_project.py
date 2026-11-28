"""build_project.py : make the hold-capacity project tree on your computer, from Python.

    python build_project.py              -> makes the folder hold_capacity/ here, downloads the files, runs main.py
    python build_project.py C:/my/work   -> the same, inside C:/my/work

Or in a notebook cell (Jupyter, Colab, Spyder):   %run build_project.py

What it does, step by step:
  1. makes the folder (os.makedirs)
  2. downloads each file of the project from the course site into it (urllib)
  3. prints the tree
  4. runs main.py inside that folder (subprocess), so you see the CHECK numbers at once
No extra packages for this script; main.py needs numpy.
Already have the files (the zip of the course site)? Then you do not need this script: unzip and run main.py.
"""
import os
import sys
import subprocess
import urllib.request

BASE = "https://raw.githubusercontent.com/L-u-i-s-B-a-t-i-s-t-a/PNSO-2026/main/groups/common/hold_capacity/"
FILES = [
    "main.py",           # the control loop: run this
    "inputs.py",         # every input, by stage
    "stage1.py",         # main dimensions from the number of containers
    "stage2.py",         # count the containers in the real hull
    "stage3.py",         # close the ship by draught
    "deadweight.py",     # cargo + fuel + stores
    "make_hull.py",      # the hull from the KCS parent
    "KCS_offsets.csv",   # the parent hull
]

# ---- 1. the folder -------------------------------------------------------------------------------------------------
parent = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
root = os.path.join(parent, "hold_capacity")
os.makedirs(root, exist_ok=True)
print("project folder:", root)

# ---- 2. the files ----------------------------------------------------------------------------------------------------
for name in FILES:
    path = os.path.join(root, name)
    if os.path.exists(path):
        print(f"  {name:18s} already there (kept: delete it to download again)")
        continue
    try:
        urllib.request.urlretrieve(BASE + name, path)
        print(f"  {name:18s} downloaded, {os.path.getsize(path):,} bytes")
    except Exception as e:
        print(f"  {name:18s} NOT downloaded ({e}). Download it from the Groups section (Tools and resources) and put it in {root}")

# ---- 3. the tree -----------------------------------------------------------------------------------------------------
print()
print("hold_capacity/")
for name in sorted(os.listdir(root)):
    if not name.startswith((".", "__")):
        print("    " + name)

# ---- 4. run it -------------------------------------------------------------------------------------------------------
print()
if all(os.path.exists(os.path.join(root, n)) for n in FILES):
    subprocess.run([sys.executable, "main.py"], cwd=root)     # cwd: main.py imports its neighbours from this folder
else:
    print("Some files are missing: main.py was not run.")
