"""Flooded passage for the dive shots (S22, S27, S37, S40, S45, S48). Path runs +Y; water fills everything.
murk 0..1: 0 = the clearer green-brown of the deeper sumps, 1 = zero-visibility silt."""
import math, random
from lib import core, cave, materials as M, human
import bpy
from mathutils import Vector

PATH = [(0, -6, -1.0), (0.4, 2, -1.1), (-0.3, 9, -1.4), (0.5, 16, -1.2), (-0.2, 23, -1.5), (0.3, 32, -1.6)]

def build(path=PATH, radius=1.5, radius_fn=None, murk=0.3, seed=71, stal=30, line=True, particles=1400, span=(0, 30)):
    core.set_world_color((0.0, 0.006, 0.004), 1.0)
    tun = cave.tunnel(path, radius=radius, width=1.2, height=0.85, radius_fn=radius_fn, floor=0.7, seed=seed, rough=1.3,
                      stalactites=stal, wall_mat=M.limestone((0.3, 0.28, 0.22), wet=0.3, scale=0.9, name='FloodRock', rough_add=0.35),
                      floor_mat=M.mud((0.12, 0.09, 0.05), wet=0.35), name="Flooded")
    for i in range(8):
        r = random.Random(seed + i); y = r.uniform(span[0], span[1]); x = r.choice([-1, 1]) * r.uniform(0.8, 1.2)
        cave.rock((x, y, -2.0 + r.uniform(-0.1, 0.3)), size=r.uniform(0.3, 0.6), seed=seed + 20 + i, squash=0.7)
    cy = (span[0] + span[1]) / 2; ln = span[1] - span[0] + 16
    vol = cave.water_volume(2.0, size=(9, ln, 9), center=(0, cy), kind="clear", name="FloodWater")
    nt = vol.data.materials[0].node_tree
    for n in nt.nodes:
        if n.type == 'VOLUME_ABSORPTION':
            n.inputs['Color'].default_value = (0.6, 0.55, 0.3, 1); n.inputs['Density'].default_value = 0.12 + 0.35 * murk
        if n.type == 'PRINCIPLED_VOLUME':
            n.inputs['Color'].default_value = (0.55, 0.48, 0.3, 1); n.inputs['Density'].default_value = 0.02 + 0.22 * murk
    pc = (0.62, 0.55, 0.4)
    cave.particles((0, cy, -1.1), (2.4, ln / 2 - 4, 1.6), count=int(particles * (1 + murk)), seed=seed, radius=(0.0015, 0.006),
                   color=pc, drift=(0.0, -0.02, 0.004), glow=0.012)
    gl = None
    if line:
        pts = [Vector(p) + Vector((0.55, 0, 0.35 - 0.05 * k)) for k, p in enumerate(path)]
        gl = cave.guideline([tuple(p) for p in pts], radius=0.004)
    sc = bpy.context.scene; sc.eevee.volumetric_end = 25
    return tun, vol, gl

def silt_glow(cam, strength=0.35, color=(0.75, 0.62, 0.42), dist=0.9, size=1.6):
    """Camera-locked soft disc of lamp light thrown back by suspended silt (zero-visibility look)."""
    bpy.ops.mesh.primitive_plane_add(size=2); p = bpy.context.object; p.name = "SiltGlow"
    p.parent = cam; p.location = (0, 0, -dist); p.scale = (size, size, 1)
    m = bpy.data.materials.new("SiltGlowMat"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
    nt.links.new(gr.outputs['Fac'], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = strength
    nt.links.new(pw.outputs[0], mul.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0], out.inputs[0])
    p.data.materials.append(m)
    try: p.visible_shadow = False
    except Exception: pass
    return p

def ambience(cam, energy=90, color=(0.55, 0.6, 0.42)):
    """A faint wash that travels with the camera: stands in for scattered lamp light so walls never go fully black."""
    a = core.light('POINT', (0, 0, 0), energy, color=color, size=1.2, name="UWAmb"); a.parent = cam; a.location = (0, 0.4, -0.6)
    return a

def bubbles(src, t0, t1, rate=6, rise=0.6, seed=1, size=(0.008, 0.025), name="Bub"):
    """Exhaled bubble bursts from src (object or point) rising and wobbling."""
    F = core.secs; rnd = random.Random(seed)
    mat = M.plain((0.85, 0.92, 0.95), rough=0.02, transmission=0.9, alpha=0.4, coat=1.0, name="Bubble")
    out = []; t = t0; k = 0
    while t < t1:
        for j in range(rnd.randint(4, 9)):
            r = rnd.uniform(*size)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=r)
            b = bpy.context.object; b.name = f"{name}{k}_{j}"; b.data.materials.append(mat)
            if isinstance(src, bpy.types.Object):
                b.parent = src; b.location = (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0)
            else: b.location = Vector(src) + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0))
            p0 = b.location.copy(); dt = rnd.uniform(0, 0.25)
            b.scale = (0.01,) * 3; b.keyframe_insert("scale", frame=F(t + dt - 0.01))
            b.scale = (1,) * 3; b.keyframe_insert("scale", frame=F(t + dt))
            b.location = p0; b.keyframe_insert("location", frame=F(t + dt))
            life = rnd.uniform(1.2, 2.0)
            b.location = p0 + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rise * life * rnd.uniform(0.8, 1.2)))
            b.keyframe_insert("location", frame=F(t + dt + life))
            b.scale = (0.01,) * 3; b.keyframe_insert("scale", frame=F(t + dt + life + 0.01))
            out.append(b)
        k += 1; t += 1.0 / rate * rnd.uniform(0.7, 1.3) * 6
    return out


def rescue_boy(bid="B06", pale=0.25):
    """A boy dressed for the dive out: wetsuit, one cylinder, full-face mask (no helmet or lamps)."""
    from lib import world as W
    from mathutils import Matrix
    c = human.cast([bid], pale=pale, outfit_override="wetsuit")[bid]
    for o in list(c.col.all_objects):
        n = o.name
        if n.endswith("_helmet") or "_lamp" in n or n.endswith("_mask") or n.endswith("_tank1"):
            o.hide_render = True; o.hide_viewport = True
    mk = W.full_face_mask(name=c.name + "_FFM")
    rx, ry, rz = c.head_r; s = rx / 0.085 * 1.05
    c._attach(mk, "head", Matrix.Translation(c.head_center + Vector((0, -ry * 0.62, -0.08 * rz))) @ Matrix.Diagonal((s, s, s, 1)))
    c.ffm = mk
    return c


def finish():
    """Call last: spot lights inside the water volume make blocky froxel artefacts in EEVEE. The fake beam meshes carry
    the visible shafts instead, so spots skip the volume; soft point/area fill keeps a little scatter."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.data.volume_factor = 0.0 if o.data.type == 'SPOT' else 0.5
