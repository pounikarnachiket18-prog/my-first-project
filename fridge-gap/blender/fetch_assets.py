"""Free CC0 models and textures from Poly Haven: fetch_assets.py DIR"""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as T
A=sys.argv[1]
def get(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): subprocess.run(['curl','-sf','--retry','3','-o',p,u])
def files(i): return json.loads(subprocess.check_output(['curl','-s','https://api.polyhaven.com/files/'+i]))
def tex(i):
    f=files(i)
    for k,s in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
        if k in f: get(f[k]['2k']['jpg']['url'],f'{A}/tex/{i}_{s}.jpg')
        else: print('missing',i,k,list(f))
def mod(i):
    g=files(i)['gltf']['1k']['gltf']; d=f'{A}/mod/{i}'
    get(g['url'],f'{d}/{i}.gltf')
    for k,v in g['include'].items():
        assert '..' not in k; get(v['url'],f'{d}/{k}')
def hdr(i): get(files(i)['hdri']['4k']['exr']['url'],f'{A}/hdr/{i}.exr')
J=[(tex,x) for x in 'granite_tile_04 floor_tiles_06 beige_wall_001 oak_veneer_01 grey_plaster'.split()]
J+=[(mod,x) for x in '''food_apple_01 food_lime_01 food_kiwi_01 food_pomegranate_01 food_pears_asian_01 food_avocado_01 food_lychee_01 lemon yellow_onion sweet_potato bananas food_ginger_01 brass_pot_01 brass_pot_02 brass_pan_01 pot_enamel_01 potted_plant_04 potted_plant_01 wooden_cutting_board wooden_spoon wicker_basket_01 wooden_bowl_01 strawberry_chocolate_cake tea_set_01 ceramic_vase_01 vintage_electric_kettle hanging_industrial_lamp wall_clock metal_jug'''.split()]
def run(j):
    try: j[0](j[1])
    except Exception as e: print(j[1],repr(e)[:100])
with T(12) as p: list(p.map(run,J))
