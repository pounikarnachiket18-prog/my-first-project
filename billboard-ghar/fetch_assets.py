"""Poly Haven (CC0) textures, 1k/2k JPG -> assets/tex"""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as T
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
def curl(u): return subprocess.run(['curl','-sSfL','--retry','3','-A','asset-fetch/1.0',u],capture_output=True,check=True).stdout
def tex(i,r='2k'):
    f=json.loads(curl(f'https://api.polyhaven.com/files/{i}'))
    for k,s in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
        p=f'{A}/tex/{i}_{s}.jpg'
        if os.path.exists(p): continue
        if k not in f: print('missing',i,k); continue
        open(p,'wb').write(curl(f[k][r]['jpg']['url']))
L='plywood leafy_grass grass_path_2 red_laterite_soil_stones aerial_grass_rock asphalt_02 asphalt_04 concrete_wall_003 clay_roof_tiles_02 white_plaster_rough_01 yellow_plaster brown_planks_05 wood_planks bark_brown_02 galvanized_steel metal_plate rusty_metal_02 corrugated_iron brown_mud_dry blue_metal_plate weathered_planks wood_floor_deck denim_fabric'.split()
def run(i):
    try: tex(i)
    except Exception as e: print(i,repr(e)[:90])
with T(8) as p: list(p.map(run,L))
