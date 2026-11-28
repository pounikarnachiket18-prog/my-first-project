"""Score + sound design + final mix for the 90 s Indian-context reel (procedural; no samples, no copyrighted music).

Inputs : public/earth90/audio/narration.wav   (EARTH_VARIANT=90 python3 earth/tools/build_narration.py)
Outputs: public/earth90/audio/music.wav, sfx.wav, final_mix.wav  (48 kHz stereo, exactly 90.000 s, -14 LUFS)
Event times (s) mirror src/earth90/timeline.ts (frame / 30). Reuses the sound library of build_audio.py.
Run from video/:  python3 earth/tools/build_audio_90.py
"""
import os, sys, json, subprocess
import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_audio as A  # noqa: E402  (primitives: noise, filters, impacts, wind, pads ...)

A.DUR = 90.0
A.N = int(A.SR * A.DUR)
SR, N = A.SR, A.N
ROOT = A.ROOT
AUD = os.path.join(ROOT, "public", "earth90", "audio")
from build_audio import (Track, noise, bp, lp, hp, sweep_lp, env_ad, verb, IR_BIG, IR_SMALL, db, sub_boom, crack, impact,  # noqa: E402
                         whoosh, riser, grind_stop, wind, rumble, debris_clatter, glass, wave_crash, thunder, tick, shimmer,
                         crackle, heartbeat, note, hz, pad, envelope_follow, t_axis)

F = lambda fr: fr / 30.0
B = dict(freeze=F(81), title=F(108), delhi=F(150), sansad=F(282), dl3=F(360), count0=F(448), delhiLock=F(476), b2=F(504),
         eqLock=F(529), c1=F(594), stop=F(627), slow_end=F(689), realtime=F(709), c3=F(739), storm=F(832), wall=F(927),
         d1=F(1065), d2=F(1131), d3=F(1187), hit=F(1229), calm=F(1305), e2=F(1398), strike=F(1433), year=F(1460),
         f1=F(1578), day=F(1606), night=F(1670), hot=F(1683), cold=F(1743), dheat=F(1791), dnight=F(1887),
         end=F(2058), g2=F(2135), dl8=F(2238), card=F(2520), cardHit=F(2528), final=F(2655), black=F(2685))


def tanpura(d, root=50, vol=1.0):
    """Indian drone: Pa-Sa-Sa-Sa plucked cycle (A, D, D, low D) with a buzzing (jawari-like) bright attack."""
    out = np.zeros(int(d * SR))
    seq = [root + 7 - 12, root, root, root - 12]
    period = 2.4
    k = 0
    while k * period / 4 < d:
        m = seq[k % 4]
        nd = min(period * 1.6, d - k * period / 4)
        t = t_axis(nd)
        f0 = hz(m)
        x = sum((0.9 ** h) * np.sin(2 * np.pi * f0 * h * t + h) for h in range(1, 14))
        buzz = 1 + 0.6 * np.exp(-t / 0.25) * np.sin(2 * np.pi * 2.2 * f0 * t)
        x = x * buzz * np.minimum(1, t / 0.01) * np.exp(-t / 1.6)
        s = int(k * period / 4 * SR)
        out[s:s + len(x)] += x[: len(out) - s] * 0.12
        k += 1
    return verb(lp(out, 3500), IR_BIG, 0.45) * vol


def build_music():
    m = Track()
    m.add(verb(pad([38, 45, 50], 5.5, 500), IR_BIG, 0.5), 0.0, 0.5, width=1)                  # space drone
    # Delhi morning: tanpura drone + light pulse that builds into the speed reveal
    m.add(tanpura(B["c1"] - B["delhi"] + 0.5), B["delhi"], 0.55, width=1)
    m.add(verb(pad([50, 57, 62], B["dl3"] - B["delhi"], 1200), IR_BIG, 0.5), B["delhi"], 0.25, width=1)
    bpm, seq = 100, [38, 38, 50, 38, 41, 38, 48, 38]
    e8 = 60 / bpm / 2
    t0, k = B["dl3"], 0
    while t0 + k * e8 < B["c1"]:
        tt = t0 + k * e8
        prog = (tt - t0) / (B["c1"] - t0)
        m.add(note(hz(seq[k % 8]), e8 * 0.9, "saw", 400 + 1800 * prog, a=0.005, r=0.08), tt, 0.35 + 0.25 * prog, pan=0.25 * np.sin(k), width=0.5)
        k += 1
    m.add(verb(pad([50, 53, 57], B["c1"] - B["dl3"], 900), IR_BIG, 0.4), B["dl3"], 0.35, width=1)
    m.add(pad([50, 57, 62], 1.2, 1200), B["c1"], 0.25, width=1)
    # the stop: dread drone, rising strings
    m.add(verb(pad([26, 38, 39], 6.8, 300), IR_BIG, 0.6), B["stop"] + 0.1, 0.7, width=1)
    m.add(verb(pad([50, 53, 56, 62], 3.6, 1600), IR_BIG, 0.5), B["c3"] - 0.6, 0.45, width=1)
    # storm: Delhi gale + Marine Drive: driving low drums + dissonant pad
    tk = B["storm"]
    while tk < B["calm"] - 0.6:
        m.add(sub_boom(0.6, 90, 45, 0.15) * 0.9 + lp(noise(0.6, "brown"), 300) * env_ad(0.6, 0.002, 0.08) * 0.5, tk, 0.55, width=0.3)
        tk += 60 / 110 * (1 if (tk - B["storm"]) % 2 < 1.6 else 0.5)
    m.add(verb(pad([38, 39, 45, 51], B["calm"] - B["storm"], 1100), IR_BIG, 0.5), B["storm"], 0.45, width=1)
    # calm, reflective
    m.add(verb(pad([53, 57, 60, 64], 4.5, 1400), IR_BIG, 0.6), B["calm"], 0.45, width=1)
    m.add(verb(pad([50, 57, 60, 65], 4.5, 1600), IR_BIG, 0.6), B["calm"] + 4.3, 0.45, width=1)
    for i, mm in enumerate([72, 69, 67, 69, 72, 74, 72, 67]):
        m.add(verb(note(hz(mm), 1.2, "sine", 6000, 0.005, 1.0), IR_BIG, 0.6), B["e2"] + i * 0.75, 0.12, pan=0.4 * np.sin(i))
    # twist + Delhi extremes: tension pulse, heartbeat
    m.add(verb(pad([38, 44, 50], B["dnight"] - B["f1"], 700), IR_BIG, 0.5), B["f1"], 0.5, width=1)
    m.add(heartbeat(B["dnight"] - B["f1"] - 0.5, 72), B["f1"] + 0.3, 0.35)
    m.add(verb(pad([26, 33, 38], B["end"] - B["dnight"] + 0.5, 350), IR_BIG, 0.6), B["dnight"], 0.55, width=1)   # the long night
    for i, mm in enumerate([74, 69, 65, 62]):
        m.add(verb(note(hz(mm), 2.0, "sine", 5000, 0.005, 1.6), IR_BIG, 0.7), B["dnight"] + 0.6 + i * 1.2, 0.1, pan=0.3 * np.sin(i))
    # sunrise: D major lift that grows through the India Gate sunrise
    m.add(verb(pad([50, 54, 57, 62, 66], B["dl8"] - B["end"] + 0.4, 2200), IR_BIG, 0.6), B["end"] - 0.2, 0.5, width=1)
    m.add(tanpura(B["card"] - B["dl8"] + 1.0, root=50), B["dl8"], 0.45, width=1)
    m.add(verb(pad([43, 50, 55, 59, 62], 5.0, 1800), IR_BIG, 0.5), B["dl8"], 0.45, width=1)
    m.add(verb(pad([50, 54, 57, 62, 69], 5.0, 2600), IR_BIG, 0.55), B["dl8"] + 4.7, 0.55, width=1)
    # end card
    m.add(verb(pad([38, 45, 50, 57], B["black"] - B["card"], 900), IR_BIG, 0.6), B["card"], 0.45, width=1)
    return m


def build_sfx():
    s = Track()
    s.add(lp(noise(5.5, "brown"), 120) * 0.6 + bp(noise(5.5, "pink"), 2000, 6000) * 0.05, 0, 0.5, width=1)
    s.add(riser(2.5), B["freeze"] - 2.5, 0.55, width=1)
    s.add(impact(5.0, 1.4, 4500), B["freeze"], 1.0, width=1)
    s.add(grind_stop(1.3), B["freeze"] - 0.02, 0.5, width=0.6)
    s.add(whoosh(0.7, 300, 6000, 0.7), B["title"] - 0.5, 0.4, pan=-0.3, width=0.6)
    s.add(impact(2.5, 0.5, 8000), B["title"], 0.35)
    # dive from orbit into Delhi; morning city air, birds-like chirps (sine blips), distant traffic
    s.add(whoosh(1.0, 200, 5000, 0.7), B["delhi"] - 0.7, 0.55, width=1)
    amb = B["c1"] - B["delhi"]
    s.add(lp(noise(amb, "pink"), 1500) * 0.4 + bp(noise(amb), 80, 220) * 0.4, B["delhi"], 0.28, width=1)
    rng = np.random.default_rng(5)
    for k in range(18):
        tt = B["delhi"] + rng.uniform(0.2, B["dl3"] - B["delhi"])
        tt2 = t_axis(0.09)
        chirp = np.sin(2 * np.pi * np.cumsum(3200 + 1400 * tt2 / 0.09) / SR) * np.exp(-tt2 / 0.03)
        s.add(verb(chirp, IR_SMALL, 0.4), tt, 0.04, pan=rng.uniform(-0.7, 0.7))
    for at in (B["sansad"], B["dl3"]):
        s.add(whoosh(0.6, 400, 8000, 0.5), at - 0.3, 0.45, width=1)
    # counter ticks to New Delhi's 1,470, lock; step to the equator's 1,670, lock
    tt = B["count0"]
    while tt < B["delhiLock"]:
        p = (tt - B["count0"]) / (B["delhiLock"] - B["count0"])
        s.add(tick(1800 + 1400 * p), tt, 0.25 + 0.2 * p, pan=0.2)
        tt += 0.07 * (1 - 0.6 * p)
    s.add(impact(2.0, 0.4, 9000), B["delhiLock"], 0.45)
    s.add(whoosh(0.8, 200, 5000), B["b2"] - 0.4, 0.45, width=1)
    s.add(shimmer(2.0, 1320), B["b2"] + 0.2, 0.18, width=1)
    s.add(impact(2.0, 0.45, 9000), B["eqLock"], 0.5)
    # Mumbai: ordinary traffic, then THE STOP
    s.add(whoosh(0.5, 500, 9000, 0.5), B["c1"] - 0.25, 0.5, width=1)
    s.add(lp(noise(B["stop"] - B["c1"] + 0.3, "pink"), 1800) * 0.5, B["c1"], 0.35, width=1)
    s.add(impact(6.0, 1.8, 3500), B["stop"], 1.15, width=1)
    s.add(glass(1.6), B["stop"] + 0.02, 0.45, width=1)
    s.add(debris_clatter(1.5, 60), B["stop"], 0.35, width=1)
    slow = B["realtime"] - B["stop"]
    s.add(sweep_lp(noise(slow, "brown"), 150, 900) * np.linspace(0.5, 1, int(slow * SR)), B["stop"] + 0.1, 0.55, width=1)
    s.add(riser(B["realtime"] - B["slow_end"], 150, 3000), B["slow_end"], 0.6, width=1)
    blast = B["storm"] - B["realtime"] + 0.6
    s.add(wind(blast, 120, 1800, 0.3, 0.5), B["realtime"], 0.75, width=1)
    s.add(debris_clatter(blast, 30), B["realtime"], 0.35, width=1)
    s.add(rumble(blast, 70), B["realtime"], 0.6)
    s.add(whoosh(0.5, 400, 8000), B["c3"] - 0.25, 0.4, pan=0.4)
    # Delhi in the gale: vehicles tumbling past India Gate, then the dust wall over Sansad Bhavan
    s.add(whoosh(0.6, 300, 8000, 0.6), B["storm"] - 0.3, 0.55, width=1)
    g = B["wall"] - B["storm"]
    s.add(wind(g + 0.4, 150, 2500, 0.4, 0.6), B["storm"], 0.7, width=1)
    s.add(debris_clatter(g, 45), B["storm"], 0.45, width=1)
    for k, tt in enumerate([B["storm"] + 0.3, B["storm"] + 1.1, B["storm"] + 2.0]):
        s.add(impact(1.6, 0.5, 6000), tt, 0.35, pan=(-0.5, 0.3, 0.6)[k])
    wd = B["d1"] - B["wall"] + 0.5
    roar = lp(noise(wd, "brown"), 260) * np.linspace(0.4, 1.0, int(wd * SR)) + bp(noise(wd, "pink"), 300, 1400) * 0.5
    s.add(verb(roar / np.max(np.abs(roar)), IR_BIG, 0.3), B["wall"], 0.85, width=1)
    s.add(riser(2.0, 100, 2500), B["wall"] + 0.3, 0.35, width=1)
    # Marine Drive storm and wave (as in the 50 s reel)
    sd = B["calm"] - B["d1"]
    s.add(wind(sd, 200, 2500, 0.35, 0.4), B["d1"], 0.42, width=1)
    s.add(rumble(sd, 80), B["d1"], 0.3)
    for k, tt in enumerate([B["d1"] + 0.4, B["d1"] + 1.5, B["d2"] + 0.6, B["d2"] + 1.4, B["d3"] + 0.3, B["hit"] + 0.7, B["hit"] + 1.6]):
        s.add(thunder(3.5), tt, 0.45, pan=0.5 * np.sin(k * 2.1), width=0.6)
    s.add(hp(noise(B["calm"] - B["d2"] + 0.5, "pink"), 2500) * 0.5, B["d2"], 0.28, width=1)
    s.add(wave_crash(2.5), B["d2"] + 0.15, 0.6, width=1)
    s.add(wave_crash(2.5), B["d2"] + 1.1, 0.5, width=1, pan=0.3)
    ap = B["hit"] - B["d3"]
    s.add(riser(ap, 100, 3000) * 0.8 + rumble(ap, 120) * np.linspace(0.2, 1, int(ap * SR)), B["d3"], 0.75, width=1)
    s.add(impact(5.0, 2.0, 3000), B["hit"], 1.15, width=1)
    s.add(wave_crash(4.0), B["hit"], 0.9, width=1)
    s.add(rumble(B["calm"] - B["hit"], 60), B["hit"], 0.5)
    # calm
    s.add(lp(noise(9, "brown"), 100) * 0.5, B["calm"], 0.35, width=1)
    s.add(whoosh(1.2, 200, 3000, 0.5), B["e2"] - 0.6, 0.35, width=1)
    s.add(whoosh(0.35, 800, 9000, 0.4), B["strike"] - 0.12, 0.35, pan=0.5)
    s.add(impact(3.0, 0.8, 7000), B["year"], 0.6, width=1)
    s.add(shimmer(2.5, 660), B["year"], 0.2, width=1)
    # twist: day / night, Thar heat, Ladakh cold
    s.add(riser(1.0, 200, 5000), B["f1"] - 1.0, 0.35, width=1)
    s.add(impact(2.5, 0.6, 6000), B["day"], 0.4, pan=0.3)
    s.add(impact(2.5, 0.6, 3000), B["night"], 0.4, pan=-0.3)
    s.add(whoosh(0.6, 300, 6000), B["hot"] - 0.3, 0.45, width=1)
    hd = B["cold"] - B["hot"] + 0.3
    s.add(crackle(hd, 160) * 0.5 + bp(noise(hd, "pink"), 300, 1500) * 0.4, B["hot"], 0.4, width=1)
    s.add(whoosh(0.5, 2000, 300, 0.4), B["cold"] - 0.25, 0.4, pan=-0.4)
    s.add(wind(B["dheat"] - B["cold"] + 0.4, 600, 3000, 0.4, 0.6), B["cold"], 0.45, width=1)
    # Delhi: endless day (heat crackle, glare shimmer) -> long night (icy wind, cracking frost)
    hd2 = B["dnight"] - B["dheat"] + 0.5
    s.add(crackle(hd2, 140) * 0.5 + bp(noise(hd2, "pink"), 250, 1200) * 0.45, B["dheat"], 0.42, width=1)
    s.add(shimmer(2.5, 1980), B["dheat"] + 0.2, 0.12, width=1)
    nd = B["end"] - B["dnight"] + 0.5
    s.add(wind(nd, 500, 3200, 0.45, 0.35), B["dnight"], 0.4, width=1)
    for tt in (B["dnight"] + 1.2, B["dnight"] + 2.9, B["dnight"] + 4.4):
        s.add(crack(0.4, 7000), tt, 0.25, pan=0.4)
    s.add(shimmer(2.0, 1760), B["dnight"] + 0.4, 0.14, width=1)
    # sunrise, Earth turning again, India Gate
    s.add(whoosh(1.4, 150, 4000, 0.6), B["end"] - 0.5, 0.4, width=1)
    s.add(whoosh(1.0, 200, 5000, 0.6), B["g2"] - 0.5, 0.35, width=1)
    s.add(whoosh(1.0, 5000, 300, 0.4), B["dl8"] - 0.5, 0.35, width=1)
    am = B["card"] - B["dl8"]
    s.add(lp(noise(am, "pink"), 1200) * 0.3, B["dl8"], 0.2, width=1)
    for k in range(14):
        tt = B["dl8"] + rng.uniform(0.5, am - 0.5)
        tt2 = t_axis(0.09)
        chirp = np.sin(2 * np.pi * np.cumsum(3000 + 1500 * tt2 / 0.09) / SR) * np.exp(-tt2 / 0.03)
        s.add(verb(chirp, IR_SMALL, 0.4), tt, 0.04, pan=rng.uniform(-0.7, 0.7))
    # end card
    s.add(whoosh(1.2, 200, 6000, 0.7), B["card"] - 0.6, 0.45, width=1)
    s.add(impact(3.5, 1.2, 5000), B["cardHit"], 0.75, width=1)
    s.add(riser(B["final"] - B["cardHit"] - 1.5, 100, 2500), B["cardHit"] + 1.5, 0.2, width=1)
    s.add(impact(4.0, 2.2, 4000), B["final"], 1.25, width=1)
    return s


def main():
    narr, sr = sf.read(os.path.join(AUD, "narration.wav"))
    assert sr == SR
    if narr.ndim > 1:
        narr = narr.mean(axis=1)
    narr = np.pad(narr, (0, max(0, N - len(narr))))[:N]
    music = build_music().stereo()
    sfx = build_sfx().stereo()
    env = envelope_follow(narr, 0.015, 0.35)
    env = env / (np.max(env) + 1e-9)
    music *= (1 - (1 - db(-9)) * np.clip(env * 4, 0, 1))[:, None]
    sfx *= (1 - (1 - db(-8)) * np.clip(env * 4, 0, 1))[:, None]
    music /= np.max(np.abs(music)) + 1e-9
    sfx /= np.max(np.abs(sfx)) + 1e-9
    voice = np.stack([narr, narr], axis=1) / (np.max(np.abs(narr)) + 1e-9)
    mix = voice * db(-3) + music * db(-16) + sfx * db(-9)
    t = np.arange(N) / SR
    mix *= np.clip((A.DUR - 0.05 - t) / 0.5, 0, 1)[:, None]
    os.makedirs(AUD, exist_ok=True)
    sf.write(os.path.join(AUD, "music.wav"), music * db(-6), SR)
    sf.write(os.path.join(AUD, "sfx.wav"), sfx * db(-6), SR)
    raw = os.path.join(AUD, "mix_raw.wav")
    sf.write(raw, mix / (np.max(np.abs(mix)) + 1e-9) * 0.7, SR)
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = os.path.join(AUD, "final_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-t", str(A.DUR), out], check=True)
    os.remove(raw)
    print("wrote", out)


if __name__ == "__main__":
    main()
