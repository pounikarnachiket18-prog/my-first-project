"""MAHA3ASTRA character sheet: every role gets one fixed design, reused in every shot."""
from . import chars

CAST = {
    # Neeraj, the yard owner: young Maharashtrian, saffron-mustard shirt, wavy hair, thin moustache
    "neeraj": dict(skin="c98a5e", shirt="e3a32a", collar="c98a1c", placket="c98a1c", cuff="c98a1c",
                   pants="2b2f3a", shoes="3a2a1c", hair="17120e", hair_style="wavy", stache="thin",
                   nose="long", head=(0.94, 0.95, 1.12), eye_k=1.05, outfit="shirt", sleeves="full",
                   watch=True, belt="3a2a1c", height=1.0, width=0.95, brow_w=0.9, mouth_w=1.0),
    # Driver Bhau (cash / commission / worried): stocky, sky-blue shirt, grey trousers,
    # red-checked gamchha on the shoulder, balding with side hair, thick walrus moustache
    "driver": dict(skin="a86b43", shirt="6ea6d8", collar="5a8fc0", placket="5a8fc0", pants="6b6b6b",
                   shoes="2c2016", hair="1d1712", hair_style="bald", stache="walrus", nose="broad",
                   head=(1.06, 1.0, 1.0), jaw=1.08, outfit="shirt", sleeves="half", scarf="c8323a",
                   height=0.97, width=1.12, belly=0.03, brow_w=1.25),
    # Inspector Rathod, Maharashtra Police: heavy-set, rectangular spectacles, grey temples,
    # short beard, peaked officer cap; khaki uniform
    "rathod": dict(skin="b57a50", shirt="b39a68", pocket="a88e5d", collar="a88e5d", pants="a88e5d",
                   shoes="1a1410", hair="3a3632", hair_style="short", stache="thick", beard="stubble",
                   nose="hooked", head=(1.02, 0.98, 1.05), jaw=1.05, glasses=True, outfit="uniform",
                   sleeves="full", cap="police", belt="4a3020", nameplate=True, height=1.04, width=1.12,
                   belly=0.035, brow_w=1.3, button="c9a447"),
    # constables
    "const1": dict(skin="9a6440", shirt="b39a68", pocket="a88e5d", collar="a88e5d", pants="a88e5d",
                   shoes="1a1410", hair="141010", hair_style="short", stache="thin", nose="round",
                   head=(0.98, 0.95, 1.1), outfit="uniform", sleeves="half", cap="patrol", belt="4a3020",
                   height=0.98, width=1.0, button="c9a447"),
    "const2": dict(skin="c4875a", shirt="b39a68", pocket="a88e5d", collar="a88e5d", pants="a88e5d",
                   shoes="1a1410", hair="141010", hair_style="short", stache="handlebar", nose="long",
                   head=(0.95, 0.95, 1.14), outfit="uniform", sleeves="half", cap="patrol", belt="4a3020",
                   height=1.02, width=1.0, button="c9a447"),
    # villagers (gossip)
    "elder": dict(skin="a8714a", shirt="f3f1ea", pants="f3f1ea", shoes="6a4a2a", hair="d8d6d0",
                  hair_style="bald", stache="walrus", beard="stubble", nose="long", head=(0.96, 0.95, 1.1),
                  outfit="kurta", sleeves="full", cap="topi", chappal=True, height=0.95, width=0.92,
                  brow_w=1.1),
    "villager1": dict(skin="b98053", shirt="7a2e3a", collar="68242f", pants="3a3a42", shoes="2a2016",
                      hair="161210", hair_style="curly", stache="thick", nose="round", head=(1.04, 0.96, 1.0),
                      outfit="shirt", sleeves="half", height=0.98, width=1.0),
    "villager2": dict(skin="8e5a3a", shirt="5f8a4a", collar="4c7438", pants="7a6a52", shoes="2a2016",
                      hair="161210", hair_style="short", stache=None, beard="goatee", nose="broad",
                      head=(0.92, 0.95, 1.16), outfit="shirt", sleeves="full", height=1.02, width=0.92,
                      cap="pheta", pheta="e8a01e"),
    # watchman: old, white beard, grey jacket, maroon muffler, stick
    "watchman": dict(skin="9c6844", shirt="5a6470", jacket="434a54", pants="3a3530", shoes="1a1410",
                     hair="e6e4de", hair_style="short", stache="walrus", beard="full", nose="long",
                     head=(0.97, 0.96, 1.06), outfit="jacket", sleeves="full", muffler="7a1f2a",
                     cap="skullcap", cap_col="2f3b5a", height=0.95, width=0.95, brow_w=1.2),
    # tea-stall cook: vest, red tilak, round face
    "cook": dict(skin="b07248", shirt="f2f0e8", vest="f2f0e8", pants="2f3a6a", shoes="5a3a1a",
                 hair="1a1410", hair_style="short", stache="thick", nose="round", head=(1.08, 1.0, 0.98),
                 jaw=1.1, outfit="vest", sleeves="none", tilak=True, belly=0.05, width=1.1, chappal=True,
                 scarf="2a7a5a"),
    # second driver (eating at the stall)
    "driver2": dict(skin="b27a4c", shirt="4a5e8a", collar="3c4e76", pants="5a4a3a", shoes="2a2016",
                    hair="181412", hair_style="side", stache="handlebar", nose="long",
                    head=(0.95, 0.95, 1.1), outfit="shirt", sleeves="full", height=1.0, width=1.0,
                    cap="skullcap", cap_col="c23b2a"),
    # regular at Raju's dhaba: lean truck cleaner, olive shirt with rolled sleeves, stubble, smokes
    "smoker": dict(skin="9c6440", shirt="6b7a3a", collar="5a682e", placket="5a682e", pants="3a3530",
                   shoes="2a2016", hair="141010", hair_style="spiky", stache="thin", beard="stubble",
                   nose="long", head=(0.92, 0.94, 1.12), outfit="shirt", sleeves="half", height=1.02,
                   width=0.9, brow_w=1.1),
    # labourers (hamal)
    "hamal1": dict(skin="8a5534", shirt="e8e4d8", vest="e8e4d8", pants="4a4a52", shoes="3a2a1a",
                   hair="141010", hair_style="short", stache="thick", nose="broad", outfit="vest",
                   sleeves="none", scarf="d8a020", chappal=True, width=1.05),
    "hamal2": dict(skin="9a6038", shirt="c0603a", collar="a8502e", pants="5a5040", shoes="3a2a1a",
                   hair="141010", hair_style="curly", nose="round", outfit="shirt", sleeves="half",
                   chappal=True, cap="pheta", pheta="f2f0e8"),
    "hamal3": dict(skin="7e4c30", shirt="e8e4d8", vest="e8e4d8", pants="3a4a5a", shoes="3a2a1a",
                   hair="141010", hair_style="bald", stache="walrus", beard="stubble", nose="long",
                   outfit="vest", sleeves="none", chappal=True, width=0.95),
    "hamal4": dict(skin="a86e44", shirt="3a6a8a", collar="2e5a78", pants="5a5a5a", shoes="3a2a1a",
                   hair="141010", hair_style="spiky", nose="round", outfit="shirt", sleeves="full",
                   chappal=True),
    # diesel thief
    "thief": dict(skin="7a4a30", shirt="25282e", pants="1e2024", shoes="111111", hair="0f0f0f",
                  hair_style="short", stache="thin", beard="stubble", nose="long", outfit="shirt",
                  sleeves="full", cap="hood", cap_col="1c1f24", height=0.98),
}


def make(role, name=None, loc=(0, 0, 0), face=0.0):
    return chars.build(name or role, CAST[role], loc, face)
