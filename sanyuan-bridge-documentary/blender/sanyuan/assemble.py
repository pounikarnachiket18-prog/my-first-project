"""Assemble the master scene used by every shot (single source of truth)."""
import bpy
import random
from . import geo, city, vehicles, machinery, lighting


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build(seed=7):
    reset()
    scene = bpy.context.scene
    lighting.setup_render(scene)
    # vehicles first (parked cars need the sources)
    from .materials import palette
    M = palette()
    lib = geo.collection("Library")
    srcs = vehicles.build_sources(M, lib)
    env = city.build_master(seed, car_srcs=[srcs["sedan"], srcs["suv"], srcs["hatch"]])
    M = env.pop("M")
    from . import branding
    branding.build(M)
    rng = random.Random(seed + 1)
    tc = geo.collection("Traffic")
    traffic = dict(
        ring=vehicles.Traffic(vehicles.ring_lanes(), srcs, tc, rng, gap=(10, 30), name="RingCar"),
        cross=vehicles.Traffic(vehicles.cross_lanes(), srcs, tc, rng, gap=(14, 40), name="CrossCar"),
        front=vehicles.Traffic(vehicles.frontage_lanes(), srcs, tc, rng, gap=(18, 50), name="FrontCar"),
    )
    return dict(scene=scene, M=M, srcs=srcs, traffic=traffic, **env)
