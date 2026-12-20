# Character bible: every shot builds people from these parameters, so faces,
# proportions and clothing stay identical across the film.
# Units: height in metres. Face params are multipliers around 1.0.
# Skin tones are linear RGB. Only Night, Adul and Coach Ek are named on screen
# (as in public reporting); the other boys are B01..B12 and never named.

SKIN = {   # linear RGB, warm Southeast Asian range
    "s1": (0.300, 0.160, 0.085), "s2": (0.250, 0.130, 0.066), "s3": (0.340, 0.190, 0.104),
    "s4": (0.205, 0.104, 0.055), "s5": (0.320, 0.176, 0.096), "s6": (0.385, 0.222, 0.124),
    "pale": (0.560, 0.345, 0.245),
}
HAIR = {"black": (0.006, 0.005, 0.0045), "dkbrown": (0.02, 0.011, 0.007), "grey": (0.30, 0.29, 0.28)}

# Team kit (Wild Boars, interpreted): deep maroon jersey, gold trim, white numbers, black shorts.
KIT = dict(shirt=(0.11, 0.012, 0.016), trim=(0.80, 0.55, 0.12), number=(0.9, 0.9, 0.88),
           shorts=(0.02, 0.02, 0.025), socks=(0.11, 0.012, 0.016))

def boy(id, num, height, build, skin, hair, hairc, face, shoes, nickname=None):
    return dict(id=id, kind="boy", num=num, height=height, build=build, skin=skin, hair=hair,
                hair_color=hairc, face=face, shoes=shoes, nickname=nickname)

# face = (head_w, jaw, chin, nose, eye_gap, eye_size, brow, ear, lip_w, cheek)
BOYS = [
  boy("B01", 2,  1.38, 0.95, "s1", "crop",   "black",  (1.00, 1.00, 1.00, 0.95, 1.00, 1.05, 1.0, 1.0, 0.95, 1.05), (0.9, 0.9, 0.9)),
  boy("B02", 4,  1.47, 1.00, "s2", "fringe", "black",  (0.96, 0.92, 1.05, 1.05, 1.04, 1.00, 1.1, 1.05, 1.00, 0.95), (0.1, 0.3, 0.8)),
  boy("B03", 5,  1.52, 1.05, "s3", "spiky",  "black",  (1.04, 1.06, 0.98, 1.00, 0.97, 0.95, 1.2, 0.95, 1.05, 1.10), (0.95, 0.2, 0.1)),
  boy("B04", 6,  1.41, 0.92, "s4", "buzz",   "black",  (0.98, 0.96, 1.02, 1.10, 1.02, 1.08, 0.9, 1.10, 0.92, 1.00), (0.1, 0.1, 0.1)),
  boy("B05", 7,  1.62, 1.02, "s5", "side",   "black",  (0.97, 1.02, 1.08, 1.05, 1.00, 0.95, 1.1, 1.00, 1.00, 0.92), (0.95, 0.95, 0.95), "नाइट"),   # Night, 16 today
  boy("B06", 8,  1.36, 0.95, "s6", "fringe", "dkbrown",(1.03, 0.94, 0.95, 0.90, 1.05, 1.10, 0.9, 1.00, 0.90, 1.08), (0.9, 0.6, 0.1)),
  boy("B07", 9,  1.50, 1.08, "s2", "crop",   "black",  (1.06, 1.08, 1.00, 1.08, 0.98, 0.96, 1.25,1.05, 1.08, 1.12), (0.2, 0.6, 0.2)),
  boy("B08", 11, 1.55, 0.94, "s3", "side",   "black",  (0.95, 0.95, 1.06, 1.00, 1.02, 1.04, 1.0, 0.98, 1.00, 0.95), (0.85, 0.85, 0.9), "अदुल"),  # Adul, 14
  boy("B09", 13, 1.44, 1.00, "s1", "spiky",  "dkbrown",(1.00, 1.00, 0.96, 0.98, 1.06, 1.02, 1.05,1.10, 0.96, 1.00), (0.6, 0.1, 0.6)),
  boy("B10", 16, 1.58, 1.04, "s4", "crop",   "black",  (0.98, 1.04, 1.04, 1.12, 0.96, 0.94, 1.15,1.00, 1.04, 0.98), (0.95, 0.8, 0.1)),
  boy("B11", 17, 1.33, 0.90, "s5", "fringe", "black",  (1.02, 0.90, 0.94, 0.92, 1.04, 1.12, 0.85,0.95, 0.88, 1.10), (0.1, 0.7, 0.8)),
  boy("B12", 18, 1.49, 0.98, "s6", "buzz",   "black",  (0.99, 0.98, 1.00, 1.02, 1.00, 1.00, 1.0, 1.04, 0.98, 1.02), (0.5, 0.5, 0.5)),
]

COACH = dict(id="EK", kind="coach", num=None, height=1.68, build=0.95, skin="s2", hair="crop", hair_color="black",
             face=(0.95, 1.05, 1.08, 1.02, 1.00, 0.92, 1.05, 1.0, 1.0, 0.90), shoes=(0.15, 0.15, 0.15),
             jacket=(0.07, 0.08, 0.09), nickname="कोच एक")

ADULTS = {
  "HARRIS": dict(id="HARRIS", kind="adult", height=1.80, build=1.05, skin="pale", hair="bald", hair_color="grey",
                 face=(1.02, 1.10, 1.06, 1.10, 0.98, 0.88, 1.0, 1.05, 1.0, 0.95), beard="grey",
                 outfit=dict(top=(0.16, 0.19, 0.13), legs=(0.08, 0.08, 0.09))),
  "DIVER": dict(id="DIVER", kind="diver", height=1.80, build=1.05, skin="pale", hair="crop", hair_color="dkbrown",
                face=(1.00, 1.05, 1.02, 1.05, 1.00, 0.9, 1.0, 1.0, 1.0, 0.95), helmet=(0.85, 0.85, 0.82)),
  "SEAL": dict(id="SEAL", kind="diver", height=1.74, build=1.08, skin="s2", hair="buzz", hair_color="black",
               face=(1.02, 1.08, 1.00, 1.02, 1.00, 0.9, 1.1, 1.0, 1.0, 0.95), helmet=(0.08, 0.08, 0.08)),
  "SAMAN": dict(id="SAMAN", kind="diver", height=1.72, build=1.05, skin="s3", hair="buzz", hair_color="black",
                face=(1.0, 1.05, 1.0, 1.0, 1.0, 0.9, 1.0, 1.0, 1.0, 1.0), helmet=(0.15, 0.22, 0.15)),
}
