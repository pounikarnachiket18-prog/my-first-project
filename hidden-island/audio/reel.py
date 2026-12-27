"""The whole of part one, shot by shot: (name, frames). An old shot carries (its old part, where it began there), so its recorded effects or finished mix can be laid under it again.
Everything that needs a time asks at('shot'). BLACK is the .8 s after the wreck."""
import json, os
FPS = 30
OLD = dict(p0='calm:135 chart:105 guns:105 glass_:120 sunset:165 evening:135 golden:105 north:96 gather:200 breeze:165 freshen:140 roughen:140', p1='tornado:165 ots:120 helm:150 deck:135 torn:84 drag:150 swing_west:90 rise:120 faces:78 smash:78 crack:66 out:135',
    p2='wake:138 bow:120 hush:130 land:105 island:195 wonder:150 birds:165 falls:150 hole:135 lower:135 rowing:150 glide:150 prow:105 boot:66 ashore:135 tracks:132 carved:138 prints:144', p3='trail:180 valley:210 ridge:150 camp:210 eyes:180 nightwalk:150 gale:180 flood:180 escape:150 again:180 gone:150 lights:165 hut:180', p4='found:168 face:195 diary:171 card:100')
WAS = {}
for p, l in OLD.items():
    t = 0
    for a in l.split(): n, f = a.split(':'); WAS[n] = (p, t/FPS, int(f)); t += int(f)
ORDER = """calm chart guns glass_ sunset evening golden north gather breeze freshen roughen
swell:120 birth:200 advance:150 ots fight:165 grip:60 cargo:165 cannonrun:115 torn pound:140 climbs:130 drag swing_west rise faces tower:120 lip:120 hit:135 snap:130 crack out drone:200 BLACK:24
wake needle:75 cmpface:75 flagwest:90 run_to:80 shaken:150 orders:125 underway:120 mapview:130 mark:170 navface:80
bow hush land island wonder cheer:135 clasp:90 bigisle:220 birds falls hole order2:90 lowered:130 board:255 rowing glide prow boot ashore tracks gasp:75 command:115 carved prints
enter:120 creatures:120 follow:95 stops:120 lookround:170 trail alert_:115 restup:125 valley hurry:115 ridge uneasy:135 sundown:140 bonfire:150 camp eyes watch_order:135 guard:180 wakeup:120
fallen:130 rears:110 strike:80 chase:135 pitfall:100 passes:140 pitorder:140 climbout:110 gale flood escape again nightwalk dash:110 gone horror:120 console:170 back:110 lights sign:110 puzzled:90 wholeisle:210 farhut:110 slowwalk:130 hut atdoor:170 found face diary card""".split()
REEL = []; t = 0
for a in ORDER: n, _, f = a.partition(':'); f = int(f) if f else WAS[n][2]; REEL.append((n, t/FPS, f)); t += f
END = t/FPS; AT = {n: s for n, s, f in REEL}; LEN = {n: f/FPS for n, s, f in REEL}
def at(n, d=0.): return AT[n]+d
def end(n): return AT[n]+LEN[n]
if __name__ == '__main__':
    for n, s, f in REEL: print(f'{int(s//60)}:{s%60:05.2f} {n:10s} {f}  {"" if n in WAS else "new"}')
    print('total', END)
