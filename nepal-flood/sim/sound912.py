"""Effects for shots 9, 13, 10, 11, 12 (one stem each). sound912.py <outdir>"""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"sound568.py")).read();exec(src[:src.index("# 5:")])
def drip(f,d=.10):t=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(f*t+f*1.9*t*t))*np.exp(-t/d*2.4)*np.clip(t/.002,0,1)
def groan(d,f0,f1):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/2/d)+2.6*np.sin(2*np.pi*4.1*t)+1.4*np.sin(2*np.pi*11.*t))*np.sin(np.pi*t/d)**1.5
# 9: hollow trickle, drips, then grinding rock and the burst
t=Tr(104);t.m+=nm(bp(t.noise(),500,3200))*(1+.5*np.sin(2*np.pi*2.3*t.T))[:,None]*t.env((0,.035),(2.4,.05),(3.4,.10));t.m+=nm(lp(t.noise(),190))*t.env((0,.02),(1.9,.03),(2.6,.12),(3.4,.26))
for k in range(22):t.put(drip(r.uniform(520,1500)),r.random()*2.7,.10*r.random()+.03,r.uniform(-.8,.8))
for a,g,f in((.7,.09,62),(1.6,.16,54),(2.2,.24,47)):t.put(groan(.9,f,f*.8),a,g)
for k in range(40):x=2.0+1.4*r.random()**.6;t.put(thud(r.uniform(60,260),.22,1.2),x,.10+.30*(x-2)/1.4*r.random(),r.uniform(-.8,.8))
t.put(crack(.2,90,3500),2.62,.9);t.put(thud(36,1.4,.6),2.64,.7);t.verb(.9,2600,.45);t.save("s9")
# 13: breach, wide roar building
t=Tr(78);t.m+=nm(lp(t.noise(),260))*t.env((0,.17),(1.2,.24),(2.6,.32));t.m+=nm(bp(t.noise(),260,2400))*t.env((0,.07),(1.2,.13),(2.6,.20));t.put(thud(33,2.,.7),.02,.6)
for k in range(46):t.put(thud(r.uniform(45,180),.3,1.),r.random()*2.4,.20*r.random()+.04,r.uniform(-.9,.9))
t.verb(1.5,1800,.35);t.save("s13")
# 10: flood chasing us: low rumble, hiss of spray, knocking boulders, snapping trunks
t=Tr(112);wob=(1+.25*np.sin(2*np.pi*1.7*t.T)+.15*np.sin(2*np.pi*4.3*t.T))[:,None];t.m+=nm(lp(t.noise(),150))*wob*t.env((0,.20),(2.2,.30),(3.7,.42));t.m+=nm(bp(t.noise(),180,1300))*wob*t.env((0,.10),(3.7,.24));t.m+=nm(bp(t.noise(),2200,7500))*t.env((0,.018),(2.5,.045),(3.7,.09))
for k in range(70):x=3.7*r.random();t.put(thud(r.uniform(50,170),.26,1.1),x,(.10+.07*x)*r.random()+.03,r.uniform(-.9,.9))
for x in(.6,1.5,2.35,3.1):t.put(crack(.06,300,4200),x,.30,r.uniform(-.6,.6))
t.verb(.7,2200,.2);t.save("s10")
# 11: the outside world muffled by walls, clock-still room, flame, cup rattling as the river comes up
t=Tr(135);o_=nm(lp(t.noise(),420));t.m+=o_*t.env((0,.03),(1.4,.09),(4.5,.27));t.m+=nm(bp(t.noise(),500,1700))*t.env((0,.008),(4.5,.05));t.m+=nm(bp(t.noise(),900,2600))*(np.clip(np.sin(2*np.pi*11*t.T)*np.sin(2*np.pi*1.1*t.T),0,1))[:,None]*.007
for k in range(5):t.put(thud(1900 if k%2 else 1500,.05,.7),.35+k*.8,.05,.2)
x=1.9
while x<4.35:t.put(ping(r.uniform(2300,2700),.03),x,.018+.03*(x-1.9)/2.4,-.35);x+=r.uniform(.05,.16)
t.put(groan(1.1,92,70),2.3,.09,.5);t.put(groan(1.2,80,58),3.2,.12,-.4);t.verb(.35,1800,.3);t.save("s11")
# 12: one snap of cloth, then only wind and a calm river, a far bell
t=Tr(165);fl=(np.clip(np.sin(2*np.pi*5.2*t.T)+.5*np.sin(2*np.pi*8.7*t.T+1),0,2)**2)[:,None];t.m+=nm(bp(t.noise(),220,1700))*fl*t.env((0,.012),(.7,.04),(1.3,.10),(2.0,.05),(2.7,.008),(5.5,.004));t.put(crack(.05,250,2600),1.0,.22,.3);t.m+=nm(bp(t.noise(),240,900))*t.env((0,.035),(1.3,.055),(3,.032),(4.6,.025),(5.5,.0));t.m+=nm(bp(t.noise(),420,2400))*(1+.45*np.sin(2*np.pi*.6*t.T))[:,None]*t.env((0,.004),(1.6,.018),(3,.030),(4.7,.026),(5.5,0));t.put(ping(528,1.0),2.75,.055,.35);t.put(ping(396,1.1),4.0,.035,-.3);t.verb(1.6,3000,.4);t.save("s12")
