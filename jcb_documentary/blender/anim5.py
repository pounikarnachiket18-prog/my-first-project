"""v5 timeline = the v1 reference timeline (same control inputs + machine motion), with
reference-matched cameras and the reference's colour reveal: each control starts dark grey and
turns its teaching colour the moment it is introduced, then stays coloured."""
from anim import *          # noqa
import anim
from mathutils import Vector as V

DURATION = 105.93
FRAMES = int(round(DURATION * FPS))

REVEAL = {'hl_lock': 3.45, 'hl_ljoy': 5.3, 'hl_travel': 8.4, 'hl_footrest': 13.35,
          'hl_rjoy': 18.35, 'hl_throttle': 19.85, 'hl_start': 21.3}
GLOW = {'yellow_boom': [(22.5, 23.4)], 'yellow_arm': [(23.4, 25.0)]}
HL = dict(REVEAL); HL.update(GLOW)


def highlight(name, t):
    if name in REVEAL:
        return ss((t - REVEAL[name]) / 0.12)
    return max([pulse(t, a, b, 0.2) for a, b in GLOW.get(name, [])] + [0.0])


from shots5 import SHOTS    # noqa

anim.HL = HL
anim.highlight = highlight
anim.SHOTS = SHOTS
