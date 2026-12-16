"""Vehicle library (consistent proportions everywhere) + deterministic traffic.

Local frame of every vehicle: forward = +Y, wheels on X axles, origin on the ground.
"""
import math
import bmesh
from . import geo
from .city import ring_z, MEDIAN, CW, car_color

SPECS = {
    #        L     W     body_h cab_h cab_len cab_off
    "sedan": (4.6, 1.85, 0.75, 0.55, 2.4, -0.2),
    "suv":   (4.8, 1.95, 0.95, 0.65, 2.9, -0.4),
    "hatch": (4.0, 1.8, 0.75, 0.6, 2.2, -0.5),
}


def _car(name, M, c, kind):
    L, W, bh, ch, cl, co = SPECS[kind]
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, 0.32 + bh / 2), (W, L, bh), 0)                    # body (paint)
    geo.add_box(bm, (0, co, 0.32 + bh + ch / 2), (W * 0.86, cl, ch), 1)       # glasshouse
    geo.add_box(bm, (0, co, 0.32 + bh + ch + 0.03), (W * 0.84, cl * 0.8, 0.06), 0)  # roof skin
    for sx in (-1, 1):
        geo.add_box(bm, (sx * W * 0.33, L / 2 + 0.01, 0.32 + bh * 0.7), (W * 0.22, 0.05, 0.14), 3)   # headlights
        geo.add_box(bm, (sx * W * 0.36, -L / 2 - 0.01, 0.32 + bh * 0.72), (W * 0.2, 0.05, 0.14), 4)  # taillights
        for sy in (-1, 1):
            geo.add_cyl(bm, (sx * (W / 2 - 0.12), sy * L * 0.31, 0.34), 0.34, 0.26, 12, 2, axis="X")
    return geo.obj_from_bm(name, bm, [M["car_paint"], M["car_glass"], M["tire"], M["headlight"], M["taillight"]], c, loc=(0, 0, -500))


def _bus(name, M, c, L=12.0, W=2.5, H=3.1):
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, 0.35 + H / 2), (W, L, H), 0)
    geo.add_box(bm, (0, 0, 0.35 + H * 0.62), (W + 0.02, L - 1.0, H * 0.38), 1)
    geo.add_box(bm, (0, L / 2 + 0.01, 0.35 + H * 0.55), (W - 0.3, 0.04, H * 0.5), 1)
    for sx in (-1, 1):
        geo.add_box(bm, (sx * 0.85, L / 2 + 0.02, 0.8), (0.35, 0.05, 0.2), 3)
        geo.add_box(bm, (sx * 0.95, -L / 2 - 0.02, 0.9), (0.25, 0.05, 0.35), 4)
        for sy in (-0.32, 0.3):
            geo.add_cyl(bm, (sx * (W / 2 - 0.15), sy * L, 0.5), 0.5, 0.32, 12, 2, axis="X")
    return geo.obj_from_bm(name, bm, [M["car_paint"], M["car_glass"], M["tire"], M["headlight"], M["taillight"]], c, loc=(0, 0, -500))


def _truck(name, M, c, L=8.0, W=2.4):
    bm = bmesh.new()
    geo.add_box(bm, (0, L / 2 - 1.1, 1.55), (W, 2.2, 2.3), 0)                   # cab
    geo.add_box(bm, (0, L / 2 - 0.4, 2.0), (W - 0.2, 0.9, 0.8), 1)             # windscreen
    geo.add_box(bm, (0, -1.0, 2.1), (W + 0.05, L - 2.4, 3.2), 5)               # box body (white)
    geo.add_box(bm, (0, 0, 0.55), (W * 0.8, L, 0.3), 2)
    for sx in (-1, 1):
        geo.add_box(bm, (sx * 0.8, L / 2 + 0.01, 0.9), (0.3, 0.05, 0.18), 3)
        geo.add_box(bm, (sx * 1.0, -L / 2 + 0.17, 0.75), (0.25, 0.05, 0.25), 4)
        for sy in (L * 0.32, -L * 0.2, -L * 0.34):
            geo.add_cyl(bm, (sx * (W / 2 - 0.15), sy, 0.48), 0.48, 0.35, 12, 2, axis="X")
    return geo.obj_from_bm(name, bm, [M["car_paint"], M["car_glass"], M["tire"], M["headlight"], M["taillight"], M["white"]],
                           c, loc=(0, 0, -500))


def build_sources(M, c):
    srcs = dict(
        sedan=_car("Src_Sedan", M, c, "sedan"),
        suv=_car("Src_SUV", M, c, "suv"),
        hatch=_car("Src_Hatch", M, c, "hatch"),
        bus=_bus("Src_Bus", M, c),
        truck=_truck("Src_Truck", M, c),
    )
    srcs["bus"].color = (0.92, 0.92, 0.9, 1)
    return srcs


# ---------------------------------------------------------------- lanes
class Lane:
    """A straight lane along X or Y with optional ring-road height profile."""

    def __init__(self, axis, offset, direction, lo, hi, profile=None, speed=13.0):
        self.axis, self.offset, self.dir, self.lo, self.hi = axis, offset, direction, lo, hi
        self.profile = profile
        self.speed = speed

    @property
    def length(self):
        return self.hi - self.lo

    def at(self, s):
        """Position + heading for arc parameter s (wraps)."""
        s = (s % self.length)
        p = self.lo + s if self.dir > 0 else self.hi - s
        z = self.profile(p) if self.profile else 0.0
        if self.axis == "y":
            return (self.offset, p, z + 0.03), (0.0 if self.dir > 0 else math.pi)
        return (p, self.offset, z + 0.03), (-math.pi / 2 if self.dir > 0 else math.pi / 2)


def ring_lanes(speed=13.0):
    lanes = []
    for k in range(4):
        xo = MEDIAN + 0.5 + 1.75 + 3.5 * k
        lanes.append(Lane("y", xo, +1, -760, 760, ring_z, speed * (1.0 + 0.08 * k)))
        lanes.append(Lane("y", -xo, -1, -760, 760, ring_z, speed * (1.0 + 0.08 * k)))
    return lanes


def cross_lanes(speed=11.0):
    lanes = []
    for k in range(3):
        yo = MEDIAN + 0.4 + 1.75 + 3.5 * k
        lanes.append(Lane("x", -yo, +1, -760, 760, None, speed))
        lanes.append(Lane("x", yo, -1, -760, 760, None, speed))
    return lanes


def frontage_lanes(speed=10.0):
    lanes = []
    for sx in (-1, 1):
        for k in range(3):
            xo = sx * (20.0 + 0.4 + 1.75 + 3.5 * k)
            lanes.append(Lane("y", xo, sx, -760, 760, None, speed))
    return lanes


class Traffic:
    """Cars distributed on lanes; positions are a pure function of time.

    ``closed(lane, s, t)`` lets shots stop/remove cars (road closure at 11 PM).
    """

    def __init__(self, lanes, srcs, coll, rng, gap=(14, 40), mix=None, name="Car"):
        self.cars = []
        mix = mix or [("sedan", 5), ("suv", 3), ("hatch", 2), ("bus", 0.4), ("truck", 0.6)]
        bag = [k for k, w in mix for _ in range(int(w * 10))]
        for li, lane in enumerate(lanes):
            s = rng.uniform(0, 20)
            while s < lane.length - 10:
                kind = rng.choice(bag)
                ob = geo.link_copy(srcs[kind], f"{name}_{li}_{int(s)}", (0, 0, -500), 0, coll,
                                   color=(0.92, 0.92, 0.9) if kind == "bus" else car_color(rng))
                self.cars.append((ob, lane, s, rng.uniform(0.92, 1.08)))
                s += rng.uniform(*gap) + (10 if kind in ("bus", "truck") else 0)

    def pose(self, t, cull=None, zone=None, allow=None, window=None):
        """zone=(lo, hi) on the lane axis; ``allow(t_enter)`` decides whether a car that
        entered the zone at t_enter is present (road closure / reopening). ``window=(t0, t1)``
        additionally empties the zone outright while t0 <= t < t1 (timelapse: cars that were
        already inside at the closure are gone a frame later)."""
        for ob, lane, s0, v in self.cars:
            (x, y, z), h = lane.at(s0 + lane.speed * v * t)
            hidden = False
            if zone and (allow or window):
                p = y if lane.axis == "y" else x
                lo, hi = zone
                if lo <= p <= hi:
                    d = (p - lo) if lane.dir > 0 else (hi - p)
                    te = t - d / (lane.speed * v)
                    hidden = bool(allow) and not allow(te)
                    if window and window[0] <= t < window[1]:
                        hidden = True
            ob.location = (x, y, z)
            ob.rotation_euler = (0, 0, h)
            if lane.profile:
                # pitch on ramps
                dz = lane.profile(y + 1.0) - lane.profile(y - 1.0)
                ob.rotation_euler.x = math.atan2(dz, 2.0) * (1 if lane.dir > 0 else -1)
            ob.hide_render = hidden or bool(cull and cull(ob.location))

    def bake(self, f0, f1, fps=30, cull=None, zone=None, allow=None, near=None, radius=500.0, window=None):
        """Keyframe every frame in [f0-1, f1+1] so EEVEE motion blur sees motion.
        Time is global: t = frame / fps. Cars never within ``radius`` of any point in
        ``near`` (camera eye samples) are hidden and not keyed."""
        from mathutils import Vector
        active = []
        for car in self.cars:
            ob, lane, s0, v = car
            keep = True
            if near:
                keep = False
                for f in range(f0, f1 + 1, 10):
                    (x, y, z), _ = lane.at(s0 + lane.speed * v * f / fps)
                    if any((Vector((x, y, z)) - e).length < radius for e in near):
                        keep = True
                        break
            if keep:
                active.append(car)
            else:
                ob.hide_render = True
                ob.location = (0, 0, -500)
        full = self.cars
        self.cars = active
        try:
            for f in range(f0 - 1, f1 + 2):
                self.pose(f / fps, cull, zone, allow, window)
                for ob, *_ in self.cars:
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("rotation_euler", frame=f)
                    ob.keyframe_insert("hide_render", frame=f)
        finally:
            self.cars = full
