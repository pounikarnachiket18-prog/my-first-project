"""Shares the character, posing and set toolkit of ../indian-courtroom; everything new for this series lives here."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); B = os.path.join(ROOT, "assets", "build"); os.makedirs(B, exist_ok=True)
sys.path[:0] = [HERE, os.path.join(ROOT, "..", "indian-courtroom", "blender")]
IMG = lambda k: os.path.join(B, f"img_{k}.png")
