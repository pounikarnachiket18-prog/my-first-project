"""JUST KNOW IT ATM — same silhouette and placement as the reference floor-standing ATM
(lower safe cabinet, cash-dispenser band, tilted head unit with screen, keypad shelf,
card reader on the right, illuminated header), re-skinned in graphite + brushed
aluminium with selective red accents.

All parts are parented to the empty `ATM_Root`. Local frame: +x right, -y towards
the customer (front face at y = -D/2), z up from the floor.
Named parts used by later scenes: ATM_SafeDoorPivot, ATM_Screen, ATM_CashSlotLED,
ATM_Shell_* (outer skin for the cutaway)."""
import math
import os
import bpy
from .common import (box, cylinder, plane, empty, parent, collection, mat_basic, mat_brushed,
                     mat_painted_metal, mat_emission, mat_image, mat_glass, BRAND, TEX)

W, D = 0.72, 0.62
SAFE_TOP = 0.86
FASCIA_TOP = 1.06
HEAD_TOP = 1.84


def materials():
    return {
        "body": mat_painted_metal("ATM_Graphite", (0.032, 0.034, 0.045), rough=0.34),
        "dark": mat_painted_metal("ATM_DarkMetal", (0.012, 0.012, 0.016), rough=0.45, flake=0.05),
        "alu": mat_brushed("ATM_BrushedAlu", (0.62, 0.63, 0.65), rough=0.24),
        "alu_dark": mat_brushed("ATM_BrushedAluDark", (0.25, 0.26, 0.28), rough=0.3),
        "steel": mat_brushed("ATM_Steel", (0.7, 0.7, 0.72), rough=0.18, scale=(1, 1, 60)),
        "rubber": mat_basic("ATM_Rubber", (0.01, 0.01, 0.012), rough=0.7),
        "accent": mat_painted_metal("ATM_RedAccent", BRAND["accent"], rough=0.3),
        "led_accent": mat_emission("ATM_LED_Red", BRAND["accent"], 12.0),
        "led_w": mat_emission("ATM_LED_White", (1.0, 0.95, 0.88), 8.0),
        "red": mat_basic("Key_Red", (0.55, 0.03, 0.03), rough=0.35, coat=0.6),
        "yellow": mat_basic("Key_Yellow", (0.8, 0.5, 0.02), rough=0.35, coat=0.6),
        "green": mat_basic("Key_Green", (0.03, 0.35, 0.08), rough=0.35, coat=0.6),
        "glass": mat_glass("ATM_ScreenGlass", rough=0.03),
        "screen": screen_material(),
        "topper": mat_image("ATM_TopperUI", os.path.join(TEX, "atm_topper.png"), emit_strength=3.0, rough=0.2),
    }


ERROR_FRAME = [10 ** 6]  # set by the film script before build()


def screen_material():
    """Normal UI -> overheat error UI at ERROR_FRAME (with a short glitch flicker)."""
    m = bpy.data.materials.get("ATM_ScreenUI")
    if m:
        return m
    m = bpy.data.materials.new("ATM_ScreenUI")
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    a = nt.nodes.new("ShaderNodeTexImage")
    a.image = bpy.data.images.load(os.path.join(TEX, "atm_screen.png"), check_existing=True)
    b = nt.nodes.new("ShaderNodeTexImage")
    b.image = bpy.data.images.load(os.path.join(TEX, "atm_screen_error.png"), check_existing=True)
    for t_ in (a, b):
        t_.extension = "EXTEND"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    v = nt.nodes.new("ShaderNodeValue")
    fc = v.outputs[0].driver_add("default_value")
    E = ERROR_FRAME[0]
    # glitch: alternate for 10 frames, then hold the error screen
    fc.driver.expression = f"0 if frame < {E} else (1 if frame > {E + 10} else (int(frame) % 3 != 0))"
    nt.links.new(v.outputs[0], mix.inputs[0])
    nt.links.new(a.outputs["Color"], mix.inputs[6])
    nt.links.new(b.outputs["Color"], mix.inputs[7])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
    bs.inputs["Roughness"].default_value = 0.1
    nt.links.new(mix.outputs[2], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 2.2
    nt.links.new(bs.outputs[0], out.inputs[0])
    return m


def build(loc=(0, -0.33, 0), coll_name="ATM"):
    c = collection(coll_name)
    m = materials()
    root = empty("ATM_Root", (0, 0, 0), c)
    parts = []
    fy = -D / 2  # front plane (local)

    def B(*a, **k):
        k.setdefault("coll", c)
        o = box(*a, **k)
        parts.append(o)
        return o

    def C(*a, **k):
        k.setdefault("coll", c)
        o = cylinder(*a, **k)
        parts.append(o)
        return o

    # --- plinth + safe cabinet (shell panels so the cutaway can open them)
    B("ATM_Plinth", (W + 0.03, D + 0.02, 0.06), (0, 0, 0.03), m["dark"], bevel=0.006)
    t = 0.03
    sh = SAFE_TOP - 0.06
    B("ATM_Shell_SafeL", (t, D, sh), (-W / 2 + t / 2, 0, 0.06 + sh / 2), m["body"], bevel=0.008)
    B("ATM_Shell_SafeR", (t, D, sh), (W / 2 - t / 2, 0, 0.06 + sh / 2), m["body"], bevel=0.008)
    B("ATM_SafeBack", (W, t, sh), (0, D / 2 - t / 2, 0.06 + sh / 2), m["body"], bevel=0.004)
    B("ATM_SafeFloor", (W, D, t), (0, 0, 0.06 + t / 2), m["body"], bevel=0.004)
    B("ATM_SafeCeil", (W, D, 0.04), (0, 0, SAFE_TOP - 0.02), m["body"], bevel=0.004)
    # door frame
    B("ATM_DoorFrameT", (W, 0.03, 0.04), (0, fy + 0.015, SAFE_TOP - 0.03), m["dark"], bevel=0.004)
    B("ATM_DoorFrameB", (W, 0.03, 0.05), (0, fy + 0.015, 0.085), m["dark"], bevel=0.004)

    # hinged door (pivot on the right edge, like the reference)
    piv = empty("ATM_SafeDoorPivot", (W / 2 - 0.02, fy - 0.004, 0.46), c)
    parts.append(piv)
    door = []
    dw, dh = W - 0.06, SAFE_TOP - 0.17
    door.append(B("ATM_Door", (dw, 0.045, dh), (0, fy - 0.004, 0.46), m["body"], bevel=0.01))
    door.append(B("ATM_DoorInset", (dw - 0.1, 0.01, dh - 0.12), (0, fy - 0.03, 0.46), m["alu_dark"], bevel=0.006))
    door.append(B("ATM_DoorStripe", (dw - 0.1, 0.006, 0.012), (0, fy - 0.037, 0.46 + dh / 2 - 0.09), m["accent"], bevel=0.002))
    door.append(B("ATM_DoorHandle", (0.025, 0.04, 0.2), (-dw / 2 + 0.07, fy - 0.05, 0.5), m["steel"], bevel=0.008))
    door.append(C("ATM_LockDial", 0.045, 0.025, (-dw / 2 + 0.07, fy - 0.045, 0.33), m["steel"],
                  rot=(math.pi / 2, 0, 0), bevel=0.004))
    door.append(C("ATM_LockKnob", 0.018, 0.04, (-dw / 2 + 0.07, fy - 0.06, 0.33), m["dark"], rot=(math.pi / 2, 0, 0)))
    for i in range(3):  # hinges
        door.append(C(f"ATM_Hinge{i}", 0.012, 0.08, (dw / 2 + 0.012, fy - 0.004, 0.2 + i * 0.25), m["steel"]))
    parent(door, piv)

    # --- cash-dispenser band
    fh = FASCIA_TOP - SAFE_TOP
    # fascia split into a front plate + side skins so the cutaway can open the left side
    B("ATM_FasciaFront", (W, 0.04, fh), (0, fy - 0.01, SAFE_TOP + fh / 2), m["body"], bevel=0.008)
    B("ATM_Shell_FasciaL", (t, D + 0.03, fh), (-W / 2 + t / 2, -0.015, SAFE_TOP + fh / 2), m["body"], bevel=0.008)
    B("ATM_FasciaR", (t, D + 0.03, fh), (W / 2 - t / 2, -0.015, SAFE_TOP + fh / 2), m["body"], bevel=0.008)
    B("ATM_FasciaBack", (W, t, fh), (0, D / 2 - t / 2, SAFE_TOP + fh / 2), m["body"], bevel=0.004)
    B("ATM_CashBezel", (0.40, 0.02, 0.085), (0, fy - 0.035, SAFE_TOP + fh / 2), m["alu"], bevel=0.008)
    B("ATM_CashSlot", (0.32, 0.03, 0.03), (0, fy - 0.04, SAFE_TOP + fh / 2), m["rubber"], bevel=0.004)
    B("ATM_CashSlotLED", (0.30, 0.01, 0.006), (0, fy - 0.047, SAFE_TOP + fh / 2 - 0.022), m["led_accent"], bevel=0)
    B("ATM_FasciaLine", (W, 0.006, 0.006), (0, fy - 0.03, FASCIA_TOP - 0.004), m["accent"], bevel=0)

    # --- head unit
    hh = HEAD_TOP - FASCIA_TOP
    hz = FASCIA_TOP + hh / 2
    B("ATM_Shell_HeadL", (0.04, D + 0.06, hh), (-W / 2 + 0.02, -0.03, hz), m["alu"], bevel=0.012)
    B("ATM_Shell_HeadR", (0.04, D + 0.06, hh), (W / 2 - 0.02, -0.03, hz), m["alu"], bevel=0.012)
    B("ATM_Shell_HeadTop", (W + 0.02, D + 0.1, 0.045), (0, -0.05, HEAD_TOP), m["body"], bevel=0.01)
    B("ATM_HeadBack", (W - 0.08, 0.03, hh), (0, D / 2 - 0.015, hz), m["body"], bevel=0.004)
    # recessed fascia: lower vertical part + tilted screen panel
    tilt = math.radians(-14)
    B("ATM_ScreenPanel", (W - 0.08, 0.03, 0.46), (0, fy + 0.11, 1.5), m["body"], bevel=0.006, rot=(tilt, 0, 0))
    B("ATM_ScreenBezel", (0.50, 0.02, 0.38), (0, fy + 0.085, 1.505), m["dark"], bevel=0.01, rot=(tilt, 0, 0))
    scr = plane("ATM_Screen", (0.44, 0.33), (0, fy + 0.072, 1.505), m["screen"],
                rot=(math.pi / 2 + tilt, 0, 0), coll=c)
    parts.append(scr)
    gl = plane("ATM_ScreenGlass", (0.46, 0.35), (0, fy + 0.068, 1.505), m["glass"], rot=(math.pi / 2 + tilt, 0, 0), coll=c)
    parts.append(gl)
    # side soft keys
    for side in (-1, 1):
        for i in range(4):
            z = 1.40 + i * 0.065
            yoff = (z - 1.505) * math.tan(-tilt)
            B(f"ATM_FKey{side}_{i}", (0.03, 0.02, 0.02), (side * 0.272, fy + 0.07 + yoff, z), m["steel"],
              bevel=0.004, rot=(tilt, 0, 0))
    # lower fascia with card reader and receipt slot
    B("ATM_LowerFascia", (W - 0.08, 0.03, 0.17), (0, fy + 0.17, 1.2), m["body"], bevel=0.004)
    # card reader (right) — red light-pipe bezel
    B("ATM_CardBezel", (0.11, 0.06, 0.1), (0.22, fy + 0.13, 1.29), m["alu"], bevel=0.012)
    B("ATM_CardMouth", (0.09, 0.03, 0.04), (0.22, fy + 0.095, 1.29), m["dark"], bevel=0.01)
    B("ATM_CardSlot", (0.07, 0.03, 0.006), (0.22, fy + 0.085, 1.29), m["rubber"], bevel=0)
    B("ATM_CardLED", (0.085, 0.004, 0.006), (0.22, fy + 0.08, 1.315), m["led_accent"], bevel=0)
    # receipt (left)
    B("ATM_ReceiptBezel", (0.12, 0.03, 0.05), (-0.22, fy + 0.15, 1.29), m["alu_dark"], bevel=0.008)
    B("ATM_ReceiptSlot", (0.09, 0.03, 0.006), (-0.22, fy + 0.14, 1.29), m["rubber"], bevel=0)
    # keypad shelf (tilted towards the user)
    kt = math.radians(16)
    shelf = B("ATM_KeyShelf", (W - 0.06, 0.24, 0.035), (0, fy - 0.02, 1.13), m["alu"], bevel=0.01, rot=(kt, 0, 0))
    B("ATM_KeyShelfLip", (W - 0.06, 0.02, 0.05), (0, fy - 0.135, 1.11), m["body"], bevel=0.008)
    # keypad 3x4 + function column
    kp_c = (-0.05, fy - 0.02, 1.152)
    pitch = 0.038
    import mathutils
    rm = mathutils.Matrix.Rotation(kt, 3, "X")
    keys = []
    for r in range(4):
        for col in range(3):
            off = mathutils.Vector(((col - 1) * pitch, (r - 1.5) * pitch * 0.95, 0))
            p = mathutils.Vector(kp_c) + rm @ off
            keys.append(B(f"ATM_Key_{r}_{col}", (0.03, 0.028, 0.012), tuple(p), m["steel"], bevel=0.004, rot=(kt, 0, 0)))
    for r, mk in enumerate(["green", "yellow", "red", None]):
        if mk is None:
            continue
        off = mathutils.Vector((2.3 * pitch, (1 - r) * pitch * 0.95 + 0.018, 0))
        p = mathutils.Vector(kp_c) + rm @ off
        B(f"ATM_FuncKey_{mk}", (0.05, 0.028, 0.012), tuple(p), m[mk], bevel=0.004, rot=(kt, 0, 0))
    # privacy shield around keypad
    for side in (-1, 1):
        B(f"ATM_Privacy{side}", (0.008, 0.2, 0.07), (-0.05 + side * 0.13, fy - 0.02, 1.18), m["dark"], bevel=0.003,
          rot=(kt, 0, 0))
    # header / topper with illuminated logo
    B("ATM_TopperBox", (W + 0.02, 0.12, 0.16), (0, fy - 0.0, HEAD_TOP + 0.1), m["body"], bevel=0.01)
    tp = plane("ATM_TopperFace", (0.70, 0.15), (0, fy - 0.061, HEAD_TOP + 0.1), m["topper"], rot=(math.pi / 2, 0, 0), coll=c)
    parts.append(tp)
    # camera + speaker
    C("ATM_Camera", 0.01, 0.01, (0, fy + 0.07, 1.735), m["glass"], rot=(math.pi / 2, 0, 0))
    B("ATM_CamHousing", (0.06, 0.02, 0.03), (0, fy + 0.08, 1.735), m["dark"], bevel=0.006)
    # under-hood light (soft wash onto keypad — premium touch)
    B("ATM_HoodLED", (W - 0.12, 0.01, 0.006), (0, fy - 0.03, HEAD_TOP - 0.03), m["led_w"], bevel=0)
    # red edge accents on the safe corners (subtle)
    for side in (-1, 1):
        B(f"ATM_EdgeAccent{side}", (0.006, 0.006, sh - 0.1), (side * (W / 2 + 0.001), fy + 0.02, 0.06 + sh / 2),
          m["accent"], bevel=0)

    parent([p for p in parts if p.parent is None], root)
    root.location = loc
    return root


HEAT_EXPR = ["0"]  # driver expression (uses `frame`) for the internal heat glow, set by the film script


def _heat_mat(name, base, glow, gain=1.0):
    """Painted part that glows hot (emission colour `glow`) as HEAT_EXPR rises."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Emission Color"].default_value = (*glow, 1)
    fc = b.inputs["Emission Strength"].driver_add("default_value")
    fc.driver.expression = f"({HEAT_EXPR[0]}) * {gain}"
    return m


def build_interior(root, coll_name="ATM_Interior"):
    """Internals for the cutaway, matching the reference layout: receipt printer + paper roll,
    control boards, card-reader module and PC/power supply in the head; note transport with
    rollers in the dispenser band; four note cassettes + a lock box in the safe."""
    c = collection(coll_name)
    m = materials()
    pcb = _heat_mat("PCB_Green", (0.02, 0.16, 0.06), (1.0, 0.25, 0.05), gain=0.25)
    chip = _heat_mat("Chip_Black", (0.015, 0.015, 0.02), (1.0, 0.35, 0.08), gain=1.0)
    psu = _heat_mat("PSU_Grey", (0.18, 0.19, 0.2), (0.9, 0.18, 0.04), gain=0.12)
    paper = mat_basic("Paper", (0.85, 0.84, 0.8), rough=0.7)
    note = mat_basic("Notes", (0.36, 0.42, 0.3), rough=0.65)
    note2 = mat_basic("Notes_Pink", (0.55, 0.3, 0.38), rough=0.65)
    cass = mat_painted_metal("Cassette", (0.09, 0.095, 0.1), rough=0.4)
    cable = mat_basic("Cable", (0.01, 0.01, 0.01), rough=0.5)
    parts = []

    def B(*a, **k):
        k.setdefault("coll", c)
        o = box(*a, **k)
        parts.append(o)
        return o

    def Cy(*a, **k):
        k.setdefault("coll", c)
        o = cylinder(*a, **k)
        parts.append(o)
        return o

    x0 = -W / 2 + 0.05
    # ---- safe: 4 cassettes with notes (stacked), lock box on the right
    for i in range(4):
        z = 0.14 + i * 0.165
        B(f"Int_Cassette{i}", (0.44, 0.50, 0.13), (-0.08, 0.0, z), cass, bevel=0.008)
        B(f"Int_CassLabel{i}", (0.004, 0.2, 0.05), (-0.302, -0.05, z + 0.02), m["accent"], bevel=0.0)
        B(f"Int_Notes{i}", (0.40, 0.16, 0.06), (-0.08, -0.12 + 0.03 * (i % 2), z + 0.08),
          note if i % 2 == 0 else note2, bevel=0.004)
        Cy(f"Int_CassHandle{i}", 0.008, 0.2, (-0.08, -0.26, z), m["steel"], rot=(0, math.pi / 2, 0))
    B("Int_LockBox", (0.17, 0.3, 0.22), (0.24, -0.05, 0.22), m["alu_dark"], bevel=0.01)
    Cy("Int_LockDial", 0.035, 0.02, (0.24, -0.205, 0.24), m["steel"], rot=(math.pi / 2, 0, 0))
    B("Int_RejectBin", (0.17, 0.3, 0.3), (0.24, -0.05, 0.62), cass, bevel=0.008)
    # ---- dispenser band: belt + rollers + notes in transit
    B("Int_DispFrame", (0.6, 0.48, 0.02), (0, 0.0, SAFE_TOP + 0.03), m["alu_dark"], bevel=0.003)
    for i in range(7):
        Cy(f"Int_Roller{i}", 0.018, 0.5, (0.0, -0.24 + i * 0.075, SAFE_TOP + 0.1), m["rubber"], rot=(0, math.pi / 2, 0))
        Cy(f"Int_Axle{i}", 0.006, 0.6, (0.0, -0.24 + i * 0.075, SAFE_TOP + 0.1), m["steel"], rot=(0, math.pi / 2, 0))
    for i in range(3):
        B(f"Int_TransitNote{i}", (0.15, 0.07, 0.002), (0.02 * (i - 1), -0.18 + i * 0.15, SAFE_TOP + 0.121),
          note, bevel=0.0, rot=(math.radians(4 * (i - 1)), 0, 0))
    B("Int_Belt", (0.42, 0.5, 0.004), (0, -0.02, SAFE_TOP + 0.078), m["rubber"], bevel=0.0)
    # ---- head: PC / power supply (low, back), boards, card reader, printer
    hp = B("Int_PSU", (0.26, 0.24, 0.16), (-0.15, 0.12, FASCIA_TOP + 0.1), psu, bevel=0.01)
    for i in range(6):
        B(f"Int_PSUFin{i}", (0.004, 0.2, 0.12), (-0.278, 0.12 - 0.0 + 0.0, FASCIA_TOP + 0.1), m["dark"], bevel=0.0,
          rot=(0, 0, 0)) if i == 0 else None
    Cy("Int_Fan", 0.055, 0.01, (-0.281, 0.12, FASCIA_TOP + 0.1), m["dark"], rot=(0, math.pi / 2, 0))
    B("Int_PC", (0.2, 0.26, 0.2), (0.15, 0.13, FASCIA_TOP + 0.12), m["alu_dark"], bevel=0.01)
    # control boards on the back wall + one on the left frame
    for i, (z, w_) in enumerate([(1.42, 0.3), (1.6, 0.26)]):
        B(f"Int_PCB{i}", (w_, 0.012, 0.15), (-0.05, D / 2 - 0.06, z), pcb, bevel=0.002)
        for j in range(5):
            B(f"Int_Chip{i}_{j}", (0.03, 0.01, 0.03), (-0.05 - w_ / 2 + 0.04 + j * (w_ - 0.08) / 4, D / 2 - 0.07,
                                                      z + (0.03 if j % 2 else -0.03)), chip, bevel=0.002)
    B("Int_PCBSide", (0.012, 0.3, 0.2), (-W / 2 + 0.09, 0.05, 1.5), pcb, bevel=0.002)
    for j in range(4):
        B(f"Int_ChipS{j}", (0.01, 0.04, 0.035), (-W / 2 + 0.1, -0.05 + j * 0.07, 1.5 + (0.04 if j % 2 else -0.04)),
          chip, bevel=0.002)
    # card reader module behind the bezel
    B("Int_CardReader", (0.13, 0.22, 0.08), (0.22, -0.12, 1.29), m["alu_dark"], bevel=0.008)
    B("Int_CardReaderPCB", (0.12, 0.18, 0.01), (0.22, -0.12, 1.34), pcb, bevel=0.002)
    # receipt printer with paper roll (top left, like the reference)
    B("Int_Printer", (0.2, 0.2, 0.12), (-0.16, -0.08, 1.30), m["dark"], bevel=0.01)
    Cy("Int_PaperRoll", 0.075, 0.12, (-0.16, 0.08, 1.70), paper, rot=(0, math.pi / 2, 0))
    Cy("Int_RollCore", 0.02, 0.13, (-0.16, 0.08, 1.70), m["dark"], rot=(0, math.pi / 2, 0))
    B("Int_RollBracket", (0.14, 0.02, 0.2), (-0.16, 0.16, 1.66), m["alu_dark"], bevel=0.004)
    B("Int_PaperFeed", (0.1, 0.002, 0.3), (-0.16, 0.0, 1.5), paper, bevel=0.0, rot=(math.radians(25), 0, 0))
    # cable loom
    for i in range(3):
        Cy(f"Int_Cable{i}", 0.008, 0.6, (0.02 + i * 0.03, D / 2 - 0.09, 1.35), cable)
    parts = [p for p in parts if p is not None]
    # parent to the ATM root (interior authored in ATM-local coordinates, root currently at loc)
    loc = root.location.copy()
    for p in parts:
        p.location = p.location + loc
    parent(parts, root)
    return c
