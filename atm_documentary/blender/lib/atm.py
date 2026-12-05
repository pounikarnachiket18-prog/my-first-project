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
        "screen": mat_image("ATM_ScreenUI", os.path.join(TEX, "atm_screen.png"), emit_strength=2.2, rough=0.1),
        "topper": mat_image("ATM_TopperUI", os.path.join(TEX, "atm_topper.png"), emit_strength=3.0, rough=0.2),
    }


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
    B("ATM_Shell_Fascia", (W, D + 0.03, fh), (0, -0.015, SAFE_TOP + fh / 2), m["body"], bevel=0.008)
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


def build_interior(root):
    """Internal components for the cutaway hero sequence (Phase 6)."""
    raise NotImplementedError("built in Phase 6 after the visual direction is approved")
