"""Close-up contact tiles for checking anatomy: tiles.py name,name out.png"""
import sys; from deep import *; import shallow, cv2
D = dict(comb=(comb_jelly, .12, 0), atolla=(atolla, .2, -.03), squid=(giant_squid, 4.6, -2.2), vampire=(lambda: octo('vampire', .15), .42, -.15), dumbo=(lambda: octo('dumbo', .2), .5, -.15), angler=(anglerfish, .25, -.08), dragon=(dragonfish, .16, -.06), gulper=(gulper, .45, -.18), tripod=(tripod, .62, -.2), snail=(snailfish, .27, -.11), isopod=(giant_isopod, .38, -.16), pig=(sea_pig, .15, -.05),
  whale=(shallow.whale_shark, 7.5, -3.2), manta=(shallow.manta, 4.6, 0), turtle=(shallow.turtle, 1.3, 0), dolphin=(shallow.dolphin, 2.5, -1.1))
out = []; T = float(sys.argv[3]) if len(sys.argv) > 3 else .7
for w in sys.argv[1].split(','):
    f, size, cx = D[w]; reset(); import organic; organic._EYE.clear(); world((.09, .11, .14), (.03, .03, .04), .8); a = f(); a.pose(T, (0, 0, 0), (.86, -.50, .0)); k = size; c0 = np.array([.86, -.5, 0])*cx+np.array([0, 0, dict(tripod=.2, pig=.03, isopod=.02).get(w, 0)])
    light('AREA', 30*k*k, (1, .97, .92), .8*k, c0+k*np.array([1.2, -1.6, 1.3]), c0); light('AREA', 22*k*k, (.6, .8, 1), .8*k, c0+k*np.array([-1.4, 1.2, 1.]), c0)
    q = camera(50, near=.001); look(q, c0+np.array([0, -2.05*k, .35*k]), c0); cycles(560, 560, 100, 16); s = bpy.context.scene; s.render.image_settings.media_type = 'IMAGE'; s.render.image_settings.file_format = 'PNG'; s.render.filepath = f"{WORK}/tile_{w}.png"; bpy.ops.render.render(write_still=True); out.append(cv2.imread(s.render.filepath))
n = 3; out += [out[0]*0]*(-len(out) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(out[i:i+n]) for i in range(0, len(out), n)]))
