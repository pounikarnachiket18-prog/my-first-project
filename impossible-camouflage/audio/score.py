"""Original score for The Impossible Camouflage, composed as code, played by FluidSynth (FluidR3 GM, MIT licence).
usage: score.py out.wav      Each section has its own beat grid, so every section change lands exactly on a cut."""
import sys, os, subprocess, tempfile, random, mido
out = sys.argv[1]; rnd = random.Random(5); N = []      # (time, channel, note, velocity, duration)
PROG = dict(vln=(0,48),low=(1,43),pizz=(2,45),harp=(3,46),horn=(4,60),timp=(5,47),trem=(6,44),oboe=(7,68),choir=(8,52),cel=(10,8),taiko=(11,116),bone=(12,57),cello=(13,42),flute=(14,73),basn=(15,70))
VOL = dict(vln=92,low=100,pizz=98,harp=92,horn=84,timp=104,trem=74,oboe=78,choir=62,cel=66,taiko=96,bone=74,cello=88,flute=72,basn=80)
PAN = dict(vln=44,low=84,pizz=74,harp=34,horn=50,timp=64,trem=54,oboe=70,choir=64,cel=38,taiko=64,bone=82,cello=78,flute=58,basn=72)
NAMES = {n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}; NAMES.update({'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10})
def p(s): k = s.rstrip('0123456789'); return NAMES[k]+12*(int(s[len(k):])+1)
def add(i, t, n, v, d): N.append((max(0, t+rnd.uniform(-.006,.006)), i, p(n) if isinstance(n, str) else n, max(1, min(127, int(v+rnd.uniform(-4,4)))), d))
class Sec:
    def __init__(s, a, b, beats): s.a, s.b, s.q = a, b, (b-a)/beats
    def t(s, b): return s.a+b*s.q
    def n(s, i, b, n, v, d): add(i, s.t(b), n, v, d*s.q)
    def ch(s, i, b, ns, v, d): [s.n(i, b, x, v, d) for x in ns.split()]
    def ost(s, i, b0, ns, step, v, reps=1, d=.8, acc=4):
        ns = ns.split(); k = 0
        for r in range(reps):
            for x in ns:
                if x != '-': s.n(i, b0+k*step, x, v+(12 if k % acc == 0 else 0), step*d)
                k += 1
# 1 hook: a sly D minor tiptoe, then the bottom drops out
A = Sec(0, 8.4, 16); A.ost('pizz',0,'D3 A3 D4 F4 E4 A3 D4 A3',.5,74,3); A.ost('pizz',12,'Bb2 F3 Bb3 D4 C4 F3 Bb3 F3',.5,72,1)
A.ch('low',0,'D2 D3',62,7.8); A.ch('low',8,'Bb1 Bb2',62,3.8); A.ch('low',12,'A1 A2',66,3.6); A.ch('trem',4,'D4 F4 A4',42,4); A.ch('trem',8,'D4 F4 Bb4',48,4); A.ch('trem',12,'C#4 E4 A4',52,3.4)
for b,n,d in ((4,'A4',1),(5,'D5',1.5),(6.5,'E5',.5),(7,'F5',1),(8,'E5',1),(9,'D5',1),(10,'Bb4',1.8)): A.n('basn',b,p(n)-24,70,d); A.n('cel',b,n,54,d)
A.n('timp',0,'D2',92,1); A.n('timp',6,'D2',58,1)
B = Sec(8.4, 10.76, 4); B.ch('low',0,'D1 D2',96,3.9); B.n('timp',0,'D2',112,2); B.n('taiko',0,'D2',100,2); B.ch('trem',0,'D4 Eb4 A4',50,3.7); B.n('cello',.5,'A3',72,1); B.n('cello',1.5,'Ab3',72,2)
# 2 voyage: open-sea theme in F, horn and strings over harp
C = Sec(10.76, 24.5, 24); prog = [('F2','F3 A3 C4 F4'),('D2','D3 F3 A3 D4'),('Bb1','Bb2 D3 F3 Bb3'),('C2','C3 E3 G3 C4'),('D2','D3 F3 A3 D4'),('A1','A2 C#3 E3 A3')]
for k,(b,c) in enumerate(prog):
    o = 4*k; n = c.split(); C.n('low',o,b,74,3.9); C.ch('vln',o,' '.join(n[1:]+[n[0]]),46+3*min(k,3),3.95)
    for j,x in enumerate((n[0],n[1],n[2],n[3],n[2],n[3],n[2],n[1])): C.n('harp',o+j*.5,p(x)+12,56,.9)
TH = [(0,'C4',1),(1,'F4',1.5),(2.5,'G4',.5),(3,'A4',1),(4,'F4',2),(6,'D4',1),(7,'F4',1),(8,'D4',1),(9,'Bb4',1.5),(10.5,'A4',.5),(11,'F4',1),(12,'G4',3)]
for b,n,d in TH: C.n('horn',b,n,72,d*.97)
for b,n,d in ((16,'A4',1.5),(17.5,'G4',.5),(18,'F4',2),(20,'E4',2),(22,'C#4',1.8)): C.n('oboe',b,p(n)+12,70,d); C.n('cello',b,p(n)-12,60,d)
C.n('timp',0,'F2',84,1.5); C.n('timp',12,'C2',60,1)
# 3 war room: low drums and brass, no melody
D = Sec(24.5, 33.5, 20)
for k in range(5):
    o = 4*k; D.n('taiko',o,'D2',84+3*k,1); D.n('taiko',o+1.5,'D2',58,1); D.n('taiko',o+2.5,'D2',64,1); D.n('taiko',o+3.5,'D2',54,.5); D.ost('low',o,'D2 D2 Eb2 D2 D2 F2 Eb2 D2',.5,70+4*k,1,.55)
    D.ch('trem',o,('D4 A4','D4 Bb4','Eb4 A4','F4 Bb4','E4 A4 C#5')[k],44+5*k,3.9)
for b,c in ((0,'D2 A2 D3'),(8,'Eb2 Bb2 Eb3'),(16,'A1 E2 A2 C#3')): D.ch('bone',b,c,70,1.6)
# 4 discovery: a ray of light
E_ = Sec(33.5, 40.55, 14)
for k,(b,c) in enumerate((('D2','D4 F#4 A4 D5'),('G2','D4 G4 B4 D5'),('E2','E4 G4 B4 E5'),('A2','E4 A4 C#5 E5'))):
    o = 3.5*k; E_.n('low',o,b,62,3.4); E_.ch('vln',o,c,40+7*k,3.5); n = c.split()
    for j in range(7): E_.n('harp',o+j*.5,p(n[j % 4])+(12 if j > 3 else 0),60,1)
for b,n,d in ((0,'A5',1),(1,'D6',2.2),(3.5,'B5',1),(4.5,'D6',2.2),(7,'E6',1.5),(8.5,'D6',.5),(9,'B5',1.4),(10.5,'C#6',3)): E_.n('flute',b,n,62,d); E_.n('cel',b,n,46,d)
# 5 the order: almost nothing, then a full stop for "all of them"
F = Sec(40.55, 46.88, 12); F.ost('pizz',0,'D3 - A2 - D3 - F3 -',.5,64,2); F.n('basn',4,'D3',60,.7); F.n('basn',5,'F3',60,.7); F.n('basn',6,'E3',62,1.5); F.ch('trem',2,'D4 A4',34,6); F.ch('pizz',8.15,'D2 D3 A3',76,.5); F.n('timp',11.0,'A1',70,.4); F.n('timp',11.5,'A1',88,.4)
# 6 the disguise: signature build, sixteen bars of work, everybody in
G = Sec(46.88, 54.92, 20); GP = [('D2','D3 F3 A3 D4 F4 D4 A3 F3'),('Bb1','D3 F3 Bb3 D4 F4 D4 Bb3 F3'),('F2','C3 F3 A3 C4 F4 C4 A3 F3'),('G2','D3 G3 Bb3 D4 G4 D4 Bb3 G3'),('A1','E3 A3 C#4 E4 A4 E4 C#4 A3')]
for k,(b,c) in enumerate(GP):
    o = 4*k; G.ost('pizz',o,c,.5,74+5*k,1); G.ost('vln' if k > 1 else 'cello',o,c,.5,54+8*k,1,.5); G.n('low',o,b,84+4*k,1.8); G.n('low',o+2,b,84+4*k,1.8)
    for j,v in ((0,92),(1.5,60),(2,76),(3,64),(3.5,70)): G.n('timp',o+j,'D2' if b[0] in 'DBG' else 'A1',v+3*k,.4)
    G.n('taiko',o,'D2',70+7*k,1)
for b,n,d in ((0,'D4',1),(1,'F4',.5),(1.5,'G4',.5),(2,'A4',2),(4,'Bb4',1),(5,'A4',.5),(5.5,'G4',.5),(6,'F4',2),(8,'A4',1),(9,'C5',1),(10,'F5',2),(12,'D5',1),(13,'Bb4',1),(14,'G4',2),(16,'A4',1),(17,'C#5',1),(18,'E5',1.9)): G.n('horn',b,n,78+b,d); (b >= 8) and G.n('vln',b,p(n)+12,62+b,d)
G.ch('bone',16,'A2 E3 A3 C#4',84,3.7)
for j in range(14): G.n('timp',18+j*.14,'A1',50+4*j,.14)
# 7 gone: one bell, breath held, planes overhead
H = Sec(54.92, 64.55, 20); H.ch('pizz',0,'D2 D3',90,1); H.n('cel',0,'D6',66,3); H.n('cel',.5,'A5',54,3); H.n('harp',0,'D5',64,3)
for o,c,v in ((0,'D5 A5',38),(5,'D5 Bb5',42),(10,'C#5 G5 A5',48),(15,'D5 F5 A5',56)): H.ch('trem',o,c,v,4.9)
for o,n in ((1,'D2'),(5,'Bb1'),(10,'A1'),(15,'D2')): H.n('low',o,n,58,4.5)
H.ost('pizz',5,'D3 - F3 - E3 - D3 - A2 -',.5,58,1); H.ost('pizz',10,'D3 A2 F3 A2 E3 A2 G3 A2 F3 A2',.5,62,2); H.n('basn',6,'A2',58,.6); H.n('basn',7,'Bb2',58,.6); H.n('basn',8,'A2',58,1.4); H.ch('low',18,'A1 A2',78,1.7); H.n('timp',15,'D2',80,1)
# 8 night: lantern out, the island sails
I = Sec(64.55, 70.7, 12); I.n('harp',0,'D4',60,2)
for k,(b,c) in enumerate((('D2','D3 A3 D4 F4 A4 F4 D4 A3'),('Bb1','Bb2 F3 D4 F4 Bb4 F4 D4 F3'),('G1','G2 D3 Bb3 D4 G4 D4 Bb3 D3'))):
    o = 4*k; I.n('low',o,b,60,3.9); I.ost('harp',o,c,.5,54,1,1.6)
    if k: I.ch('vln',o,(None,'D4 F4 Bb4','D4 G4 Bb4')[k],42,3.9)
for b,n,d in ((3,'A4',1),(4,'D5',1.5),(5.5,'E5',.5),(6,'F5',2),(8,'D5',1),(9,'Bb4',1),(10,'G4',2)): I.n('cel',b,p(n)+12,56,d); I.n('oboe',b,n,56,d)
# 9 the leaves die; urgency; weeks at sea
J = Sec(70.7, 75.88, 10); J.ch('vln',0,'D4 F4 A4',46,3); J.ch('vln',3,'C#4 E4 G4',50,3); J.ch('trem',5.6,'D4 F4 G#4',64,4.2); J.n('low',0,'D2',62,3); J.n('low',3,'A1',62,2.5); J.n('low',5.6,'G#1',74,4.2)
for b,n,d in ((0,'A4',1.5),(1.5,'G4',.5),(2,'F4',1),(3,'E4',1),(4,'C#4',1.5)): J.n('cello',b,n,76,d)
J.n('timp',5.6,'G#1',96,1); J.ost('pizz',6,'D3 G#3 D3 B3',.5,72,2)
K = Sec(75.88, 82.16, 16)
for k,(b,c) in enumerate((('D2','D3 F3 A3 D4 A3 F3 A3 D4'),('Bb1','D3 F3 Bb3 D4 Bb3 F3 Bb3 D4'),('C2','C3 E3 G3 C4 G3 E3 G3 C4'),('A1','C#3 E3 A3 C#4 E4 C#4 E4 A4'))):
    o = 4*k; K.ost('pizz',o,c,.5,68+4*k,1); K.ost('cello',o,c,.5,48+6*k,1,.5); K.n('low',o,b,74+4*k,3.8); K.n('timp',o,'D2' if k < 3 else 'A1',70+6*k,1); K.ch('vln',o,('D4 A4','D4 Bb4','E4 G4 C5','E4 A4 C#5')[k],48+6*k,3.9)
for b,n,d in ((0,'D4',1),(1,'F4',1),(2,'A4',2),(4,'Bb4',1),(5,'A4',1),(6,'F4',2),(8,'G4',1),(9,'A4',1),(10,'C5',2),(12,'A4',1),(13,'C#5',1),(14,'E5',2)): K.n('horn',b,n,72+b,d)
# 10 home: the voyage theme, now in D major with everyone
L = Sec(82.16, 93.2, 22); LP = [('D2','D4 F#4 A4'),('G1','D4 G4 B4'),('A1','E4 A4 C#5'),('B1','D4 F#4 B4'),('G1','D4 G4 B4')]
for k,(b,c) in enumerate(LP):
    o = 4*k; L.n('low',o,b,78,3.9); L.ch('vln',o,c+' '+c.split()[0][:-1]+'5',60+4*k,3.95); L.ch('choir',o,c,56+3*k,3.9); (k > 1) and L.ch('bone',o,c.split()[0][:-1]+'2 '+c.split()[0][:-1]+'3',62+5*k,3.8); n = c.split()
    for j in range(8): L.n('harp',o+j*.5,p(n[j % 3])+(12 if j % 4 == 3 else 0),58,1)
    L.n('timp',o,'D2' if k != 2 else 'A1',88,1.4); L.n('timp',o+2,'D2' if k != 2 else 'A1',62+6*k,1)
for b,n,d in ((0,'A3',1),(1,'D4',1.5),(2.5,'E4',.5),(3,'F#4',1),(4,'G4',2),(6,'B4',1),(7,'A4',1),(8,'E4',1),(9,'C#5',1.5),(10.5,'B4',.5),(11,'A4',1),(12,'F#4',2),(14,'D4',2)): L.n('horn',b,n,84,d); L.n('vln',b,p(n)+12,66,d)
for b,n,d in ((16,'B4',1),(17,'D5',1),(18,'G5',1),(19,'F#5',1),(20,'E5',2)): L.n('horn',b,p(n)-12 if b > 17 else n,88,d); L.n('vln',b,n,84,d)      # under the salute
L.ch('vln',20,'C#4 E4 A4',74,1.9); L.ch('bone',20,'A2 E3 A3',80,1.9); L.n('low',20,'A1',86,1.9); [L.n('timp',20+.17*j,'A1',52+4*j,.17) for j in range(11)]
Q = Sec(93.2, 97.4, 8); Q.n('low',0,'D2',62,4); Q.n('low',4,'G1',60,2); Q.n('low',6,'A1',60,2); Q.ch('vln',0,'D4 F#4 A4',48,4); Q.ch('vln',4,'D4 G4 B4',46,2); Q.ch('vln',6,'C#4 E4 A4',46,2); Q.ost('pizz',0,'D3 - A3 - F#3 - A3 - G3 - B3 - A3 - E3 -',.5,58,1)
for b,n,d in ((0,'F#5',1),(1,'A5',1),(2,'D6',2),(4,'B5',1),(5,'A5',1),(6,'E5',1),(7,'C#5',1)): Q.n('flute',b,n,62,d); Q.n('cel',b,n,48,d)
# 11 sign-off
M = Sec(97.4, 101.7, 8); M.ch('vln',0,'D4 F#4 A4',44,4); M.ch('vln',4,'G4 B4 D5',46,2); M.ch('vln',6,'E4 A4 C#5',46,2); M.n('low',0,'D2',58,4); M.n('low',4,'G1',58,2); M.n('low',6,'A1',58,2); M.ost('harp',0,'D4 F#4 A4 D5 F#5 D5 A4 F#4 G4 B4 D5 G5 A4 C#5 E5 A5',.5,58,1,1.6)
for b,n,d in ((0,'F#5',1.5),(1.5,'E5',.5),(2,'D5',2),(4,'B5',1),(5,'A5',1),(6,'G5',1),(7,'E5',1)): M.n('cel',b,n,54,d)
Z = Sec(101.7, 103.7, 4); Z.ch('vln',0,'D4 F#4 A4 D5',50,3); Z.ch('low',0,'D2 A2',66,3); Z.ch('harp',0,'D4 A4 D5 F#5 D6',74,4); Z.n('timp',0,'D2',84,2); Z.ch('pizz',0,'D3 D4',88,1); Z.n('cel',0,'D6',62,3)
mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); ev = []; tk = lambda s: int(round(s*1920))
for k,(c,pr) in PROG.items(): ev += [(0,0,mido.Message('program_change',channel=c,program=pr)),(0,0,mido.Message('control_change',channel=c,control=7,value=VOL[k])),(0,0,mido.Message('control_change',channel=c,control=10,value=PAN[k])),(0,0,mido.Message('control_change',channel=c,control=91,value=60))]
for t,i,n,v,d in N: c = PROG[i][0]; ev += [(tk(t),2,mido.Message('note_on',channel=c,note=n,velocity=v)),(tk(t+max(.05,d)),1,mido.Message('note_off',channel=c,note=n,velocity=0))]
last = 0
for t,_,m in sorted(ev, key=lambda e: (e[0], e[1])): m.time = t-last; last = t; tr.append(m)
f = tempfile.mktemp('.mid'); mid.save(f)
subprocess.run(['fluidsynth','-ni','-g','.55','-r','48000','-o','synth.reverb.active=1','-o','synth.reverb.room-size=.72','-o','synth.reverb.level=.7','-o','synth.reverb.width=.9','-o','synth.reverb.damp=.35','-F',out,'/usr/share/sounds/sf2/FluidR3_GM.sf2',f],check=True,stdout=subprocess.DEVNULL); os.remove(f)
