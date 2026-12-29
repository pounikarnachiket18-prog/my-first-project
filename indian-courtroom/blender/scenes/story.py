"""Renders the stories-cut shots. story.py SHOT FIRST LAST scale% spp [step], or story.py preview IDS N scale% spp"""
import sys, os, runpy
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, ".."))
import lib.story
m = "preview.py" if sys.argv[1] == "preview" else "film.py"
if m == "preview.py": sys.argv.pop(1)
runpy.run_path(os.path.join(D, m), run_name="__main__")
