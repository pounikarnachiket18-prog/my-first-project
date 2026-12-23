"""Ordinary people running for safety: MakeHuman bodies in everyday clothes, each with their own build, stride and nerve. No one is ever shown being hurt."""
from live import *
AF="young_asian_female/young_lightskinned_female_diffuse3.png"
TOP=[("c_wht",(.62,.61,.57)),("c_blu",(.06,.14,.34)),("c_mar",(.28,.03,.035)),("c_mus",(.50,.29,.035)),("c_tea",(.03,.24,.22)),("c_gry",(.17,.175,.185)),("c_pnk",(.55,.11,.20)),("c_olv",(.15,.17,.07)),("c_ora",(.58,.18,.02)),("c_sky",(.24,.40,.55))]
LEG=[("l_khk",(.30,.23,.13)),("l_blk",(.025,.025,.03)),("l_nvy",(.03,.045,.10)),("l_brn",(.13,.08,.05)),("l_crm",(.50,.45,.35))]
class Civ(Player):
    N=0
    def __init__(s,seed=0):
        k=Civ.N; Civ.N+=1; g=np.random.default_rng(100+seed+k); f=k%5 in(1,4); top=TOP[(k*7+seed)%len(TOP)]; leg=LEG[(k*3+seed)%len(LEG)]; j=k%2==0; suit="female_casualsuit01" if f else ("male_casualsuit06","male_casualsuit03","male_casualsuit06")[k%3]
        if suit=="male_casualsuit03" and k%2: top=("strp",None)
        t=TONE[(k+seed)%3]; s.h=h=Human("caucasian" if k%3 else "asian",g.uniform(1.52,1.64) if f else g.uniform(1.62,1.78),top,("jean",(.62,.66,.75)) if j else leg,("sh%d"%(k%3),((.05,.045,.04),(.45,.44,.42),(.16,.08,.04))[k%3]),(AF if f else Y,t[0]+("f" if f else ""),t[1]),g.uniform(.05,.35),f"cv{k}_",sex="female" if f else "male",suit=suit,jeans=j,hair=("ponytail01","long01","braid01","bob01")[k%4] if f else ("short01","short02","short03","short04")[k%4])
        s.root=link(bpy.data.objects.new(f"cv{k}",None)); s.E={}
        for n in("hip","spine","head","ual","uar","fal","far","thl","thr","shl","shr"):
            e=link(bpy.data.objects.new(n,None)); e.parent=s.root if n=="hip" else s.E[dict(spine="hip",head="spine",ual="spine",fal="ual",uar="spine",far="uar",thl="hip",shl="thl",thr="hip",shr="thr")[n]]; e.location=(0,0,h.hipz) if n=="hip" else h.off[n]; s.E[n]=e
        s.hip,s.sp=s.E["hip"],s.E["spine"]; s.L={n:s.E[n] for n in s.E if n not in("hip","spine","head")}; s.wr=h.len("fal","wrl"); s.ph=g.uniform(0,6.28); s.v=g.uniform(4.6,6.3)*(.92 if f else 1); s.duck=g.random()<.45; s.look=g.random()<.4; s.gz=0.
    def flee(s,x,y,yaw,t,z=0.,k=1.):
        """sprint; some shield the head with an arm, some glance back"""
        ph=s.ph+t*s.v*2.05; s.run(x,y,yaw,ph,1.08*k); s.root.location.z=z+.25; s.gz=z
        if s.duck: s.L["ual"].rotation_euler=(-.35,-2.35,0); s.L["fal"].rotation_euler=(0,-1.9,0); s.sp.rotation_euler[1]=.34
        s.E["head"].rotation_euler=(0,-.12,1.0*math.sin(min(1,max(0,(t*.8+s.ph)%2.4-1.2))*math.pi) if s.look else 0)
    def sync(s):
        M={n:e.matrix_world.copy() for n,e in s.E.items()}; A=min((M[n]@Vector((x,0,-s.h.len("shl","anl")-.075))).z for n in("shl","shr") for x in(-.06,.18)); dz=s.gz+.02+s.air-A
        for m in M.values(): m.translation.z+=dz
        s.h.skin(M)
class Crowd:
    """n people spread over a strip, all running along `d` (they never bunch into one another: own lane each)"""
    def __init__(s,n,o,d,width,depth,seed=0,z=lambda x,y:0.,keep=None):
        s.c=[Civ(seed) for _ in range(n)]; g=np.random.default_rng(seed+9); s.d=d=Vector(d).normalized(); s.n=Vector((-d.y,d.x,0)); s.z=z; ln=(np.arange(n)+.5)/n*width-width/2; ln=ln[g.permutation(n)]+g.normal(0,width/n*.25,n); s.a=[(l,-g.uniform(0,depth)) for l in ln]; s.o=Vector(o); s.keep=keep; s.dr=g.normal(0,.05,n); s.dl=g.uniform(0,.35,n)
    def update(s,t):
        for c,(l,a),r,w in zip(s.c,s.a,s.dr,s.dl):
            tt=t+.9-w; p=s.o+s.d*(a+c.v*tt)+s.n*(l+c.v*tt*r); c.flee(p.x,p.y,math.atan2(s.d.y,s.d.x)+r,tt,s.z(p.x,p.y))
        bpy.context.view_layer.update(); [c.sync() for c in s.c]
