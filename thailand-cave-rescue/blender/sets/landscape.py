"""Shared exterior: the Doi Nang Non karst range above a valley with the boys' football field.
World layout (metres): field at origin, road heads north-west to the cave mouth at CAVE, the ridge runs E-W at y~600-1400."""
import math, random
from lib import core, world as W, materials as M
from mathutils import Vector

CAVE = (-420.0, 520.0)        # foot of the range, where the entrance cliff stands
ROAD = [(-40, 30, 0), (-110, 110, 0), (-210, 230, 0), (-310, 370, 0), (-400, 480, 0)]

def towers(seed=3):
    r = random.Random(seed); T = []
    for k in range(26):                         # the main ridge ("sleeping lady" silhouette)
        x = -1700 + k * 135 + r.uniform(-40, 40)
        T.append((x, 900 + r.uniform(-250, 300) + 0.0002 * x * x, r.uniform(180, 420), r.uniform(110, 190)))
    for k in range(14):                         # isolated towers in the plain
        T.append((r.uniform(-1500, 1500), r.uniform(-1400, 300), r.uniform(60, 190), r.uniform(50, 110)))
    T = [t for t in T if math.hypot(t[0], t[1]) > 260 and math.hypot(t[0] - CAVE[0], t[1] - CAVE[1]) > 90]
    T.append((CAVE[0] + 20, CAVE[1] + 200, 330, 190))   # the hill the cave runs under
    return T

def build(trees=900, field=True, road=True, res=260, size=4200, tree_region=None, sway=False, seed=3):
    hfn = W.karst_height_fn(towers(seed), seed=seed, base=5.0, valley=(0, 0, 140))
    def h2(x, y):          # flatten a corridor for the road
        z = hfn(x, y)
        if road:
            d = min(_seg_dist(x, y, a, b) for a, b in zip(ROAD, ROAD[1:]))
            if d < 16:
                f = max(0.0, min(1.0, (d - 6) / 10)); f = f * f * (3 - 2 * f)
                z = z * f + min(z, 1.5) * (1 - f)
        return z
    ter = W.terrain(h2, size=(size, size), res=res)
    def avoid(x, y):
        if field and abs(x) < 50 and abs(y) < 36: return True
        if road and min(_seg_dist(x, y, a, b) for a, b in zip(ROAD, ROAD[1:])) < 8: return True
        return False
    reg = tree_region or (-700, 700, -500, 1200)
    P = M._photo()
    near = (lambda x, y: avoid(x, y) or (field and abs(x) < 170 and -110 < y < 230)) if P else avoid
    tr = W.forest(h2, trees, reg, seed=seed, scale=(9, 18), max_slope=2.5, avoid=near)
    if P and field:   # photoreal trees, shrubs and grass around the pitch, where cameras get close
        fa = lambda x, y: abs(x) < 40 and abs(y) < 28 or (road and min(_seg_dist(x, y, a, b) for a, b in zip(ROAD, ROAD[1:])) < 6)
        tr += W.jungle(h2, (-75, 75, -60, 70), seed=seed + 40, trees=int(__import__('os').environ.get('HERO_TREES', 14)), shrubs=0, ferns=0,
                       rocks=0, avoid=lambda x, y: fa(x, y) or (abs(x) < 46 and abs(y) < 33), tree_scale=(3.0, 4.2))
        tr += W.jungle(h2, (-170, 170, -110, 230), seed=seed + 42, trees=60, shrubs=0, ferns=0, rocks=0, far=True,
                       avoid=lambda x, y: fa(x, y) or (abs(x) < 75 and -60 < y < 70), tree_scale=(3.2, 4.6))
        W.jungle(h2, (-70, 70, -55, 65), seed=seed + 41, trees=0, shrubs=110, ferns=120, grass=420, rocks=8, avoid=fa)
    if sway: W.sway(tr, amp=1.2)
    if field: W.football_field((0, 0, 0.0))
    if road: W.dirt_road(ROAD, width=4.5, z_fn=h2)
    return h2, ter, tr

def _seg_dist(x, y, a, b):
    ax, ay = a[0], a[1]; bx, by = b[0], b[1]
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2)) if L2 else 0.0
    return math.hypot(x - (ax + t * dx), y - (ay + t * dy))

def sun(elev=14, azim=250, energy=4.0, color=(1.0, 0.82, 0.6), sky_strength=0.5, angle=1.5):
    core.world_sky(sun_elev=elev, sun_rot=azim, strength=sky_strength)
    s = core.light('SUN', (0, 0, 100), energy, color=color, size=angle, name="Sun")
    s.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim + 90))
    return s
