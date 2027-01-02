"""Shares the toolkit of ../indian-courtroom and the helpers of ../raat-1210; cast, sets and art of this film live here."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); B = os.path.join(ROOT, "assets", "build"); os.makedirs(B, exist_ok=True)
sys.path[:0] = [HERE, os.path.join(ROOT, "..", "raat-1210", "blender"), os.path.join(ROOT, "..", "indian-courtroom", "blender")]; sys.path.remove(HERE); sys.path.insert(0, HERE)
IMG = lambda k: os.path.join(B, f"img_{k}.png")
