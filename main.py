"""Entry program: write the napping-reindeer picture to the output.

Python 3, standard library only. Deterministic: every run writes the
identical bytes of entry.png (rendered locally by render.py, which
draws the whole scene procedurally with Pillow).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(HERE, "entry.png"),
                os.path.join(OUT, "entry.png"))
print("wrote entry.png", file=sys.stderr)
