"""Grade a folder of EXR frames: grade_seq.py in_dir out_dir preset"""
import sys, os, glob
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade as G


def one(a): p, o, k, i = a; Image.fromarray(G.grade(*G.load(p), k, i)).save(o)


if __name__ == '__main__':
    s, d, k = sys.argv[1:4]; os.makedirs(d, exist_ok=True)
    with ProcessPoolExecutor(4) as x: list(x.map(one, [(p, f'{d}/{i:04d}.png', k, i) for i, p in enumerate(sorted(glob.glob(s + '/*.exr')))]))
